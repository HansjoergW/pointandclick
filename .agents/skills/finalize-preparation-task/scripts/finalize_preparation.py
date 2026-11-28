#!/usr/bin/env python3
"""Automated Task Preparation Finalization Script.

Archives preparation session logs to TASK-XXX-preparation-logs.zip,
updates task metadata with Preparation Conversation ID and archive link,
and commits preparation artifacts.

Usage:
    poetry run python .agents/skills/finalize-preparation-task/scripts/finalize_preparation.py TASK-100 [--conversation-id <CID>] [--no-commit]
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


def locate_task_file(task_id_str: str) -> tuple[Path, str]:
    """Find the task file in planned, active, or archive directories."""
    normalized_id = task_id_str.upper()
    if not normalized_id.startswith("TASK-"):
        normalized_id = f"TASK-{normalized_id}"

    repo_root = Path.cwd()
    search_dirs = [
        repo_root / "docs" / "engineering" / "tasks" / "planned",
        repo_root / "docs" / "engineering" / "tasks" / "active",
        repo_root / "docs" / "engineering" / "tasks" / "archive",
    ]

    for s_dir in search_dirs:
        if not s_dir.exists():
            continue
        for file in s_dir.glob("TASK-*.md"):
            if file.name.startswith(f"{normalized_id}-") or file.name == f"{normalized_id}.md":
                return file, s_dir.name

    raise FileNotFoundError(f"Could not find task file for {task_id_str} in planned, active, or archive tasks.")


def extract_prep_conversation_id(task_content: str) -> str | None:
    """Extract preparation conversation_id from task metadata."""
    match = re.search(r"\*\*Preparation Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`", task_content)
    if match and match.group(1).lower() != "none" and not match.group(1).startswith("insert"):
        return match.group(1)
    # Fallback to single Conversation ID
    match = re.search(r"\*\*Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`", task_content)
    if match and match.group(1).lower() != "none" and not match.group(1).startswith("insert"):
        return match.group(1)
    return None


def zip_conversation_logs(*, conversation_id: str, zip_destination: Path) -> bool:
    """Compress conversation logs into zip archive."""
    user_home = Path.home()
    potential_log_dirs = [
        user_home / ".gemini" / "antigravity" / "brain" / conversation_id / ".system_generated" / "logs",
        user_home / ".gemini" / "antigravity-ide" / "brain" / conversation_id / ".system_generated" / "logs",
        user_home / ".gemini" / "brain" / conversation_id / ".system_generated" / "logs",
    ]
    log_dir = next((p for p in potential_log_dirs if p.exists() and p.is_dir()), None)

    if not log_dir:
        print(f"⚠️ Warning: Log directory for conversation_id '{conversation_id}' not found on disk.")
        return False

    zip_destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_destination, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(log_dir):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, log_dir)
                zipf.write(full_path, rel_path)

    print(f"✅ Zipped preparation logs: {zip_destination} ({zip_destination.stat().st_size} bytes)")
    return True


def update_preparation_metadata(*, task_content: str, task_id: str, conversation_id: str) -> str:
    """Update task metadata with preparation conversation ID and preparation logs link."""
    content = task_content

    # Update Preparation Conversation ID if placeholder or None
    if "**Preparation Conversation ID:**" in content:
        content = re.sub(
            r"(\*\*Preparation Conversation ID:\*\*\s*)(`.*?`|None)",
            rf"\1`{conversation_id}`",
            content,
            count=1,
        )
    elif "**Conversation ID:**" in content:
        # Prepend Preparation Conversation ID
        content = content.replace(
            "- **Conversation ID:**",
            f"- **Preparation Conversation ID:** `{conversation_id}`\n  - **Conversation ID:**",
        )

    # Update Preparation Logs link under Execution Logs Archive
    zip_name = f"{task_id}-preparation-logs.zip"
    if "Preparation Logs:" in content:
        content = re.sub(
            r"(- Preparation Logs:\s*)(None|\[.*?\]\(.*?\)|`.*?`)",
            rf"\1[{zip_name}](./{zip_name})",
            content,
            count=1,
        )
    elif "Execution Logs Archive:" in content:
        content = re.sub(
            r"(\*\*Execution Logs Archive:\*\*\s*)(None|\[.*?\]\(.*?\)|`.*?`)?",
            rf"\1\n    - Preparation Logs: [{zip_name}](./{zip_name})",
            content,
            count=1,
        )

    return content


def finalize_preparation(
    *,
    task_arg: str,
    conversation_id: str | None = None,
    commit: bool = True,
) -> None:
    """Archive preparation logs and update task document."""
    repo_root = Path.cwd()
    task_file, location = locate_task_file(task_arg)
    print(f"📋 Found task file: {task_file.relative_to(repo_root)} (in {location})")

    task_id_match = re.search(r"(TASK-\d+)", task_file.name)
    if not task_id_match:
        raise ValueError(f"Invalid task filename {task_file.name}, must contain TASK-XXX")
    task_id = task_id_match.group(1)

    content = task_file.read_text(encoding="utf-8")
    cid = conversation_id or extract_prep_conversation_id(content)
    if not cid:
        raise ValueError(
            f"No preparation conversation ID found in {task_file.name}. Please supply --conversation-id."
        )

    archive_dir = repo_root / "docs" / "engineering" / "tasks" / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    target_zip = archive_dir / f"{task_id}-preparation-logs.zip"

    print(f"📦 Archiving preparation session logs for ID {cid}...")
    zip_conversation_logs(conversation_id=cid, zip_destination=target_zip)

    print("📝 Updating task metadata with preparation links...")
    updated_content = update_preparation_metadata(task_content=content, task_id=task_id, conversation_id=cid)
    task_file.write_text(updated_content, encoding="utf-8", newline="\n")

    if commit:
        print("📌 Committing preparation artifacts in git...")
        run_git_cmd(["add", str(task_file.relative_to(repo_root))])
        if target_zip.exists():
            run_git_cmd(["add", str(target_zip.relative_to(repo_root))])
        commit_msg = f"docs(tasks): finalize preparation phase for {task_id}"
        run_git_cmd(["commit", "-m", commit_msg])
        print(f"✅ Committed: {commit_msg}")


def main() -> None:
    """Entry point for CLI execution."""
    parser = argparse.ArgumentParser(description="Finalize task preparation and archive preparation logs.")
    parser.add_argument("task", help="Task ID or path (e.g. TASK-197)")
    parser.add_argument("--conversation-id", default=None, help="Explicit preparation conversation ID")
    parser.add_argument("--no-commit", action="store_true", help="Do not commit changes to git")
    args = parser.parse_args()

    finalize_preparation(
        task_arg=args.task,
        conversation_id=args.conversation_id,
        commit=not args.no_commit,
    )


if __name__ == "__main__":
    main()
