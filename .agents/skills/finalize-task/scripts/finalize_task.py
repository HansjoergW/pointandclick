#!/usr/bin/env python3
"""Automated Task Finalization and Archiving Script.

Usage:
    poetry run python .agents/skills/finalize-task/scripts/finalize_task.py TASK-100 [--no-merge] [--no-push]
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

# Fix Unicode output issues on Windows terminals
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def run_git_cmd(cmd_args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Execute a git command and return stdout string."""
    res = subprocess.run(
        ["git", *cmd_args],
        capture_output=True,
        text=True,
        check=False,
    )
    if check and res.returncode != 0:
        sys.stderr.write(f"Git command failed: git {' '.join(cmd_args)}\nError: {res.stderr}\n")
        sys.exit(res.returncode)
    return res


def get_current_branch() -> str:
    """Get the active git branch name."""
    res = run_git_cmd(["branch", "--show-current"])
    return res.stdout.strip()


def locate_task_file(task_id_str: str) -> tuple[Path, str]:
    """Find the task file in active or planned directories.

    Returns:
        tuple of (task_file_path, directory_type) where directory_type is 'active' or 'planned'
    """
    normalized_id = task_id_str.upper()
    if not normalized_id.startswith("TASK-"):
        normalized_id = f"TASK-{normalized_id}"

    repo_root = Path.cwd()
    search_dirs = [
        repo_root / "docs" / "engineering" / "tasks" / "active",
        repo_root / "docs" / "engineering" / "tasks" / "planned",
    ]

    for s_dir in search_dirs:
        if not s_dir.exists():
            continue
        for file in s_dir.glob("TASK-*.md"):
            if file.name.startswith(f"{normalized_id}-") or file.name == f"{normalized_id}.md":
                return file, s_dir.name

    # Check if already in archive
    archive_dir = repo_root / "docs" / "engineering" / "tasks" / "archive"
    if archive_dir.exists():
        for file in archive_dir.glob("TASK-*.md"):
            if file.name.startswith(f"{normalized_id}-") or file.name == f"{normalized_id}.md":
                return file, "archive"

    raise FileNotFoundError(f"Could not find task file for {task_id_str} in active, planned, or archive tasks.")


def extract_conversation_id(task_content: str) -> str | None:
    """Extract conversation_id from frontmatter or task body."""
    match = re.search(r'conversation_id:\s*["\']?([a-zA-Z0-9\-]+)["\']?', task_content)
    if match:
        return match.group(1)
    match = re.search(r'\*\*Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`', task_content)
    if match:
        return match.group(1)
    return None


def zip_conversation_logs(
    *, conversation_id: str, zip_destination: Path, resume_conversation_id: str | None = None
) -> bool:
    """Compress the conversation log directory into a zip archive."""
    # Find brain logs directory
    user_home = Path.home()

    def find_log_dir(cid: str) -> Path | None:
        potential_log_dirs = [
            user_home / ".gemini" / "antigravity-ide" / "brain" / cid / ".system_generated" / "logs",
            user_home / ".gemini" / "brain" / cid / ".system_generated" / "logs",
        ]
        for p in potential_log_dirs:
            if p.exists() and p.is_dir():
                return p
        return None

    log_dirs = [find_log_dir(conversation_id)]
    if resume_conversation_id and resume_conversation_id != conversation_id:
        resume_dir = find_log_dir(resume_conversation_id)
        if resume_dir:
            log_dirs.append(resume_dir)

    valid_log_dirs = [d for d in log_dirs if d is not None]
    if not valid_log_dirs:
        print(f"⚠️ Warning: Log directory for conversation_id '{conversation_id}' not found on disk.")
        return False

    zip_destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_destination, "w", zipfile.ZIP_DEFLATED) as zipf:
        if len(valid_log_dirs) == 1:
            for root, _, files in os.walk(valid_log_dirs[0]):
                for file in files:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, valid_log_dirs[0])
                    zipf.write(full_path, rel_path)
        else:
            combined_transcript: list[bytes] = []
            combined_full: list[bytes] = []
            for d in valid_log_dirs:
                t_path = d / "transcript.jsonl"
                tf_path = d / "transcript_full.jsonl"
                if t_path.exists():
                    combined_transcript.append(t_path.read_bytes())
                if tf_path.exists():
                    combined_full.append(tf_path.read_bytes())

            if combined_transcript:
                zipf.writestr("transcript.jsonl", b"".join(combined_transcript))
            if combined_full:
                zipf.writestr("transcript_full.jsonl", b"".join(combined_full))

    print(f"✅ Zipped logs: {zip_destination} ({zip_destination.stat().st_size} bytes)")
    return True


