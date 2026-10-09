"""Unit tests for TableManager and incremental task efficiency caching."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from tests.support.paths import REPO_ROOT

SKILL_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "analyze-task-efficiency" / "scripts"
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

from codebase_metrics import measure_working_tree_codebase  # ruff: ignore[module-import-not-at-top-of-file]
from models import TaskEfficiencyReport  # ruff: ignore[module-import-not-at-top-of-file]
from table_manager import TableManager  # ruff: ignore[module-import-not-at-top-of-file]


def test_measure_working_tree_codebase(tmp_path: Path) -> None:
    """Verifies that measure_working_tree_codebase counts files and lines."""
    src_dir = tmp_path / "src"
    src_dir.mkdir(parents=True)
    (src_dir / "mod1.py").write_text("a = 1\nb = 2\n", encoding="utf-8")
    (src_dir / "mod2.py").write_text("def foo():\n    pass\n", encoding="utf-8")

    test_dir = tmp_path / "tests" / "functional"
    test_dir.mkdir(parents=True)
    (test_dir / "test_mod1.py").write_text("def test_a():\n    assert True\n", encoding="utf-8")

    cm = measure_working_tree_codebase(repo_root=tmp_path)
    assert cm.src_files == 2
    assert cm.src_lines == 4
    assert cm.src_avg_lines_per_module == 2.0
    assert cm.test_files == 1
    assert cm.test_lines == 2
    assert cm.total_code_lines == 6
    assert cm.test_to_code_ratio == 0.5


def test_table_manager_record_and_render(tmp_path: Path) -> None:
    """Verifies that TableManager correctly writes JSON index and renders Markdown table."""
    mgr = TableManager(repo_root=tmp_path)

    report = TaskEfficiencyReport(
        task_id="TASK-999",
        total_steps=50,
        user_turns=5,
        planner_turns=20,
        total_tool_calls=35,
        tool_frequencies={"view_file": 20, "replace_file_content": 10},
        top_inspected_files=[],
        failed_commands_count=1,
        orientation_tool_calls_before_first_edit=4,
        lines_added=50,
        lines_deleted=20,
        net_lines_changed=30,
        modified_files_count=3,
        inspected_lines_count=500,
        read_to_write_ratio=7.1,
        effort_to_churn_ratio=50.0,
        re_edited_files_count=1,
        failed_edits_count=0,
        models_used=["Gemini 3.8 Flash (Low)"],
    )

    codebase_override = {
        "src_files": 10,
        "src_lines": 1200,
        "test_files": 8,
        "test_lines": 800,
    }

    mgr.record_task_report(report=report, codebase_override=codebase_override)

    # Check index JSON
    assert mgr.index_path.exists()
    index_data = json.loads(mgr.index_path.read_text(encoding="utf-8"))
    assert "TASK-999" in index_data
    assert index_data["TASK-999"]["lines_added"] == 50
    assert index_data["TASK-999"]["codebase_size"]["src_lines"] == 1200

    # Check Markdown table
    assert mgr.table_path.exists()
    table_content = mgr.table_path.read_text(encoding="utf-8")
    assert "# Task Efficiency & Codebase Growth Table" in table_content
    expected_row = (
        "| - | `TASK-999` | TASK-999 | 50 (5/20) | 35 (0/0) | 0 | "
        "+50 | -20 | +30 | 7.1:1 | 1 | 10 (1200) | 8 (800) | - |"
    )
    assert expected_row in table_content

    # Check HTML dashboard
    dashboard_path = mgr.reports_dir / "task_efficiency_dashboard.html"
    assert dashboard_path.exists()
    assert "Task Efficiency & Codebase Growth Dashboard" in dashboard_path.read_text(encoding="utf-8")
