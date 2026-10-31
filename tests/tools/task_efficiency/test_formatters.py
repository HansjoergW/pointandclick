"""Unit tests for efficiency report formatters and table manager phase columns."""

from __future__ import annotations

import sys
from pathlib import Path

from tests.support.paths import REPO_ROOT

SKILL_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "analyze-task-efficiency" / "scripts"
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

from tools.task_efficiency.renderers.formatters import format_single_task_markdown  # ruff: ignore[module-import-not-at-top-of-file]
from tools.task_efficiency.models import TaskEfficiencyReport  # ruff: ignore[module-import-not-at-top-of-file]
from tools.task_efficiency.renderers.retrospective import format_retrospective_section  # ruff: ignore[module-import-not-at-top-of-file]
from table_manager import TableManager  # ruff: ignore[module-import-not-at-top-of-file]


def test_format_single_task_markdown_includes_phase_metrics() -> None:
    """Verifies that format_single_task_markdown formats prep and impl breakdown correctly."""
    rep = TaskEfficiencyReport(
        task_id="TASK-175",
        total_steps=40,
        user_turns=4,
        planner_turns=16,
        total_tool_calls=25,
        tool_frequencies={"view_file": 15, "replace_file_content": 10},
        top_inspected_files=[],
        failed_commands_count=2,
        prep_failed_commands_count=1,
        impl_failed_commands_count=1,
        failed_edits_count=1,
        prep_failed_edits_count=0,
        impl_failed_edits_count=1,
        orientation_tool_calls_before_first_edit=2,
        prep_tool_calls=8,
        impl_tool_calls=17,
        prep_user_turns=2,
        impl_user_turns=2,
        prep_orientation_calls=6,
        impl_orientation_calls=2,
        has_separate_prep_log=True,
    )

    lines = format_single_task_markdown(rep=rep)
    text = "\n".join(lines)

    assert "Prep: 8 tools (2 user turns) | Impl: 17 tools (2 user turns)" in text
    assert "**Orientation Overhead:** Impl Orient: 2 calls (before first code edit) | Prep Orient: 6 calls" in text
    assert "**Failed Commands:** Total 2 (Prep: 1, Impl: 1)" in text
    assert "**Failed Edits:** Total 1 (Prep: 0, Impl: 1)" in text
    assert "Combined multi-archive logs" in text


def test_format_retrospective_section_includes_phase_metrics() -> None:
    """Verifies that format_retrospective_section outputs structured phase information."""
    rep = TaskEfficiencyReport(
        task_id="TASK-175",
        total_steps=30,
        user_turns=3,
        planner_turns=12,
        total_tool_calls=20,
        tool_frequencies={"view_file": 10},
        top_inspected_files=[],
        failed_commands_count=0,
        orientation_tool_calls_before_first_edit=1,
        prep_tool_calls=5,
        impl_tool_calls=15,
        prep_user_turns=1,
        impl_user_turns=2,
        prep_orientation_calls=4,
        impl_orientation_calls=1,
    )

    section = format_retrospective_section(report=rep)
    assert "Prep: 5 tools (1 user turns) | Impl: 15 tools (2 user turns)" in section
    assert "Impl Orient: 1 calls (before first code edit) | Prep Orient: 4 calls" in section


def test_table_manager_companion_archive_resolution(tmp_path: Path) -> None:
    """Verifies that TableManager resolves exact and compound preparation archives."""
    archive_dir = tmp_path / "archive"
    archive_dir.mkdir(parents=True)

    exact_prep = archive_dir / "TASK-143-preparation-logs.zip"
    exact_prep.write_text("dummy", encoding="utf-8")

    compound_prep = archive_dir / "TASK-115_117_118-preparation-logs.zip"
    compound_prep.write_text("dummy", encoding="utf-8")

    mgr = TableManager(repo_root=tmp_path)
    mgr.archive_dir = archive_dir

    assert mgr._resolve_companion_preparation_archive(task_id="TASK-143") == exact_prep
    assert mgr._resolve_companion_preparation_archive(task_id="TASK-115") == compound_prep
    assert mgr._resolve_companion_preparation_archive(task_id="TASK-117") == compound_prep
    assert mgr._resolve_companion_preparation_archive(task_id="TASK-118") == compound_prep
    assert mgr._resolve_companion_preparation_archive(task_id="TASK-999") is None
