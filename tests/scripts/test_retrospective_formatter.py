"""Unit tests for retrospective_formatter."""

from __future__ import annotations

import sys

from tests.support.paths import REPO_ROOT

# Add analyze-task-efficiency scripts to path
SCRIPT_DIR = REPO_ROOT / ".agents" / "skills" / "analyze-task-efficiency" / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from models import FileInspectionStat, TaskEfficiencyReport  # ruff: ignore[module-import-not-at-top-of-file]
from retrospective_formatter import format_retrospective_section  # ruff: ignore[module-import-not-at-top-of-file]


def test_format_retrospective_section_clean() -> None:
    """Tests formatting of Section IV when no friction loops exist."""
    report = TaskEfficiencyReport(
        task_id="TASK-999",
        total_steps=10,
        user_turns=3,
        planner_turns=7,
        total_tool_calls=12,
        tool_frequencies={"view_file": 4, "run_command": 8},
        top_inspected_files=[FileInspectionStat(file_path="src/main.py", inspection_count=2)],
        failed_commands_count=0,
        orientation_tool_calls_before_first_edit=2,
        lines_added=45,
        lines_deleted=10,
        net_lines_changed=35,
        modified_files_count=2,
        read_to_write_ratio=0.5,
        ast_to_view_ratio=1.2,
        targeted_inspection_ratio=0.8,
    )

    markdown = format_retrospective_section(report=report)

    assert "## IV. Retrospective & Efficiency Analysis" in markdown
    assert "### 1. Quantitative Metrics" in markdown
    assert "3 user turns / 7 agent steps" in markdown
    assert "`run_command`: 8" in markdown
    assert "+45 / -10 lines" in markdown
    assert "### 2. File Inspection Hotspots & Friction Loops" in markdown
    assert "Inspection Hotspots:** None" in markdown
    assert "### 3. Detected Recurrences & Lessons Evaluated" in markdown
    assert "### 4. Actionable Lessons Learned for Repository" in markdown
    assert "- None" in markdown


def test_format_retrospective_section_with_hotspots_and_learnings() -> None:
    """Tests formatting with hotspots, friction loops, and custom learnings."""
    report = TaskEfficiencyReport(
        task_id="TASK-999",
        total_steps=25,
        user_turns=5,
        planner_turns=20,
        total_tool_calls=40,
        tool_frequencies={"view_file": 20, "replace_file_content": 10, "run_command": 10},
        top_inspected_files=[
            FileInspectionStat(file_path="src/heavy_module.py", inspection_count=5),
            FileInspectionStat(file_path="src/other.py", inspection_count=2),
        ],
        failed_commands_count=1,
        orientation_tool_calls_before_first_edit=15,
        inspection_loops=["Repeated view_file on src/heavy_module.py lines 1-100"],
        recommendations=["Decompose src/heavy_module.py to reduce inspection loops"],
        lines_added=120,
        lines_deleted=30,
        net_lines_changed=90,
        modified_files_count=3,
        read_to_write_ratio=2.5,
        ast_to_view_ratio=0.2,
        targeted_inspection_ratio=0.4,
    )

    learnings = [
        "LL-IMP-001: Centralize test fixtures instead of deep relative paths.",
        "LL-TSK-002: Check test file size before implementing.",
    ]

    markdown = format_retrospective_section(report=report, custom_learnings=learnings)

    assert "`heavy_module.py` (5 views): `src/heavy_module.py`" in markdown
    assert "Repeated view_file on src/heavy_module.py" in markdown
    assert "Decompose src/heavy_module.py" in markdown
    assert "LL-IMP-001: Centralize test fixtures" in markdown
    assert "LL-TSK-002: Check test file size" in markdown


def test_extract_existing_learnings_default_none() -> None:
    """Tests extracting learnings when only placeholder '- None' is present."""
    from retrospective_formatter import extract_existing_learnings

    content = """
## IV. Retrospective & Efficiency Analysis

### 4. Actionable Lessons Learned for Repository
- None

## V. Post-Implementation & Archiving
"""
    assert extract_existing_learnings(task_content=content) == []


def test_extract_existing_learnings_with_custom_entries() -> None:
    """Tests extracting customized bullet points."""
    from retrospective_formatter import extract_existing_learnings

    content = """
## IV. Retrospective & Efficiency Analysis

### 4. Actionable Lessons Learned for Repository
- LL-IMP-001: Centralize test fixture paths.
- LL-TOL-003: Use targeted AST searches for path constants.

## V. Post-Implementation & Archiving
"""
    learnings = extract_existing_learnings(task_content=content)
    assert len(learnings) == 2
    assert "- LL-IMP-001: Centralize test fixture paths." in learnings
    assert "- LL-TOL-003: Use targeted AST searches for path constants." in learnings
