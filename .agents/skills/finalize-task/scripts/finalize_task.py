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


def _resolve_git_path(*, repo_root: Path, raw_path: str) -> Path:
    """Resolve a git-reported path string relative to repo_root."""
    candidate = Path(raw_path.strip())
    if not candidate.is_absolute():
        candidate = repo_root / candidate
    return candidate.resolve()


def is_linked_worktree(*, repo_root: Path) -> bool:
    """Return True when repo_root is a linked git worktree rather than the primary checkout."""
    git_dir_res = run_git_cmd(["rev-parse", "--git-dir"], check=False)
    common_dir_res = run_git_cmd(["rev-parse", "--git-common-dir"], check=False)
    if git_dir_res.returncode != 0 or common_dir_res.returncode != 0:
        return False
    git_dir = _resolve_git_path(repo_root=repo_root, raw_path=git_dir_res.stdout)
    common_dir = _resolve_git_path(repo_root=repo_root, raw_path=common_dir_res.stdout)
    return git_dir != common_dir


def resolve_worktree_finalization_options(*, repo_root: Path, merge_to_main: bool) -> tuple[bool, bool, bool]:
    """Compute effective merge and report-rendering flags for primary vs. linked worktrees.

    Returns:
        Tuple of ``(in_linked_worktree, effective_merge_to_main, render_global_reports)``.
    """
    in_linked = is_linked_worktree(repo_root=repo_root)
    if in_linked:
        return (True, False, False)
    return (False, merge_to_main, True)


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
    """Extract conversation_id from frontmatter or task body, supporting multi-phase IDs."""
    # Check Implementation Conversation ID first
    match = re.search(r"\*\*Implementation Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`", task_content)
    if match and match.group(1).lower() != "none" and not match.group(1).startswith("insert"):
        return match.group(1)

    # Check Preparation Conversation ID next
    match = re.search(r"\*\*Preparation Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`", task_content)
    if match and match.group(1).lower() != "none" and not match.group(1).startswith("insert"):
        return match.group(1)

    # Check frontmatter conversation_id
    match = re.search(r'conversation_id:\s*["\']?([a-zA-Z0-9\-]+)["\']?', task_content)
    if match and match.group(1).lower() != "none":
        return match.group(1)

    # Fallback to single Conversation ID
    match = re.search(r"\*\*Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`", task_content)
    if match and match.group(1).lower() != "none" and not match.group(1).startswith("insert"):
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
            user_home / ".gemini" / "antigravity" / "brain" / cid / ".system_generated" / "logs",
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


def update_task_metadata(*, task_content: str, task_id: str, conversation_id: str | None = None) -> str:
    """Update status to COMPLETED and ensure log links are present."""
    # 1. Update frontmatter status
    content = re.sub(
        r"(status:\s*)(READY_TO_IMPLEMENT|PLANNED|IN_PROGRESS|ACTIVE|VALIDATING|DRAFT|under_review|ready_to_implement|in_progress)",
        r"\1COMPLETED",
        task_content,
        count=1,
    )

    # 2. Update markdown body status
    content = re.sub(
        r"(\*\*Status:\*\*\s*)(READY_TO_IMPLEMENT|PLANNED|IN_PROGRESS|ACTIVE|VALIDATING|DRAFT|UNDER_REVIEW|in_progress)",
        r"\1COMPLETED",
        content,
        count=1,
    )

    # 3. Update Implementation Conversation ID if provided
    if conversation_id and "**Implementation Conversation ID:**" in content:
        content = re.sub(
            r"(\*\*Implementation Conversation ID:\*\*\s*)(`.*?`|None)",
            rf"\1`{conversation_id}`",
            content,
            count=1,
        )

    # 4. Ensure Implementation Logs / Execution Logs Archive is linked
    zip_name = f"{task_id}-logs.zip"
    if "Implementation Logs:" in content:
        content = re.sub(
            r"(- Implementation Logs:\s*)(None|\[.*?\]\(.*?\)|`.*?`)",
            rf"\1[{zip_name}](./{zip_name})",
            content,
            count=1,
        )
    elif "**Execution Logs Archive:**" in content:
        content = re.sub(
            r"(\*\*Execution Logs Archive:\*\*\s*)(None|\[.*?\]\(.*?\)|`.*?`)",
            rf"\1[{zip_name}](./{zip_name})",
            content,
            count=1,
        )

    return content


