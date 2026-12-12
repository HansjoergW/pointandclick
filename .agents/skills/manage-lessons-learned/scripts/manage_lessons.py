"""Manager for repository lessons learned and recurrence lifecycle."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# Fix Unicode output issues on Windows terminals
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ESCALATION_THRESHOLD = 3


@dataclass
class LessonEntry:
    """Represents a single parsed lesson learned item."""

    entry_id: str
    title: str
    status: str
    occurrences: int
    last_seen: str
    tasks: list[str]
    category: str


def parse_lessons_file(*, file_path: Path) -> list[LessonEntry]:
    """Parse structured lessons from markdown file.

    Args:
        file_path: Path to docs/engineering/lessons_learned.md

    Returns:
        List of LessonEntry instances.
    """
    if not file_path.exists():
        return []

    content = file_path.read_text(encoding="utf-8")
    entries: list[LessonEntry] = []
    current_category = "General"

    cat_pattern = re.compile(r"^##\s+\d+\.\s+(.+)$")
    header_pattern = re.compile(r"^###\s+([A-Z]+-[A-Z]+-\d+):\s+(.+)$")
    meta_pattern = re.compile(
        r"-\s+\*\*Status:\*\*\s+\[?([A-Z_]+)(?:\s*->\s*[^\]]+)?\]?\s+\|\s+"
        r"\*\*Occurrences:\*\*\s+(\d+)\s+\|\s+\*\*Last Seen:\*\*\s+(TASK-\w+)"
    )
    tasks_pattern = re.compile(r"-\s+\*\*Tasks:\*\*\s+(.+)")

    lines = content.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        cat_match = cat_pattern.match(line)
        if cat_match:
            current_category = cat_match.group(1).strip()
            i += 1
            continue

        header_match = header_pattern.match(line)
        if header_match:
            entry_id = header_match.group(1).strip()
            title = header_match.group(2).strip()
            status = "ACTIVE"
            occurrences = 1
            last_seen = ""
            tasks: list[str] = []

            # Check next lines for metadata
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("### "):
                subline = lines[j].strip()
                meta_match = meta_pattern.search(subline)
                if meta_match:
                    status = meta_match.group(1).strip()
                    occurrences = int(meta_match.group(2))
                    last_seen = meta_match.group(3).strip()

                tasks_match = tasks_pattern.search(subline)
                if tasks_match:
                    raw_tasks = tasks_match.group(1).strip()
                    tasks = [t.strip() for t in raw_tasks.split(",") if t.strip()]
                j += 1

            entries.append(
                LessonEntry(
                    entry_id=entry_id,
                    title=title,
                    status=status,
                    occurrences=occurrences,
                    last_seen=last_seen,
                    tasks=tasks,
                    category=current_category,
                )
            )
            i = j
            continue
        i += 1

    return entries


def increment_lesson_occurrence(
    *,
    file_path: Path,
    entry_id: str,
    task_id: str,
) -> bool:
    """Increment the occurrence counter for a given lesson learned ID.

    If occurrences reaches ESCALATION_THRESHOLD, automatically mark as [ESCALATE].

    Args:
        file_path: Path to lessons_learned.md.
        entry_id: ID of the lesson (e.g. LL-IMP-001).
        task_id: Active task ID (e.g. TASK-168).

    Returns:
        True if updated, False otherwise.
    """
    if not file_path.exists():
        return False

    content = file_path.read_text(encoding="utf-8")
    header_regex = re.compile(rf"(###\s+{re.escape(entry_id)}:.*?\n)")
    match = header_regex.search(content)
    if not match:
        return False

    # Find the block after header
    start_pos = match.end()
    # Find next section or end
    next_match = re.search(r"\n###\s+", content[start_pos:])
    block_end = start_pos + next_match.start() if next_match else len(content)
    block = content[start_pos:block_end]

    meta_regex = re.compile(
        r"-\s+\*\*Status:\*\*\s+\[?([A-Z_]+)(?:\s*->\s*[^\]]+)?\]?\s+\|\s+"
        r"\*\*Occurrences:\*\*\s+(\d+)\s+\|\s+\*\*Last Seen:\*\*\s+(TASK-\w+)"
    )
    meta_m = meta_regex.search(block)
    if not meta_m:
        return False

    current_status = meta_m.group(1)
    last_seen = meta_m.group(3)
    tasks_regex = re.compile(r"-\s+\*\*Tasks:\*\*\s+(.+)")
    tasks_m = tasks_regex.search(block)
    existing_tasks = [t.strip() for t in tasks_m.group(1).split(",") if t.strip()] if tasks_m else []

    if task_id in existing_tasks or last_seen == task_id:
        new_content = update_lessons_metadata(content=content, task_id=task_id)
        if new_content != content:
            file_path.write_text(new_content, encoding="utf-8", newline="\n")
        return False

    new_count = int(meta_m.group(2)) + 1
    new_status = current_status
    if current_status == "ACTIVE" and new_count >= ESCALATION_THRESHOLD:
        new_status = "ESCALATE"

    new_meta = f"- **Status:** [{new_status}] | **Occurrences:** {new_count} | **Last Seen:** {task_id}"
    block = meta_regex.sub(new_meta, block, count=1)

    if tasks_m:
        existing_tasks.append(task_id)
        new_tasks_line = f"- **Tasks:** {', '.join(existing_tasks)}"
        block = tasks_regex.sub(new_tasks_line, block, count=1)

    new_content = content[:start_pos] + block + content[block_end:]
    # Automatically update last_audited metadata on increment
    new_content = update_lessons_metadata(content=new_content, task_id=task_id)
    file_path.write_text(new_content, encoding="utf-8", newline="\n")
    return True


def update_lessons_metadata(
    *,
    content: str,
    task_id: str,
    conversation_id: str | None = None,
) -> str:
    """Update or inject last_audited_task and last_audited_conversation_id in frontmatter."""
    fm_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not fm_match:
        return content

    fm_text = fm_match.group(1)
    if "last_audited_task:" in fm_text:
        fm_text = re.sub(r"last_audited_task:\s*.+", f"last_audited_task: {task_id}", fm_text)
    else:
        fm_text += f"\nlast_audited_task: {task_id}"

    if conversation_id:
        if "last_audited_conversation_id:" in fm_text:
            fm_text = re.sub(
                r"last_audited_conversation_id:\s*.+",
                f"last_audited_conversation_id: {conversation_id}",
                fm_text,
            )
        else:
            fm_text += f"\nlast_audited_conversation_id: {conversation_id}"

    return f"---\n{fm_text.strip()}\n---" + content[fm_match.end() :]


def record_task_audit(
    *,
    file_path: Path,
    task_id: str,
    conversation_id: str | None = None,
) -> bool:
    """Record an audit acknowledgment in lessons_learned.md frontmatter.

    Used when a task was evaluated during retrospective synthesis and had zero friction.

    Args:
        file_path: Path to docs/engineering/lessons_learned.md.
        task_id: Active task ID (e.g. TASK-178).
        conversation_id: Optional conversation ID string.

    Returns:
        True if updated, False otherwise.
    """
    if not file_path.exists():
        return False

    content = file_path.read_text(encoding="utf-8")
    updated = update_lessons_metadata(
        content=content,
        task_id=task_id,
        conversation_id=conversation_id,
    )
    file_path.write_text(updated, encoding="utf-8", newline="\n")
    return True


def graduate_lesson(
    *,
    file_path: Path,
    entry_id: str,
    rule_id: str,
) -> bool:
    """Graduate a lesson learned item into a formal guideline rule.

    Args:
        file_path: Path to lessons_learned.md.
        entry_id: Lesson ID (e.g. LL-IMP-001).
        rule_id: Guideline rule ID (e.g. CDE-TST-012).

    Returns:
        True if updated, False otherwise.
    """
    if not file_path.exists():
        return False

    content = file_path.read_text(encoding="utf-8")
    block_pattern = re.compile(
        rf"(?ms)^###\s+{re.escape(entry_id)}:\s*(?P<title>[^\n]+)\n+-\s+\*\*Status:\*\*\s+\[?[A-Z_]+(?:\s*->\s*[^\]]+)?\]?(?P<body>.*?)(?=\n###\s+LL-|\n---\n|\n##\s+|\Z)"
    )
    match = block_pattern.search(content)
    if match is None:
        return False

    title = match.group("title").strip()
    archive_header = "## 5. Graduated Lessons Learned (Archive)"
    if archive_header in content:
        # Remove the graduated block from the active buffer and append a compact row to Section 5
        pruned = content[: match.start()] + content[match.end() :]
        pruned = re.sub(r"\n{3,}", "\n\n", pruned).rstrip() + "\n"
        rule_match = re.search(r"-\s+\*\*Actionable Rule:\*\*\s*(.+)", match.group("body"))
        note = rule_match.group(1).strip() if rule_match else f"Enforced via `{rule_id}`."
        archive_row = f"| `{entry_id}` | {title} | `{rule_id}` | {note} |\n"
        if f"| `{entry_id}` |" not in pruned:
            pruned = pruned + archive_row
        file_path.write_text(pruned, encoding="utf-8", newline="\n")
        return True

    status_pattern = re.compile(
        rf"(###\s+{re.escape(entry_id)}:.*?\n+-\s+\*\*Status:\*\*)\s+\[?[A-Z_]+(?:\s*->\s*[^\]]+)?\]?"
    )
    new_content, count = status_pattern.subn(lambda m: f"{m.group(1)} [GRADUATED -> {rule_id}]", content, count=1)
    if count > 0:
        file_path.write_text(new_content, encoding="utf-8", newline="\n")
        return True
    return False


def main() -> None:
    """CLI entrypoint for managing lessons learned."""
    parser = argparse.ArgumentParser(description="Manage lessons learned repository.")
    subparsers = parser.add_subparsers(dest="command")

    # list
    list_p = subparsers.add_parser("list", help="List parsed lessons learned.")
    list_p.add_argument("--escalate", action="store_true", help="Show only items needing escalation")
    list_p.add_argument("--active", action="store_true", help="Show only active/escalating items")

    # increment
    inc_p = subparsers.add_parser("increment", help="Increment occurrences of a lesson.")
    inc_p.add_argument("id", help="Lesson ID (e.g. LL-IMP-001)")
    inc_p.add_argument("task", help="Task ID (e.g. TASK-168)")

    # graduate
    grad_p = subparsers.add_parser("graduate", help="Graduate a lesson into a guideline.")
    grad_p.add_argument("id", help="Lesson ID")
    grad_p.add_argument("rule_id", help="Target rule ID (e.g. CDE-TST-012)")

    # audit
    audit_p = subparsers.add_parser("audit", help="Acknowledge task review in lessons_learned.md frontmatter.")
    audit_p.add_argument("task", help="Task ID (e.g. TASK-178)")
    audit_p.add_argument("--conversation-id", default=None, help="Optional conversation ID")

    args = parser.parse_args()
    repo_root = Path.cwd()
    lessons_file = repo_root / "docs" / "engineering" / "lessons_learned.md"

    if args.command == "list":
        entries = parse_lessons_file(file_path=lessons_file)
        if args.escalate:
            entries = [e for e in entries if e.status == "ESCALATE"]
        elif args.active:
            entries = [e for e in entries if e.status in ("ACTIVE", "ESCALATE")]

        print(f"📖 Lessons Learned ({len(entries)} items):")
        for e in entries:
            tag = f"[{e.status}]"
            escalate_warn = " ⚠️ NEEDS GUIDELINE ESCALATION" if e.status == "ESCALATE" else ""
            print(f"  - {e.entry_id}: {e.title} {tag} (Count: {e.occurrences}, Last: {e.last_seen}){escalate_warn}")

    elif args.command == "increment":
        ok = increment_lesson_occurrence(file_path=lessons_file, entry_id=args.id, task_id=args.task)
        if ok:
            print(f"✅ Incremented {args.id} for task {args.task}.")
        else:
            print(f"❌ Failed to find or increment {args.id}.")
            sys.exit(1)

    elif args.command == "graduate":
        ok = graduate_lesson(file_path=lessons_file, entry_id=args.id, rule_id=args.rule_id)
        if ok:
            print(f"🎓 Graduated {args.id} -> {args.rule_id}.")
        else:
            print(f"❌ Failed to graduate {args.id}.")
            sys.exit(1)

    elif args.command == "audit":
        ok = record_task_audit(
            file_path=lessons_file,
            task_id=args.task,
            conversation_id=args.conversation_id,
        )
        if ok:
            print(f"✅ Audited task {args.task} in lessons_learned.md frontmatter.")
        else:
            print("❌ Failed to audit task in lessons_learned.md.")
            sys.exit(1)


if __name__ == "__main__":
    main()