def update_task_metadata(*, task_content: str, task_id: str) -> str:
    """Update status to COMPLETED and ensure log link is present."""
    # 1. Update frontmatter status
    content = re.sub(
        r"(status:\s*)(READY_TO_IMPLEMENT|PLANNED|IN_PROGRESS|ACTIVE|VALIDATING|DRAFT|in_progress)",
        r"\1COMPLETED",
        task_content,
        count=1,
    )

    # 2. Update markdown body status
    content = re.sub(
        r"(\*\*Status:\*\*\s*)(READY_TO_IMPLEMENT|PLANNED|IN_PROGRESS|ACTIVE|VALIDATING|DRAFT|in_progress)",
        r"\1COMPLETED",
        content,
        count=1,
    )

    # 3. Ensure Execution Logs Archive is linked
    zip_name = f"{task_id}-logs.zip"
    content = re.sub(
        r"(\*\*Execution Logs Archive:\*\*\s*)(None|\[.*?\]\(.*?\)|`.*?`)",
        rf"\1[{zip_name}](./{zip_name})",
        content,
        count=1,
    )

    return content


def finalize_task(
    task_arg: str,
    *,
    merge_to_main: bool = False,
    push: bool = True,
    resume_conv_id: str | None = None,
) -> None:
    """Run complete task archiving process."""
    repo_root = Path.cwd()
    task_file, location = locate_task_file(task_arg)
    print(f"📋 Found task file: {task_file.relative_to(repo_root)} (in {location})")

    # Extract Task ID (e.g. TASK-100)
    task_id_match = re.search(r"(TASK-\d+)", task_file.name)
    if not task_id_match:
        raise ValueError(f"Invalid task filename {task_file.name}, must contain TASK-XXX")
    task_id = task_id_match.group(1)

    content = task_file.read_text(encoding="utf-8")
    conv_id = extract_conversation_id(content)
    archive_dir = repo_root / "docs" / "engineering" / "tasks" / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    target_task_file = archive_dir / task_file.name
    target_zip_file = archive_dir / f"{task_id}-logs.zip"

    initial_branch = get_current_branch()
    print(f"🌿 Current branch: {initial_branch}")

    # Step 0: Check for uncommitted working tree changes (source code, assets, tests)
    # Exclude the active task file and notes.txt from this pre-commit
    worktree_status = run_git_cmd(["status", "--porcelain"])
    uncommitted_lines = [
        line.strip()
        for line in worktree_status.stdout.splitlines()
        if (
            line.strip()
            and not line.strip().endswith(task_file.name)
            and not line.strip().endswith("notes.txt")
        )
    ]

    if uncommitted_lines:
        print("📦 Detected uncommitted working tree changes. Committing implementation artifacts...")
        # Determine commit prefix from task_type or title
        type_match = re.search(r"task_type:\s*(\w+)", content)
        task_type_str = type_match.group(1).upper() if type_match else "FEATURE_IMPLEMENTATION"
        prefix = "feat"
        if "BUG" in task_type_str:
            prefix = "fix"
        elif "REFACTOR" in task_type_str:
            prefix = "refactor"
        elif "DOC" in task_type_str:
            prefix = "docs"

        # Extract title for message
        title_match = re.search(r"^title:\s*(.+)$", content, re.MULTILINE)
        task_title = title_match.group(1).strip() if title_match else task_id

        # Stage all changes except the task file and notes.txt
        run_git_cmd(["add", "-A"])
        # Unstage task file if it got staged in add -A
        run_git_cmd(["reset", "HEAD", str(task_file.relative_to(repo_root))])
        if (repo_root / "notes.txt").exists():
            run_git_cmd(["reset", "HEAD", "notes.txt"])

        feat_commit_msg = f"{prefix}: {task_title}"
        print(f"💾 Committing implementation: {feat_commit_msg}")
        run_git_cmd(["commit", "-m", feat_commit_msg])

    # Step 1: Zip conversation logs
    if conv_id:
        print(f"📦 Zipping conversation logs for ID {conv_id}...")
        zip_conversation_logs(
            conversation_id=conv_id,
            zip_destination=target_zip_file,
            resume_conversation_id=resume_conv_id,
        )
    else:
        print("⚠️ Warning: No conversation_id found in task metadata.")

    # Step 2: Update content
    print("📝 Updating task status to COMPLETED...")
    updated_content = update_task_metadata(task_content=content, task_id=task_id)

    # Step 3: Move/Write to archive directory
    print(f"🚚 Moving task file to archive: {target_task_file.relative_to(repo_root)}")
    if task_file.resolve() != target_task_file.resolve():
        target_task_file.write_text(updated_content, encoding="utf-8")
        task_file.unlink()
    else:
        target_task_file.write_text(updated_content, encoding="utf-8")

    # Step 3b: Update task efficiency metrics and reports table
    print("📊 Updating task efficiency index and summary table...")
    try:
        eff_script_dir = repo_root / ".agents" / "skills" / "analyze-task-efficiency" / "scripts"
        if str(eff_script_dir) not in sys.path:
            sys.path.insert(0, str(eff_script_dir))
        from log_parser import TranscriptAnalyzer
        from table_manager import TableManager

        if target_zip_file.exists():
            analyzer = TranscriptAnalyzer(archive_path=target_zip_file)
            report = analyzer.analyze()
            if report:
                table_mgr = TableManager(repo_root=repo_root)
                table_mgr.record_task_report(report=report)
                print(f"✅ Updated efficiency table & dashboard: {table_mgr.table_path.relative_to(repo_root)}")
    except Exception as exc:
        print(f"⚠️ Warning: Could not update task efficiency table: {exc}")

    # Step 4: Git stage & commit archive
    print("📌 Staging task archive files in git...")
    run_git_cmd(["add", str(target_task_file.relative_to(repo_root))])
    if target_zip_file.exists():
        run_git_cmd(["add", str(target_zip_file.relative_to(repo_root))])
    if task_file.resolve() != target_task_file.resolve():
        run_git_cmd(["add", "-u", str(task_file.parent.relative_to(repo_root))])

    # Stage updated reports if generated
    rep_index = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_index.json"
    rep_table = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_table.md"
    rep_dashboard = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_dashboard.html"
    if rep_index.exists():
        run_git_cmd(["add", str(rep_index.relative_to(repo_root))])
    if rep_table.exists():
        run_git_cmd(["add", str(rep_table.relative_to(repo_root))])
    if rep_dashboard.exists():
        run_git_cmd(["add", str(rep_dashboard.relative_to(repo_root))])

    # Check if there are staged changes for archiving
    status_res = run_git_cmd(["diff", "--cached", "--name-only"])
    if status_res.stdout.strip():
        commit_msg = f"docs(tasks): archive {task_id} with session logs"
        print(f"💾 Committing archive: {commit_msg}")
        run_git_cmd(["commit", "-m", commit_msg])
    else:
        print("ℹ️ No new changes to commit for archive.")

    # Step 5: Push feature branch
    if push and initial_branch != "HEAD":
        print(f"🚀 Pushing branch '{initial_branch}' to origin...")
        run_git_cmd(["push", "origin", initial_branch])

    # Step 6: Merge to main if requested
    if merge_to_main:
        if initial_branch == "main":
            print("ℹ️ Already on main branch. No branch merge needed.")
        else:
            print(f"🔀 Merging branch '{initial_branch}' into main...")
            run_git_cmd(["checkout", "main"])
            run_git_cmd(["pull", "origin", "main"])
            run_git_cmd(["merge", "--no-ff", initial_branch, "-m", f"Merge branch '{initial_branch}' into main"])
            if push:
                print("🚀 Pushing updated main to origin...")
                run_git_cmd(["push", "origin", "main"])
            print(f"🎉 Successfully merged '{initial_branch}' into main!")

    print(f"\n✨ Task {task_id} finalized and archived successfully!")


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Archive and finalize a task.")
    parser.add_argument("task_id", help="Task ID (e.g. TASK-100 or 100)")
    parser.add_argument(
        "--no-merge",
        action="store_true",
        help="Do not merge feature branch into main (default: merge into main)",
    )
    parser.add_argument("--no-push", action="store_true", help="Do not push git changes to remote")
    parser.add_argument(
        "--resume-conv-id",
        type=str,
        default=None,
        help="Optional resumed conversation ID to merge multiple session logs into the zip archive.",
    )

    args = parser.parse_args()
    finalize_task(
        args.task_id,
        merge_to_main=not args.no_merge,
        push=not args.no_push,
        resume_conv_id=args.resume_conv_id,
    )


if __name__ == "__main__":
    main()
