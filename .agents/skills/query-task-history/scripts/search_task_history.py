#!/usr/bin/env python3
"""Search and investigate task history across task markdown files and conversation logs.

This script allows searching:
1. Task markdown files (WHAT, HOW, QA sections, titles, goals).
2. Conversation transcripts inside archived TASK-XXX-logs.zip files.
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

# Ensure UTF-8 output on standard out across Windows consoles
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


@dataclass
class TaskMatch:
    """Represents a matched task or conversation event."""

    task_id: str
    task_file: Path
    title: str
    status: str
    section_matches: list[tuple[str, str]]
    conversation_matches: list[dict[str, str]]


def clean_user_content(content: str) -> str:
    """Extract clean user request text from USER_INPUT payload."""
    if not content:
        return ""
    m = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", content, re.DOTALL)
    if m:
        return m.group(1).strip()
    return content.strip()


def search_task_file(task_path: Path, keywords: list[str]) -> tuple[str, str, list[tuple[str, str]]]:
    """Search markdown task file for keywords."""
    title = task_path.stem
    status = "UNKNOWN"
    matches: list[tuple[str, str]] = []

    try:
        text = task_path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return title, status, [("Error", f"Failed to read file: {e}")]

    # Extract title from frontmatter or H1
    title_match = re.search(r"^title:\s*(.+)$", text, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
    else:
        h1_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1).strip()

    status_match = re.search(r"^\s*-\s*\*\*Status:\*\*\s*(.+)$", text, re.MULTILINE | re.IGNORECASE)
    if not status_match:
        status_match = re.search(r"^status:\s*(.+)$", text, re.MULTILINE | re.IGNORECASE)
    if status_match:
        status = status_match.group(1).strip()

    # Search in sections
    sections = re.split(r"(?m)^##\s+", text)
    for sec in sections:
        if not sec.strip():
            continue
        sec_lines = sec.strip().split("\n", 1)
        sec_header = sec_lines[0].strip()
        sec_body = sec_lines[1] if len(sec_lines) > 1 else ""

        for kw in keywords:
            if re.search(re.escape(kw), sec, re.IGNORECASE):
                # find matching snippet
                for line in sec_body.splitlines():
                    if re.search(re.escape(kw), line, re.IGNORECASE):
                        matches.append((sec_header, line.strip()[:200]))
                        break
                break

    return title, status, matches


def search_task_logs(
    zip_path: Path,
    keywords: list[str],
    user_only: bool = False,
    max_results: int = 15,
) -> list[dict[str, str]]:
    """Search inside TASK-XXX-logs.zip transcript.jsonl for keywords."""
    log_matches: list[dict[str, str]] = []
    if not zip_path.is_file():
        return log_matches

    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            transcript_name = None
            if "transcript.jsonl" in z.namelist():
                transcript_name = "transcript.jsonl"
            elif "transcript_full.jsonl" in z.namelist():
                transcript_name = "transcript_full.jsonl"

            if not transcript_name:
                return log_matches

            with z.open(transcript_name) as f:
                step_idx = 0
                for line in f:
                    try:
                        entry = json.loads(line.decode("utf-8", errors="replace"))
                    except Exception:
                        continue

                    step_idx = entry.get("step_index", step_idx + 1)
                    entry_type = entry.get("type", "")
                    entry_source = entry.get("source", "")
                    content = entry.get("content") or ""

                    actor = "User" if entry_source == "USER_EXPLICIT" or entry_type == "USER_INPUT" else "Agent"
                    if user_only and actor != "User":
                        continue

                    # Check tool calls
                    tool_descriptions = []
                    if actor == "Agent":
                        tool_calls = entry.get("tool_calls") or []
                        for tc in tool_calls:
                            t_name = tc.get("name", "")
                            t_args = tc.get("args", {})
                            if isinstance(t_args, dict):
                                summary = t_args.get("Description") or t_args.get("Instruction") or t_args.get("toolSummary") or ""
                                if summary:
                                    tool_descriptions.append(f"[{t_name}]: {summary}")

                    combined_text = content + "\n" + "\n".join(tool_descriptions)

                    for kw in keywords:
                        if re.search(re.escape(kw), combined_text, re.IGNORECASE):
                            cleaned = clean_user_content(content) if actor == "User" else content.strip()
                            snippet = cleaned[:350] if cleaned else "\n".join(tool_descriptions)[:350]
                            if not snippet and tool_descriptions:
                                snippet = "\n".join(tool_descriptions)[:350]

                            if snippet:
                                log_matches.append({
                                    "step": str(step_idx),
                                    "actor": actor,
                                    "type": entry_type,
                                    "snippet": snippet.replace("\r", " ").replace("\n", " "),
                                })
                            break

                    if len(log_matches) >= max_results:
                        break
    except Exception as e:
        log_matches.append({"step": "?", "actor": "System", "type": "ERROR", "snippet": f"Failed reading zip: {e}"})

    return log_matches


def main() -> None:
    """CLI Entry point."""
    parser = argparse.ArgumentParser(
        description="Search task documentation and conversation transcripts to explain decisions and feature history.",
    )
    parser.add_argument("query", nargs="*", help="Keywords to search for (or task ID e.g. TASK-090).")
    parser.add_argument("--task", "-t", type=str, help="Specific task ID to inspect (e.g. TASK-090 or 90).")
    parser.add_argument("--user-only", "-u", action="store_true", help="Filter transcripts for User inputs only.")
    parser.add_argument("--logs-only", action="store_true", help="Search only conversation logs.")
    parser.add_argument("--tasks-only", action="store_true", help="Search only task markdown files.")
    parser.add_argument("--root", type=str, default=".", help="Project root directory.")
    parser.add_argument("--max-matches", type=int, default=15, help="Max transcript matches per task.")

    args = parser.parse_args()

    project_root = Path(args.root).resolve()
    tasks_archive_dir = project_root / "docs" / "engineering" / "tasks" / "archive"
    tasks_active_dir = project_root / "docs" / "engineering" / "tasks" / "active"
    tasks_planned_dir = project_root / "docs" / "engineering" / "tasks" / "planned"

    keywords = [kw for kw in args.query if not kw.upper().startswith("TASK-")]

    # Format specific task ID if supplied in query or option
    target_task_id = None
    if args.task:
        t = args.task.upper()
        if not t.startswith("TASK-"):
            if t.isdigit():
                t = f"TASK-{int(t):03d}"
            else:
                t = f"TASK-{t}"
        target_task_id = t

    for kw in list(args.query):
        if kw.upper().startswith("TASK-"):
            target_task_id = kw.upper()
            break

    if not keywords and not target_task_id:
        parser.print_help()
        sys.exit(1)

    # Collect task markdown files
    task_files: list[Path] = []
    for d in (tasks_archive_dir, tasks_active_dir, tasks_planned_dir):
        if d.is_dir():
            task_files.extend(d.glob("TASK-*.md"))

    task_files = sorted(set(task_files), key=lambda p: p.name)

    results: list[TaskMatch] = []

    for tf in task_files:
        task_id_match = re.search(r"(TASK-\d+)", tf.name)
        current_id = task_id_match.group(1) if task_id_match else tf.stem

        if target_task_id and current_id != target_task_id:
            continue

        sec_matches: list[tuple[str, str]] = []
        search_terms = keywords if keywords else ([target_task_id] if target_task_id else [])
        title, status, found_sec = search_task_file(tf, search_terms)
        if not args.logs_only:
            sec_matches = found_sec

        # Check logs zip
        conv_matches: list[dict[str, str]] = []
        if not args.tasks_only:
            zip_file = tf.parent / f"{current_id}-logs.zip"
            if zip_file.is_file():
                conv_matches = search_task_logs(
                    zip_file,
                    search_terms,
                    user_only=args.user_only,
                    max_results=args.max_matches,
                )

        # Include if target matches or any matches found
        if target_task_id or sec_matches or conv_matches:
            results.append(TaskMatch(
                task_id=current_id,
                task_file=tf,
                title=title,
                status=status,
                section_matches=sec_matches,
                conversation_matches=conv_matches,
            ))

    # Output formatted report
    terms_str = ", ".join(keywords) if keywords else target_task_id
    print("\n========================================================")
    print(f" Task History Search Results for: {terms_str}")
    print("========================================================\n")

    if not results:
        print("No matching tasks or conversation log entries found.")
        return

    for res in results:
        print(f"[{res.task_id}] {res.title} (Status: {res.status})")
        print(f"File: {res.task_file.relative_to(project_root)}")

        if res.section_matches:
            print("  --- Task Documentation Matches ---")
            for sec_name, snippet in res.section_matches:
                print(f"    - [{sec_name}]: {snippet}")

        if res.conversation_matches:
            print("  --- Conversation Log Transcript Matches ---")
            for m in res.conversation_matches:
                print(f"    - Step {m['step']} ({m['actor']}): {m['snippet']}")

        print()


if __name__ == "__main__":
    main()
