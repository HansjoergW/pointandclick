#!/usr/bin/env python3
"""Deterministic ASE task scaffolder composing base template + type-specific overlays (HRN-TSK-001).

Usage:
    poetry run python .agents/skills/create-task/scripts/create_task.py \
        --type FEATURE_IMPLEMENTATION --title "My Feature" [--conversation-id <ID>]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.ase_compliance.governance.task.validator import (  # ruff: ignore[module-import-not-at-top-of-file]
    BUG_FIX_QA_CHECKBOX,
    HARNESS_QA_CHECKBOX,
    REFACTORING_QA_CHECKBOX,
    SUBAGENT_AUDIT_QA_CHECKBOX,
    VALID_TASK_TYPES,
    validate_task_file,
)

SECTION_I3_OVERLAYS: dict[str, str] = {
    "FEATURE_IMPLEMENTATION": """#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `<SPEC-ID>` | Feature / Constraint | <Concise summary> | [ ] | [ ] | [ ] |
""",
    "BUG_FIX": """#### Bug Reproduction & Root Cause
- **Observed Behavior:** ...
- **Expected Behavior:** ...
- **Root Cause Hypothesis:** ...
""",
    "REFACTORING": """#### Behavior-Preservation Invariants
- ...
""",
    "HARNESS_OPTIMIZATION": """#### Target Friction / Governance Scope
- **Source / Trigger:** [LL-XXX / Guideline Rule / Workflow Gap]
- **Affected Skills / Scripts / Rules:** ...
""",
    "GENERAL": "",
}

SECTION_QA_OVERLAYS: dict[str, str] = {
    "FEATURE_IMPLEMENTATION": f"- [ ] {SUBAGENT_AUDIT_QA_CHECKBOX}\n",
    "BUG_FIX": f"- [ ] {BUG_FIX_QA_CHECKBOX}\n",
    "REFACTORING": f"- [ ] {REFACTORING_QA_CHECKBOX}\n- [ ] {SUBAGENT_AUDIT_QA_CHECKBOX}\n",
    "HARNESS_OPTIMIZATION": f"- [ ] {HARNESS_QA_CHECKBOX}\n- [ ] {SUBAGENT_AUDIT_QA_CHECKBOX}\n",
    "GENERAL": "",
}

_TASK_ID_PATTERN = re.compile(r"^TASK-(\d+)")


def slugify_title(*, title: str) -> str:
    """Convert a human-readable task title into a lowercase hyphenated slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", title.strip().lower()).strip("-")
    return cleaned or "untitled-task"


def compute_next_task_number(*, tasks_root: Path) -> int:
    """Scan planned/, active/, and archive/ to find the next sequential task number."""
    highest = 0
    for subdir in ("planned", "active", "archive"):
        folder = tasks_root / subdir
        if not folder.is_dir():
            continue
        for entry in folder.glob("TASK-*.md"):
            match = _TASK_ID_PATTERN.match(entry.name)
            if match:
                highest = max(highest, int(match.group(1)))
    return highest + 1


