"""Unit tests for EfficiencyDatabase SQLite backend."""

from __future__ import annotations

from pathlib import Path

from tools.task_efficiency.db import EfficiencyDatabase
from tools.task_efficiency.models import FileInspectionStat, TaskEfficiencyReport


def _create_sample_report(*, task_id: str = "TASK-100") -> TaskEfficiencyReport:
    """Create a sample TaskEfficiencyReport for testing."""
    return TaskEfficiencyReport(
        task_id=task_id,
        total_steps=42,
        user_turns=5,
        planner_turns=18,
        total_tool_calls=25,
        tool_frequencies={"view_file": 15, "replace_file_content": 8, "run_command": 2},
        top_inspected_files=[
            FileInspectionStat(file_path="src/pacframework/scene.py", inspection_count=5),
            FileInspectionStat(file_path="tests/test_scene.py", inspection_count=3),
        ],
        failed_commands_count=1,
        orientation_tool_calls_before_first_edit=3,
        lines_added=40,
        lines_deleted=10,
        net_lines_changed=30,
        modified_files_count=2,
        inspected_lines_count=350,
        read_to_write_ratio=7.0,
        effort_to_churn_ratio=50.0,
        models_used=["Gemini 3.8 Flash"],
        recommendations=["Module split suggested"],
    )


def test_db_initialization_and_schema(tmp_path: Path) -> None:
    """Verifies that EfficiencyDatabase initializes and creates schema cleanly."""
    db_file = tmp_path / "test_eff.db"
    db = EfficiencyDatabase(db_path=db_file)
    assert db_file.exists()

    all_tasks = db.get_all_tasks()
    assert all_tasks == []


def test_upsert_and_fetch_task_report(tmp_path: Path) -> None:
    """Verifies storing, updating and retrieving a TaskEfficiencyReport."""
    db = EfficiencyDatabase(db_path=tmp_path / "test.db")
    report = _create_sample_report(task_id="TASK-101")
    codebase_size = {
        "src_files": 12,
        "src_lines": 1400,
        "src_avg_lines_per_module": 116.7,
        "test_files": 10,
        "test_lines": 800,
        "test_avg_lines_per_module": 80.0,
        "total_code_lines": 2200,
        "test_to_code_ratio": 0.57,
    }

    db.upsert_task_report(
        report=report,
        codebase_size=codebase_size,
        commit_hash="abc1234",
        commit_timestamp="2026-10-10T12:00:00Z",
        task_title="Test Task Implementation",
        task_type="FEATURE_IMPLEMENTATION",
    )

    task = db.get_task(task_id="TASK-101")
    assert task is not None
    assert task["task_id"] == "TASK-101"
    assert task["task_title"] == "Test Task Implementation"
    assert task["task_type"] == "FEATURE_IMPLEMENTATION"
    assert task["total_steps"] == 42
    assert task["tool_frequencies"]["view_file"] == 15
    assert len(task["top_inspected_files"]) == 2
    assert task["codebase_size"]["src_lines"] == 1400
    assert task["models_used"] == ["Gemini 3.8 Flash"]


def test_analytical_queries(tmp_path: Path) -> None:
    """Verifies analytical query methods for hotspots and tool distribution."""
    db = EfficiencyDatabase(db_path=tmp_path / "test.db")
    r1 = _create_sample_report(task_id="TASK-201")
    r2 = _create_sample_report(task_id="TASK-202")
    r2.tool_frequencies = {"view_file": 10, "run_command": 5}
    r2.top_inspected_files = [
        FileInspectionStat(file_path="src/pacframework/scene.py", inspection_count=7),
    ]

    db.upsert_task_report(report=r1, task_type="FEATURE_IMPLEMENTATION")
    db.upsert_task_report(report=r2, task_type="BUG_FIX")

    hotspots = db.query_top_inspected_files(limit=5)
    assert len(hotspots) >= 1
    # src/pacframework/scene.py was inspected 5 + 7 = 12 times across 2 tasks
    assert hotspots[0][0] == "src/pacframework/scene.py"
    assert hotspots[0][1] == 12
    assert hotspots[0][2] == 2

    tools_all = db.query_tool_distribution()
    assert tools_all["view_file"] == 25
    assert tools_all["run_command"] == 7

    tools_bug = db.query_tool_distribution(task_type="BUG_FIX")
    assert tools_bug["view_file"] == 10
    assert tools_bug["run_command"] == 5


