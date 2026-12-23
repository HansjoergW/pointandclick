"""Per-task JSON metric snapshot export and single-transaction SQLite hydration."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from tools.task_efficiency.db import EfficiencyDatabase

DEFAULT_SNAPSHOTS_DIR = Path("docs/engineering/reports/task_efficiency")

_TASK_COLUMNS: tuple[str, ...] = (
    "task_id",
    "task_title",
    "task_type",
    "commit_hash",
    "commit_timestamp",
    "total_steps",
    "user_turns",
    "planner_turns",
    "total_tool_calls",
    "failed_commands_count",
    "failed_edits_count",
    "orientation_tool_calls_before_first_edit",
    "prep_tool_calls",
    "impl_tool_calls",
    "prep_user_turns",
    "impl_user_turns",
    "prep_orientation_calls",
    "impl_orientation_calls",
    "prep_failed_commands_count",
    "impl_failed_commands_count",
    "prep_failed_edits_count",
    "impl_failed_edits_count",
    "has_separate_prep_log",
    "lines_added",
    "lines_deleted",
    "net_lines_changed",
    "modified_files_count",
    "inspected_lines_count",
    "read_to_write_ratio",
    "effort_to_churn_ratio",
    "re_edited_files_count",
    "code_index_inspections",
    "test_index_inspections",
    "module_map_inspections",
    "ast_inspection_count",
    "ast_to_view_ratio",
    "targeted_inspection_ratio",
    "models_used_json",
    "recommendations_json",
    "inspection_loops_json",
    "prep_active_duration_s",
    "impl_active_duration_s",
    "prep_input_tokens",
    "prep_output_tokens",
    "prep_cache_read_tokens",
    "impl_input_tokens",
    "impl_output_tokens",
    "impl_cache_read_tokens",
    "impl_tokens_per_100_churn",
    "total_tokens_per_100_churn",
    "shared_session_overlap_steps",
)

_UPSERT_TASK_SQL = (
    f"INSERT INTO tasks ({', '.join(_TASK_COLUMNS)}) "
    f"VALUES ({', '.join('?' for _ in _TASK_COLUMNS)}) "
    "ON CONFLICT(task_id) DO UPDATE SET "
    + ", ".join(f"{col}=excluded.{col}" for col in _TASK_COLUMNS if col != "task_id")
    + ";"
)

_UPSERT_CODEBASE_SQL = """
INSERT INTO codebase_snapshots (
    task_id, src_files, src_lines, src_avg_lines_per_module,
    test_files, test_lines, test_avg_lines_per_module,
    total_code_lines, test_to_code_ratio, docs_lines, tools_lines
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(task_id) DO UPDATE SET
    src_files=excluded.src_files, src_lines=excluded.src_lines,
    src_avg_lines_per_module=excluded.src_avg_lines_per_module,
    test_files=excluded.test_files, test_lines=excluded.test_lines,
    test_avg_lines_per_module=excluded.test_avg_lines_per_module,
    total_code_lines=excluded.total_code_lines,
    test_to_code_ratio=excluded.test_to_code_ratio,
    docs_lines=excluded.docs_lines, tools_lines=excluded.tools_lines;
"""


def _snapshot_sort_key(*, path: Path) -> tuple[int, str]:
    """Return deterministic numeric sort key for TASK-XXX.json snapshot files."""
    match = re.search(r"TASK-(\d+)", path.stem)
    return (int(match.group(1)) if match else 0, path.name)


def _normalize_snapshot_payload(*, record: dict[str, Any]) -> dict[str, Any]:
    """Normalize nested collections in a task record for deterministic JSON serialization."""
    normalized = dict(record)
    tool_freqs = normalized.get("tool_frequencies")
    if isinstance(tool_freqs, dict):
        normalized["tool_frequencies"] = {k: int(v) for k, v in sorted(tool_freqs.items())}

    top_files = normalized.get("top_inspected_files")
    if isinstance(top_files, list):
        normalized["top_inspected_files"] = sorted(
            [
                {
                    "file_path": str(item["file_path"]),
                    "inspection_count": int(item["inspection_count"]),
                }
                for item in top_files
                if isinstance(item, dict) and "file_path" in item and "inspection_count" in item
            ],
            key=lambda item: (-int(item["inspection_count"]), str(item["file_path"])),
        )
    return normalized


def export_task_snapshot(*, db: EfficiencyDatabase, task_id: str, snapshots_dir: Path) -> Path:
    """Export a single task's full relational metrics from SQLite to TASK-XXX.json.

    Args:
        db: Source EfficiencyDatabase instance.
        task_id: Task identifier (e.g. ``TASK-288``).
        snapshots_dir: Target directory for per-task JSON snapshots.

    Returns:
        Path to the written JSON snapshot file.

    Raises:
        ValueError: If ``task_id`` does not exist in the database.
    """
    record = db.get_task(task_id=task_id)
    if record is None:
        raise ValueError(f"Task '{task_id}' not found in efficiency database.")

    payload = _normalize_snapshot_payload(record=record)
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    snapshot_path = snapshots_dir / f"{task_id}.json"
    serialized = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    snapshot_path.write_text(serialized, encoding="utf-8", newline="\n")
    return snapshot_path


def export_all_snapshots(*, db: EfficiencyDatabase, snapshots_dir: Path) -> int:
    """Export all tasks currently stored in SQLite to per-task JSON snapshots.

    Args:
        db: Source EfficiencyDatabase instance.
        snapshots_dir: Target directory for per-task JSON snapshots.

    Returns:
        Number of snapshot files written.
    """
    task_ids = sorted(
        db.get_task_ids(),
        key=lambda tid: (int(m.group(1)) if (m := re.search(r"TASK-(\d+)", tid)) else 0, tid),
    )
    for task_id in task_ids:
        export_task_snapshot(db=db, task_id=task_id, snapshots_dir=snapshots_dir)
    return len(task_ids)


def load_snapshot_file(*, snapshot_path: Path) -> dict[str, Any]:
    """Load and validate a single per-task JSON snapshot file.

    Args:
        snapshot_path: Path to a ``TASK-XXX.json`` snapshot file.

    Returns:
        Parsed snapshot dictionary.

    Raises:
        ValueError: If the file does not contain a JSON object with a ``task_id``.
    """
    data = json.loads(snapshot_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data.get("task_id"):
        raise ValueError(f"Invalid task efficiency snapshot in '{snapshot_path}': missing 'task_id'.")
    return data


def hydrate_missing_snapshots(*, db: EfficiencyDatabase, snapshots_dir: Path, force: bool = False) -> int:
    """Hydrate missing task records from per-task JSON snapshots in a single SQLite transaction.

    Args:
        db: Target EfficiencyDatabase instance.
        snapshots_dir: Directory containing ``TASK-*.json`` snapshot files.
        force: When True, re-import all snapshots even if already present in SQLite.

    Returns:
        Number of tasks hydrated into SQLite.
    """
    if not snapshots_dir.exists():
        return 0

    existing_ids = set() if force else db.get_task_ids()
    snapshot_files = sorted(snapshots_dir.glob("TASK-*.json"), key=lambda p: _snapshot_sort_key(path=p))

    batch: list[dict[str, Any]] = []
    for snapshot_path in snapshot_files:
        if not force and snapshot_path.stem in existing_ids:
            continue
        batch.append(load_snapshot_file(snapshot_path=snapshot_path))

    if not batch:
        return 0

    with db.open_connection() as conn:
        for snap in batch:
            _upsert_snapshot_in_conn(conn=conn, snap=snap)
    return len(batch)


def _build_task_params(*, snap: dict[str, Any]) -> tuple[Any, ...]:
    """Build ordered SQL parameter tuple for inserting a task snapshot row."""
    return (
        str(snap["task_id"]),
        str(snap.get("task_title", "")),
        str(snap.get("task_type", "GENERAL")),
        str(snap.get("commit_hash", "")),
        str(snap.get("commit_timestamp", "")),
        int(snap.get("total_steps", 0)),
        int(snap.get("user_turns", 0)),
        int(snap.get("planner_turns", 0)),
        int(snap.get("total_tool_calls", 0)),
        int(snap.get("failed_commands_count", 0)),
        int(snap.get("failed_edits_count", 0)),
        int(snap.get("orientation_tool_calls_before_first_edit", 0)),
        int(snap.get("prep_tool_calls", 0)),
        int(snap.get("impl_tool_calls", 0)),
        int(snap.get("prep_user_turns", 0)),
        int(snap.get("impl_user_turns", 0)),
        int(snap.get("prep_orientation_calls", 0)),
        int(snap.get("impl_orientation_calls", 0)),
        int(snap.get("prep_failed_commands_count", 0)),
        int(snap.get("impl_failed_commands_count", 0)),
        int(snap.get("prep_failed_edits_count", 0)),
        int(snap.get("impl_failed_edits_count", 0)),
        1 if snap.get("has_separate_prep_log") else 0,
        int(snap.get("lines_added", 0)),
        int(snap.get("lines_deleted", 0)),
        int(snap.get("net_lines_changed", 0)),
        int(snap.get("modified_files_count", 0)),
        int(snap.get("inspected_lines_count", 0)),
        float(snap.get("read_to_write_ratio", 0.0)),
        float(snap.get("effort_to_churn_ratio", 0.0)),
        int(snap.get("re_edited_files_count", 0)),
        int(snap.get("code_index_inspections", 0)),
        int(snap.get("test_index_inspections", 0)),
        int(snap.get("module_map_inspections", 0)),
        int(snap.get("ast_inspection_count", 0)),
        float(snap.get("ast_to_view_ratio", 0.0)),
        float(snap.get("targeted_inspection_ratio", 0.0)),
        json.dumps(snap.get("models_used", [])),
        json.dumps(snap.get("recommendations", [])),
        json.dumps(snap.get("inspection_loops", [])),
        snap.get("prep_active_duration_s"),
        snap.get("impl_active_duration_s"),
        snap.get("prep_input_tokens"),
        snap.get("prep_output_tokens"),
        snap.get("prep_cache_read_tokens"),
        snap.get("impl_input_tokens"),
        snap.get("impl_output_tokens"),
        snap.get("impl_cache_read_tokens"),
        snap.get("impl_tokens_per_100_churn"),
        snap.get("total_tokens_per_100_churn"),
        int(snap.get("shared_session_overlap_steps", 0)),
    )


def _upsert_snapshot_in_conn(*, conn: sqlite3.Connection, snap: dict[str, Any]) -> None:
    """Upsert a single snapshot dictionary across all 4 tables in an open connection."""
    task_id = str(snap["task_id"])
    conn.execute(_UPSERT_TASK_SQL, _build_task_params(snap=snap))

    conn.execute("DELETE FROM tool_usage WHERE task_id = ?;", (task_id,))
    tool_freqs = snap.get("tool_frequencies") or {}
    if isinstance(tool_freqs, dict) and tool_freqs:
        conn.executemany(
            "INSERT INTO tool_usage (task_id, tool_name, call_count) VALUES (?, ?, ?);",
            [(task_id, str(name), int(cnt)) for name, cnt in tool_freqs.items()],
        )

    conn.execute("DELETE FROM file_inspections WHERE task_id = ?;", (task_id,))
    top_files = snap.get("top_inspected_files") or []
    if isinstance(top_files, list) and top_files:
        conn.executemany(
            "INSERT INTO file_inspections (task_id, file_path, inspection_count) VALUES (?, ?, ?);",
            [(task_id, str(item["file_path"]), int(item["inspection_count"])) for item in top_files],
        )

    cb = snap.get("codebase_size") or {}
    if isinstance(cb, dict):
        conn.execute(
            _UPSERT_CODEBASE_SQL,
            (
                task_id,
                int(cb.get("src_files") or 0),
                int(cb.get("src_lines") or 0),
                float(cb.get("src_avg_lines_per_module") or 0.0),
                int(cb.get("test_files") or 0),
                int(cb.get("test_lines") or 0),
                float(cb.get("test_avg_lines_per_module") or 0.0),
                int(cb.get("total_code_lines") or 0),
                float(cb.get("test_to_code_ratio") or 0.0),
                cb.get("docs_lines"),
                cb.get("tools_lines"),
            ),
        )


def remove_sqlite_files(*, db_path: Path) -> None:
    """Delete a SQLite database file and its WAL/SHM sidecar files if present.

    Args:
        db_path: Path to the primary SQLite database file.
    """
    for candidate in (db_path, Path(f"{db_path}-wal"), Path(f"{db_path}-shm")):
        if candidate.exists():
            candidate.unlink()