def render_task_markdown(
    *,
    base_template: str,
    task_number: int,
    title: str,
    task_type: str,
    conversation_id: str | None = None,
) -> str:
    """Compose a complete task markdown document from base_template + type-specific overlays."""
    if task_type not in VALID_TASK_TYPES:
        raise ValueError(f"Unsupported task_type '{task_type}'. Allowed: {', '.join(VALID_TASK_TYPES)}")

    num_str = f"{task_number:03d}"
    task_id = f"TASK-{num_str}"
    type_tag = task_type.lower()

    content = base_template.replace("\r\n", "\n")
    content = content.replace("id: TASK-000", f"id: {task_id}", 1)
    content = content.replace("title: task_template", f"title: {title}", 1)
    content = content.replace("task_type: FEATURE_IMPLEMENTATION", f"task_type: {task_type}", 1)
    content = content.replace(
        'description: "Task TASK-000: task_template."',
        f'description: "Task {task_id}: {title}."',
        1,
    )
    content = content.replace(
        "tags: [task, feature_implementation, template]",
        f"tags: [task, {type_tag}]",
        1,
    )
    content = content.replace("# TASK-[ID]: [Title]", f"# {task_id}: {title}", 1)
    content = content.replace(
        "- **Status:** PLANNED | UNDER_REVIEW | READY_TO_IMPLEMENT | IN_PROGRESS | VALIDATING | COMPLETED",
        "- **Status:** PLANNED",
        1,
    )
    content = re.sub(
        r"- \*\*Task Type:\*\* [A-Z_ |]+",
        f"- **Task Type:** {task_type}",
        content,
        count=1,
    )
    prep_val = f"`{conversation_id}`" if conversation_id else "`None`"
    content = content.replace("`[Insert Preparation Conversation ID here]`", prep_val, 1)
    content = content.replace("`[Insert Implementation Conversation ID here]`", "`None`", 1)
    content = content.replace("`[Insert Retrospective Conversation ID here]`", "`None`", 1)
    content = content.replace("TASK-[ID]", task_id)

    i3_overlay = SECTION_I3_OVERLAYS[task_type]
    if i3_overlay:
        anchor = "- **Data Model Changes:**"
        if anchor in content:
            content = content.replace(anchor, f"{i3_overlay}\n{anchor}", 1)

    qa_overlay = SECTION_QA_OVERLAYS[task_type]
    if qa_overlay:
        qa_anchor = "- [ ] Test coverage meets the framework's threshold requirements (90%+).\n"
        if qa_anchor in content:
            content = content.replace(qa_anchor, f"{qa_anchor}{qa_overlay}", 1)

    return content


def scaffold_task(
    *,
    title: str,
    task_type: str,
    repo_root: Path = REPO_ROOT,
    slug: str | None = None,
    conversation_id: str | None = None,
) -> Path:
    """Create a new task file in docs/engineering/tasks/planned/ and validate --stage draft."""
    tasks_root = repo_root / "docs" / "engineering" / "tasks"
    template_path = tasks_root / "task_template.md"
    if not template_path.is_file():
        raise FileNotFoundError(f"Canonical task template not found: {template_path}")

    task_number = compute_next_task_number(tasks_root=tasks_root)
    final_slug = slugify_title(title=slug or title)
    planned_dir = tasks_root / "planned"
    planned_dir.mkdir(parents=True, exist_ok=True)
    target_path = planned_dir / f"TASK-{task_number:03d}-{final_slug}.md"

    rendered = render_task_markdown(
        base_template=template_path.read_text(encoding="utf-8"),
        task_number=task_number,
        title=title,
        task_type=task_type,
        conversation_id=conversation_id,
    )
    target_path.write_text(rendered, encoding="utf-8", newline="\n")

    validation = validate_task_file(task_path=target_path, stage="draft", repo_root=repo_root)
    if not validation.is_valid:
        details = "; ".join(f"[{i.code}] {i.message}" for i in validation.issues)
        raise RuntimeError(f"Scaffolded task failed --stage draft validation: {details}")

    return target_path


def main(*, argv: list[str] | None = None) -> int:
    """CLI entry point for create_task.py."""
    parser = argparse.ArgumentParser(description="Scaffold a new ASE task from base template + type overlay.")
    parser.add_argument("--type", dest="task_type", choices=VALID_TASK_TYPES, required=True, help="Task type.")
    parser.add_argument("--title", required=True, help="Human-readable task title.")
    parser.add_argument("--slug", default=None, help="Optional filename slug override.")
    parser.add_argument("--conversation-id", default=None, help="Optional preparation conversation ID.")
    args = parser.parse_args(argv)

    created = scaffold_task(
        title=args.title,
        task_type=args.task_type,
        slug=args.slug,
        conversation_id=args.conversation_id,
    )
    print(f"Created {created.relative_to(REPO_ROOT).as_posix()} ({args.task_type}, --stage draft verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