def validate_archive_gate(
    *,
    content: str,
    task_file: Path,
    repo_root: Path,
    check_qa_stamp: bool = True,
) -> None:
    """Enforce deterministic --stage archive governance checks (HRN-TSK-001)."""
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from tools.ase_compliance.governance.task.validator import validate_task_content

    result = validate_task_content(
        content=content,
        task_path=task_file,
        stage="archive",
        repo_root=repo_root,
        check_lessons_learned=False,
        check_qa_stamp=check_qa_stamp,
    )
    if not result.is_valid:
        formatted = "\n".join(f"  - [{issue.code}] {issue.message}" for issue in result.issues)
        raise RuntimeError(
            f"❌ Archive Gate Failure ({result.task_type or 'UNKNOWN'}):\n"
            f"{formatted}\n"
            "Resolve all HRN-TSK-001 --stage archive issues "
            "(verify via `poetry run python -m tools.ase_compliance check --stage archive <task_file>`)."
        )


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
    in_linked_worktree, effective_merge_to_main, render_global_reports = resolve_worktree_finalization_options(
        repo_root=repo_root,
        merge_to_main=merge_to_main,
    )
    if in_linked_worktree:
        print("🌲 Linked git worktree detected: auto-enabling --no-merge and snapshot-only efficiency reporting.")

    # Step -1: Enforce deterministic Archive Gate (HRN-TSK-001)
    validate_archive_gate(content=content, task_file=task_file, repo_root=repo_root)

    # Step 0: Check for uncommitted working tree changes (source code, assets, tests)
    # Exclude the active task file and notes.txt from this pre-commit
    worktree_status = run_git_cmd(["status", "--porcelain"])
    uncommitted_lines = [
        line.strip()
        for line in worktree_status.stdout.splitlines()
        if (line.strip() and not line.strip().endswith(task_file.name) and not line.strip().endswith("notes.txt"))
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

    # Step 2: Analyze efficiency and generate retrospective section
    report = None
    if target_zip_file.exists():
        print("📊 Analyzing task session logs for retrospective...")
        try:
            if str(repo_root) not in sys.path:
                sys.path.insert(0, str(repo_root))

            from tools.task_efficiency.parsers import TranscriptAnalyzer
            from tools.task_efficiency.renderers.retrospective import (
                extract_existing_learnings,
                format_retrospective_section,
            )
            from tools.task_efficiency.table import TableManager

            analyzer = TranscriptAnalyzer(archive_path=target_zip_file)
            report = analyzer.analyze()
            if report:
                table_mgr = TableManager(repo_root=repo_root)
                table_mgr.record_task_report(report=report, render_reports=render_global_reports)
                if render_global_reports:
                    print(f"✅ Updated efficiency table & dashboard: {table_mgr.table_path.relative_to(repo_root)}")
                else:
                    snap_rel = (table_mgr.snapshots_dir / f"{task_id}.json").relative_to(repo_root)
                    print(f"✅ Saved per-task efficiency snapshot (linked worktree mode): {snap_rel}")

                # Preserve any user/agent-written learnings before regenerating Section IV
                existing_learnings = extract_existing_learnings(task_content=content)
                retro_md = format_retrospective_section(report=report, custom_learnings=existing_learnings)
                if "## IV. Retrospective & Efficiency Analysis" in content:
                    # Replace existing section IV up to section V
                    sec_pattern = re.compile(
                        r"## IV\. Retrospective & Efficiency Analysis.*?(?=\n## V\. Post-Implementation|\Z)",
                        re.DOTALL,
                    )
                    replacement_section = retro_md.strip() + "\n\n"
                    content = sec_pattern.sub(lambda _match: replacement_section, content, count=1)
                elif "## IV. Post-Implementation & Archiving" in content:
                    # Legacy template without section IV
                    content = content.replace(
                        "## IV. Post-Implementation & Archiving",
                        retro_md.strip() + "\n\n---\n\n## V. Post-Implementation & Archiving",
                    )

                # Sync lessons learned counters
                lessons_mgr_dir = repo_root / ".agents" / "skills" / "manage-lessons-learned" / "scripts"
                if str(lessons_mgr_dir) not in sys.path:
                    sys.path.insert(0, str(lessons_mgr_dir))
                from manage_lessons import increment_lesson_occurrence, parse_lessons_file

                lessons_file = repo_root / "docs" / "engineering" / "lessons_learned.md"
                known_lessons = parse_lessons_file(file_path=lessons_file)
                # Check if task mentions any known lesson ID (e.g. LL-IMP-001)
                for lesson in known_lessons:
                    if lesson.entry_id in content and lesson.entry_id not in lesson.tasks:
                        increment_lesson_occurrence(
                            file_path=lessons_file,
                            entry_id=lesson.entry_id,
                            task_id=task_id,
                        )
                        print(f"📈 Incremented lesson counter for {lesson.entry_id} in {task_id}")
        except Exception as exc:
            print(f"⚠️ Warning: Could not complete retrospective analysis: {exc}")

    # Mandatory Quality Gate: Verify lessons learned review occurred
    lessons_file = repo_root / "docs" / "engineering" / "lessons_learned.md"
    if lessons_file.exists():
        lessons_text = lessons_file.read_text(encoding="utf-8")
        task_mentioned_in_body = task_id in lessons_text
        fm_match = re.match(r"^---\n(.*?)\n---", lessons_text, re.DOTALL)
        last_audited_task = None
        if fm_match:
            last_audited_match = re.search(r"last_audited_task:\s*([A-Za-z0-9_\-]+)", fm_match.group(1))
            if last_audited_match:
                last_audited_task = last_audited_match.group(1).strip()

        if not (task_mentioned_in_body or last_audited_task == task_id):
            print("\n" + "=" * 76)
            print(f"❌ RETROSPECTIVE GATE FAILED: lessons_learned.md was not updated for {task_id}!")
            print("=" * 76)
            print("Before finalizing the task, you MUST perform a retrospective synthesis:")
            print("  1) If recurring friction occurred, increment its counter:")
            print(
                f"     poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py increment LL-XXX {task_id}"
            )
            print("  2) If a new operational pitfall or architectural pattern emerged, add it to:")
            print(f"     {lessons_file.relative_to(repo_root)}")
            print("  3) If zero friction occurred, acknowledge the audit via:")
            print(
                f"     poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py audit {task_id}"
            )
            print("=" * 76 + "\n")
            sys.exit(1)

    # Step 3: Update content
    print("📝 Updating task status to COMPLETED...")
    updated_content = update_task_metadata(task_content=content, task_id=task_id, conversation_id=conv_id)

    # Step 3b: Regenerate architecture graphs
    print("🗺️ Regenerating architecture dependency graphs...")
    try:
        from tools.arch_graph.dependency_graph import update_dependency_graph
        from tools.arch_graph.interactive_graph import generate_interactive_html

        update_dependency_graph(
            out_file=repo_root / "docs" / "product" / "architecture" / "module_dependencies_graph.md"
        )
        generate_interactive_html(out_html=repo_root / "docs" / "product" / "architecture" / "dependency_graph.html")
    except Exception as exc:
        print(f"⚠️ Warning: Could not regenerate architecture graphs: {exc}")

    # Step 4: Move/Write to archive directory
    print(f"🚚 Moving task file to archive: {target_task_file.relative_to(repo_root)}")
    if task_file.resolve() != target_task_file.resolve():
        target_task_file.write_text(updated_content, encoding="utf-8", newline="\n")
        task_file.unlink()
    else:
        target_task_file.write_text(updated_content, encoding="utf-8", newline="\n")

    # Step 4: Git stage & commit archive
    print("📌 Staging task archive files in git...")
    run_git_cmd(["add", str(target_task_file.relative_to(repo_root))])
    if target_zip_file.exists():
        run_git_cmd(["add", str(target_zip_file.relative_to(repo_root))])
    if task_file.resolve() != target_task_file.resolve():
        run_git_cmd(["add", "-u", str(task_file.parent.relative_to(repo_root))])

    # Stage per-task efficiency snapshot and (in primary worktree) rendered reports
    rep_snapshot = repo_root / "docs" / "engineering" / "reports" / "task_efficiency" / f"{task_id}.json"
    rep_index = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_index.json"
    rep_table = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_table.md"
    rep_dashboard = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_dashboard.html"
    if rep_snapshot.exists():
        run_git_cmd(["add", str(rep_snapshot.relative_to(repo_root))])
    if rep_index.exists():
        run_git_cmd(["add", str(rep_index.relative_to(repo_root))])
    if render_global_reports and rep_table.exists():
        run_git_cmd(["add", str(rep_table.relative_to(repo_root))])
    if render_global_reports and rep_dashboard.exists():
        run_git_cmd(["add", str(rep_dashboard.relative_to(repo_root))])
    lessons_file = repo_root / "docs" / "engineering" / "lessons_learned.md"
    if lessons_file.exists():
        run_git_cmd(["add", str(lessons_file.relative_to(repo_root))])
    arch_md = repo_root / "docs" / "product" / "architecture" / "module_dependencies_graph.md"
    arch_html = repo_root / "docs" / "product" / "architecture" / "dependency_graph.html"
    if arch_md.exists():
        run_git_cmd(["add", str(arch_md.relative_to(repo_root))])
    if arch_html.exists():
        run_git_cmd(["add", str(arch_html.relative_to(repo_root))])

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

    # Step 6: Merge to main if requested (auto-disabled inside linked worktrees)
    if effective_merge_to_main:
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
    elif in_linked_worktree and initial_branch != "main":
        print("\n🌲 Linked worktree mode: skipped 'git checkout main' and global report regeneration.")
        print("To merge from the primary worktree and update the global table/dashboard, run:")
        print(f"  git merge --no-ff {initial_branch} -m \"Merge branch '{initial_branch}' into main\"")
        print("  poetry run python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table")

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
    try:
        finalize_task(
            args.task_id,
            merge_to_main=not args.no_merge,
            push=not args.no_push,
            resume_conv_id=args.resume_conv_id,
        )
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        print(f"\n{exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
