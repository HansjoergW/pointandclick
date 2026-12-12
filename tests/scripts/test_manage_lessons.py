"""Unit tests for manage_lessons.py script."""

from __future__ import annotations

import sys
from pathlib import Path

from tests.support.paths import REPO_ROOT

SCRIPT_DIR = REPO_ROOT / ".agents" / "skills" / "manage-lessons-learned" / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from manage_lessons import (  # ruff: ignore[module-import-not-at-top-of-file]
    graduate_lesson,
    increment_lesson_occurrence,
    parse_lessons_file,
)

SAMPLE_MD = """# Lessons Learned

## 1. Implementation & Verification

### LL-IMP-001: Central Resource Path Constant
- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-161
- **Tasks:** TASK-159, TASK-161
- **Summary:** Avoid calculating parent paths.
- **Actionable Rule:** Use SUPPORT_RESOURCES_DIR.

### LL-IMP-002: Another Learning
- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-160
- **Tasks:** TASK-160
- **Summary:** Another summary.
- **Actionable Rule:** Another rule.
"""


def test_parse_lessons_file(tmp_path: Path) -> None:
    """Verify parsing of lessons learned markdown."""
    f = tmp_path / "lessons.md"
    f.write_text(SAMPLE_MD, encoding="utf-8")

    entries = parse_lessons_file(file_path=f)
    assert len(entries) == 2
    assert entries[0].entry_id == "LL-IMP-001"
    assert entries[0].occurrences == 2
    assert entries[0].status == "ACTIVE"
    assert entries[0].tasks == ["TASK-159", "TASK-161"]


def test_increment_and_escalate_lesson(tmp_path: Path) -> None:
    """Verify counter increment and automatic escalation at threshold >= 3."""
    f = tmp_path / "lessons.md"
    f.write_text(SAMPLE_MD, encoding="utf-8")

    # Increment from 2 to 3 -> should escalate
    ok = increment_lesson_occurrence(file_path=f, entry_id="LL-IMP-001", task_id="TASK-168")
    assert ok is True

    entries = parse_lessons_file(file_path=f)
    e1 = next(e for e in entries if e.entry_id == "LL-IMP-001")
    assert e1.occurrences == 3
    assert e1.status == "ESCALATE"
    assert e1.last_seen == "TASK-168"
    assert "TASK-168" in e1.tasks


def test_graduate_lesson(tmp_path: Path) -> None:
    """Verify graduation of a lesson into a guideline rule."""
    f = tmp_path / "lessons.md"
    f.write_text(SAMPLE_MD, encoding="utf-8")

    ok = graduate_lesson(file_path=f, entry_id="LL-IMP-001", rule_id="CDE-TST-015")
    assert ok is True

    content = f.read_text(encoding="utf-8")
    assert "[GRADUATED -> CDE-TST-015]" in content


def test_graduate_lesson_blank_line_prunes_into_archive_table(tmp_path: Path) -> None:
    """Verify graduation handles blank-line status format and prunes entry into Section 5 archive table."""
    md = (
        "# Lessons Learned\n\n"
        "## 3. Implementation & Verification\n\n"
        "### LL-IMP-099: Sample Escalated Lesson\n\n"
        "- **Status:** [ESCALATE] | **Occurrences:** 4 | **Last Seen:** TASK-303\n"
        "- **Summary:** Recurring pitfall.\n"
        "- **Actionable Rule:** Enforce via static check.\n\n"
        "---\n\n"
        "## 5. Graduated Lessons Learned (Archive)\n\n"
        "| Lesson ID | Original Title | Graduated To | Note / Rule |\n"
        "| :--- | :--- | :--- | :--- |\n"
    )
    f = tmp_path / "lessons_archive.md"
    f.write_text(md, encoding="utf-8", newline="\n")

    ok = graduate_lesson(file_path=f, entry_id="LL-IMP-099", rule_id="P-CDE-TST-099")
    assert ok is True

    content = f.read_text(encoding="utf-8")
    assert "### LL-IMP-099:" not in content
    assert "| `LL-IMP-099` | Sample Escalated Lesson | `P-CDE-TST-099` | Enforce via static check. |" in content


def test_record_task_audit(tmp_path: Path) -> None:
    """Verify recording of task audit acknowledgment in frontmatter."""
    from manage_lessons import record_task_audit

    f = tmp_path / "lessons.md"
    f.write_text("---\nid: DOC-LESSONS\n---\n# Content", encoding="utf-8")

    ok = record_task_audit(
        file_path=f,
        task_id="TASK-180",
        conversation_id="conv-12345",
    )
    assert ok is True

    content = f.read_text(encoding="utf-8")
    assert "last_audited_task: TASK-180" in content
    assert "last_audited_conversation_id: conv-12345" in content


def test_increment_lesson_is_idempotent_per_task(tmp_path: Path) -> None:
    """Verify repeated increments for the same (entry_id, task_id) do not double-count."""
    f = tmp_path / "lessons.md"
    f.write_text(SAMPLE_MD, encoding="utf-8")

    first = increment_lesson_occurrence(file_path=f, entry_id="LL-IMP-001", task_id="TASK-168")
    second = increment_lesson_occurrence(file_path=f, entry_id="LL-IMP-001", task_id="TASK-168")
    assert first is True
    assert second is False

    entries = parse_lessons_file(file_path=f)
    e1 = next(e for e in entries if e.entry_id == "LL-IMP-001")
    assert e1.occurrences == 3
    assert e1.tasks.count("TASK-168") == 1
