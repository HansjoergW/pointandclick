"""SQLite schema definition and idempotent column migrations for task efficiency DB."""

from __future__ import annotations

import sqlite3

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;
PRAGMA synchronous = NORMAL;

CREATE TABLE IF NOT EXISTS tasks (
    task_id TEXT PRIMARY KEY,
    task_title TEXT NOT NULL,
    task_type TEXT NOT NULL,
    commit_hash TEXT NOT NULL,
    commit_timestamp TEXT NOT NULL,
    total_steps INTEGER NOT NULL,
    user_turns INTEGER NOT NULL,
    planner_turns INTEGER NOT NULL,
    total_tool_calls INTEGER NOT NULL,
    failed_commands_count INTEGER NOT NULL,
    failed_edits_count INTEGER NOT NULL,
    orientation_tool_calls_before_first_edit INTEGER NOT NULL,
    prep_tool_calls INTEGER NOT NULL DEFAULT 0,
    impl_tool_calls INTEGER NOT NULL DEFAULT 0,
    prep_user_turns INTEGER NOT NULL DEFAULT 0,
    impl_user_turns INTEGER NOT NULL DEFAULT 0,
    prep_orientation_calls INTEGER NOT NULL DEFAULT 0,
    impl_orientation_calls INTEGER NOT NULL DEFAULT 0,
    prep_failed_commands_count INTEGER NOT NULL DEFAULT 0,
    impl_failed_commands_count INTEGER NOT NULL DEFAULT 0,
    prep_failed_edits_count INTEGER NOT NULL DEFAULT 0,
    impl_failed_edits_count INTEGER NOT NULL DEFAULT 0,
    has_separate_prep_log INTEGER NOT NULL DEFAULT 0,
    lines_added INTEGER NOT NULL DEFAULT 0,
    lines_deleted INTEGER NOT NULL DEFAULT 0,
    net_lines_changed INTEGER NOT NULL DEFAULT 0,
    modified_files_count INTEGER NOT NULL DEFAULT 0,
    inspected_lines_count INTEGER NOT NULL DEFAULT 0,
    read_to_write_ratio REAL NOT NULL DEFAULT 0.0,
    effort_to_churn_ratio REAL NOT NULL DEFAULT 0.0,
    re_edited_files_count INTEGER NOT NULL DEFAULT 0,
    code_index_inspections INTEGER NOT NULL DEFAULT 0,
    test_index_inspections INTEGER NOT NULL DEFAULT 0,
    module_map_inspections INTEGER NOT NULL DEFAULT 0,
    ast_inspection_count INTEGER NOT NULL DEFAULT 0,
    ast_to_view_ratio REAL NOT NULL DEFAULT 0.0,
    targeted_inspection_ratio REAL NOT NULL DEFAULT 0.0,
    models_used_json TEXT NOT NULL DEFAULT '[]',
    recommendations_json TEXT NOT NULL DEFAULT '[]',
    inspection_loops_json TEXT NOT NULL DEFAULT '[]',
    prep_active_duration_s REAL,
    impl_active_duration_s REAL,
    prep_input_tokens INTEGER,
    prep_output_tokens INTEGER,
    prep_cache_read_tokens INTEGER,
    impl_input_tokens INTEGER,
    impl_output_tokens INTEGER,
    impl_cache_read_tokens INTEGER,
    impl_tokens_per_100_churn REAL,
    total_tokens_per_100_churn REAL,
    shared_session_overlap_steps INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tool_usage (
    task_id TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    call_count INTEGER NOT NULL,
    PRIMARY KEY (task_id, tool_name),
    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS file_inspections (
    task_id TEXT NOT NULL,
    file_path TEXT NOT NULL,
    inspection_count INTEGER NOT NULL,
    PRIMARY KEY (task_id, file_path),
    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS codebase_snapshots (
    task_id TEXT PRIMARY KEY,
    src_files INTEGER NOT NULL DEFAULT 0,
    src_lines INTEGER NOT NULL DEFAULT 0,
    src_avg_lines_per_module REAL NOT NULL DEFAULT 0.0,
    test_files INTEGER NOT NULL DEFAULT 0,
    test_lines INTEGER NOT NULL DEFAULT 0,
    test_avg_lines_per_module REAL NOT NULL DEFAULT 0.0,
    total_code_lines INTEGER NOT NULL DEFAULT 0,
    test_to_code_ratio REAL NOT NULL DEFAULT 0.0,
    docs_lines INTEGER,
    tools_lines INTEGER,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_tasks_type ON tasks(task_type);
CREATE INDEX IF NOT EXISTS idx_file_inspections_path ON file_inspections(file_path);
CREATE INDEX IF NOT EXISTS idx_tool_usage_tool ON tool_usage(tool_name);
"""

PHASE2_TASK_MIGRATIONS: tuple[tuple[str, str], ...] = (
    ("prep_active_duration_s", "REAL"),
    ("impl_active_duration_s", "REAL"),
    ("prep_input_tokens", "INTEGER"),
    ("prep_output_tokens", "INTEGER"),
    ("prep_cache_read_tokens", "INTEGER"),
    ("impl_input_tokens", "INTEGER"),
    ("impl_output_tokens", "INTEGER"),
    ("impl_cache_read_tokens", "INTEGER"),
    ("impl_tokens_per_100_churn", "REAL"),
    ("total_tokens_per_100_churn", "REAL"),
    ("shared_session_overlap_steps", "INTEGER NOT NULL DEFAULT 0"),
)

PHASE2_SNAPSHOT_MIGRATIONS: tuple[tuple[str, str], ...] = (
    ("docs_lines", "INTEGER"),
    ("tools_lines", "INTEGER"),
)


def _ensure_columns(
    *,
    conn: sqlite3.Connection,
    table_name: str,
    columns: tuple[tuple[str, str], ...],
) -> None:
    """Add any missing columns to a SQLite table idempotently."""
    existing = {row[1] for row in conn.execute(f"PRAGMA table_info({table_name});").fetchall()}
    for col_name, col_type in columns:
        if col_name not in existing:
            conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type};")


def apply_schema_migrations(*, conn: sqlite3.Connection) -> None:
    """Apply idempotent schema migrations for Phase 2 telemetry columns.

    Args:
        conn: Open SQLite connection.
    """
    _ensure_columns(conn=conn, table_name="tasks", columns=PHASE2_TASK_MIGRATIONS)
    _ensure_columns(conn=conn, table_name="codebase_snapshots", columns=PHASE2_SNAPSHOT_MIGRATIONS)
