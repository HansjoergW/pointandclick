"""Unit tests for per-task JSON metric snapshots and disposable SQLite hydration."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from tools.task_efficiency.db import EfficiencyDatabase
from tools.task_efficiency.models import FileInspectionStat, TaskEfficiencyReport
from tools.task_efficiency.snapshots import (
    export_all_snapshots,
    export_task_snapshot,
    hydrate_missing_snapshots,
    load_snapshot_file,
    remove_sqlite_files,
)
from tools.task_efficiency.table import TableManager


def _make_report(*, task_id: str) -> TaskEfficiencyReport:
    """Create a populated TaskEfficiencyReport with Phase 2 telemetry for testing."""
    return TaskEfficiencyReport(
        task_id=task_id,
        total_steps=42,
        user_turns=5,
        planner_turns=12,
        total_tool_calls=18,
        tool_frequencies={"read_file": 6, "edit_file": 4, "run_command": 8},
        top_inspected_files=[
            FileInspectionStat(file_path="tools/a.py", inspection_count=2),
            FileInspectionStat(file_path="tools/b.py", inspection_count=5),
        ],
        failed_commands_count=1,
        orientation_tool_calls_before_first_edit=3,
        prep_tool_calls=4,
        impl_tool_calls=14,
        prep_user_turns=2,
        impl_user_turns=3,
        prep_orientation_calls=2,
        impl_orientation_calls=1,
        lines_added=120,
        lines_deleted=30,
        net_lines_changed=90,
        modified_files_count=4,
        inspected_lines_count=240,
        read_to_write_ratio=1.6,
        effort_to_churn_ratio=0.12,
        models_used=["gemini-neon"],
        recommendations=["Keep snapshots small"],
        inspection_loops=[],
        prep_active_duration_s=45.5,
        impl_active_duration_s=310.2,
        prep_input_tokens=1000,
        prep_output_tokens=200,
        prep_cache_read_tokens=500,
        impl_input_tokens=5000,
        impl_output_tokens=1500,
        impl_cache_read_tokens=3000,
        impl_tokens_per_100_churn=4333.3,
        total_tokens_per_100_churn=5133.3,
        shared_session_overlap_steps=2,
    )


def test_export_and_hydrate_roundtrip_preserves_all_tables(*, tmp_path: Path) -> None:
    """Exporting from SQLite and hydrating a fresh DB preserves all 4 relational tables identically."""
    source_db = EfficiencyDatabase(db_path=tmp_path / "source.db")
    snapshots_dir = tmp_path / "snapshots"

    for idx, task_id in enumerate(("TASK-901", "TASK-902"), start=1):
        source_db.upsert_task_report(
            report=_make_report(task_id=task_id),
            codebase_size={
                "src_files": 10 + idx,
                "src_lines": 1000 * idx,
                "src_avg_lines_per_module": 100.0,
                "test_files": 8,
                "test_lines": 800,
                "test_avg_lines_per_module": 100.0,
                "total_code_lines": 1000 * idx + 800,
                "test_to_code_ratio": 0.8,
                "docs_lines": 500,
                "tools_lines": 300,
            },
            commit_hash=f"abc000{idx}",
            commit_timestamp=f"2026-12-2{idx}T10:00:00Z",
            task_title=f"Sample task {idx}",
            task_type="HARNESS_OPTIMIZATION",
        )

    exported = export_all_snapshots(db=source_db, snapshots_dir=snapshots_dir)
    assert exported == 2
    snap_path = snapshots_dir / "TASK-901.json"
    assert snap_path.exists()
    assert b"\r\n" not in snap_path.read_bytes()

    target_db = EfficiencyDatabase(db_path=tmp_path / "target.db")
    hydrated = hydrate_missing_snapshots(db=target_db, snapshots_dir=snapshots_dir)
    assert hydrated == 2

    # Second incremental hydration is a no-op
    assert hydrate_missing_snapshots(db=target_db, snapshots_dir=snapshots_dir) == 0

    for task_id in ("TASK-901", "TASK-902"):
        expected = source_db.get_task(task_id=task_id)
        actual = target_db.get_task(task_id=task_id)
        assert actual == expected


def test_export_task_snapshot_raises_for_unknown_task(*, tmp_path: Path) -> None:
    """Exporting a non-existent task ID raises ValueError."""
    db = EfficiencyDatabase(db_path=tmp_path / "empty.db")
    with pytest.raises(ValueError, match="not found"):
        export_task_snapshot(db=db, task_id="TASK-999", snapshots_dir=tmp_path / "snaps")


def test_load_snapshot_file_rejects_invalid_json_object(*, tmp_path: Path) -> None:
    """Loading a malformed snapshot without task_id raises ValueError."""
    bad = tmp_path / "TASK-001.json"
    bad.write_text(json.dumps({"not_a_task": True}), encoding="utf-8", newline="\n")
    with pytest.raises(ValueError, match="missing 'task_id'"):
        load_snapshot_file(snapshot_path=bad)


def test_table_manager_snapshot_only_and_sync_skips_archive_parsing(*, tmp_path: Path) -> None:
    """record_task_report(render_reports=False) writes snapshot only; sync_all hydrates without parsing zips."""
    (tmp_path / "docs" / "engineering" / "tasks" / "archive").mkdir(parents=True)
    (tmp_path / "docs" / "engineering" / "reports").mkdir(parents=True)
    snapshots_dir = tmp_path / "docs" / "engineering" / "reports" / "task_efficiency"

    mgr = TableManager(repo_root=tmp_path, db_path=tmp_path / "build" / "first.db", snapshots_dir=snapshots_dir)
    mgr.record_task_report(
        report=_make_report(task_id="TASK-950"),
        codebase_override={"src_files": 1, "src_lines": 100, "docs_lines": 10, "tools_lines": 20},
        commit_hash="deadbeef",
        commit_timestamp="2026-12-23T10:00:00Z",
        task_title="Snapshot only task",
        render_reports=False,
    )

    assert (snapshots_dir / "TASK-950.json").exists()
    assert not mgr.table_path.exists()

    # Fresh DB in a simulated fresh worktree with a dummy archive zip present
    dummy_zip = tmp_path / "docs" / "engineering" / "tasks" / "archive" / "TASK-950-logs.zip"
    dummy_zip.write_bytes(b"not-a-zip")

    fresh_mgr = TableManager(repo_root=tmp_path, db_path=tmp_path / "build" / "fresh.db", snapshots_dir=snapshots_dir)
    with patch("tools.task_efficiency.table.TranscriptAnalyzer") as mock_analyzer:
        synced = fresh_mgr.sync_all(force=False, render_reports=False)
        assert synced == 1
        mock_analyzer.assert_not_called()
    assert fresh_mgr.db.get_task(task_id="TASK-950") is not None


def test_remove_sqlite_files_deletes_db_and_sidecars(*, tmp_path: Path) -> None:
    """remove_sqlite_files deletes primary DB and WAL/SHM sidecar files."""
    db_path = tmp_path / "cache.db"
    wal_path = Path(f"{db_path}-wal")
    shm_path = Path(f"{db_path}-shm")
    for p in (db_path, wal_path, shm_path):
        p.write_bytes(b"x")

    remove_sqlite_files(db_path=db_path)

    assert not db_path.exists()
    assert not wal_path.exists()
    assert not shm_path.exists()