def test_export_markdown_table(tmp_path: Path) -> None:
    """Verifies exporting markdown table directly from SQLite."""
    db = EfficiencyDatabase(db_path=tmp_path / "test.db")
    r = _create_sample_report(task_id="TASK-301")
    db.upsert_task_report(
        report=r,
        commit_hash="deadbeef",
        commit_timestamp="2026-10-10T14:00:00Z",
        task_title="Markdown Export Test",
    )

    out_file = tmp_path / "table.md"
    content = db.export_markdown_table(output_path=out_file)

    assert out_file.exists()
    assert "DOC-TASK-EFFICIENCY-GROWTH-TABLE" in content
    assert "`TASK-301`" in content
    assert "Markdown Export Test" in content


def test_get_dashboard_dataset(tmp_path: Path) -> None:
    """Verifies formatting task dataset for Chart.js dashboard visualization."""
    db = EfficiencyDatabase(db_path=tmp_path / "test.db")
    r = _create_sample_report(task_id="TASK-401")
    db.upsert_task_report(
        report=r,
        commit_hash="feedface",
        commit_timestamp="2026-10-10T14:30:00Z",
        task_title="Dashboard Dataset Test",
        task_type="HARNESS_OPTIMIZATION",
    )

    dataset = db.get_dashboard_dataset()
    assert len(dataset) == 1
    item = dataset[0]
    assert item["task_id"] == "TASK-401"
    assert item["category"] == "harness"
    assert item["total_churn"] == 50
    assert item["label"] == "TASK-401 (2026-10-10)"
    assert "failed_edits" in item
    assert "ast_to_view_ratio" in item
    assert isinstance(item["failed_edits"], int)
    assert isinstance(item["ast_to_view_ratio"], float)


def test_phase2_telemetry_and_footprint_persistence(tmp_path: Path) -> None:
    """Verifies Phase 2 duration, token, and docs/tools LOC fields persist and migrate cleanly."""
    db_file = tmp_path / "phase2.db"
    db = EfficiencyDatabase(db_path=db_file)
    report = _create_sample_report(task_id="TASK-402")
    report.prep_active_duration_s = 120.5
    report.impl_active_duration_s = 340.0
    report.prep_input_tokens = 1000
    report.prep_output_tokens = 250
    report.prep_cache_read_tokens = 4000
    report.impl_input_tokens = 2200
    report.impl_output_tokens = 800
    report.impl_cache_read_tokens = 9000
    report.impl_tokens_per_100_churn = 6000.0
    report.total_tokens_per_100_churn = 8500.0
    report.shared_session_overlap_steps = 12

    cb = dict(report.codebase_size)
    cb["docs_lines"] = 4500
    cb["tools_lines"] = 3200

    db.upsert_task_report(
        report=report,
        codebase_size=cb,
        commit_hash="1234567",
        commit_timestamp="2026-12-06T12:00:00Z",
        task_title="Phase 2 Persistence",
    )

    fetched = db.get_task(task_id="TASK-402")
    assert fetched is not None
    assert fetched["prep_active_duration_s"] == 120.5
    assert fetched["impl_active_duration_s"] == 340.0
    assert fetched["impl_input_tokens"] == 2200
    assert fetched["impl_tokens_per_100_churn"] == 6000.0
    assert fetched["shared_session_overlap_steps"] == 12
    assert fetched["codebase_size"]["docs_lines"] == 4500
    assert fetched["codebase_size"]["tools_lines"] == 3200

    dataset = db.get_dashboard_dataset()
    assert len(dataset) == 1
    assert dataset[0]["docs_lines"] == 4500
    assert dataset[0]["tools_lines"] == 3200
    assert dataset[0]["impl_active_duration_s"] == 340.0
    assert dataset[0]["impl_tokens_per_100_churn"] == 6000.0
