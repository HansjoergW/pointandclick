"""SQLite storage backend and analytical query engine for task efficiency metrics."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from tools.task_efficiency.db_schema import SCHEMA_SQL, apply_schema_migrations
from tools.task_efficiency.models import FileInspectionStat, TaskEfficiencyReport

DEFAULT_DB_PATH = Path("build/task_efficiency.db")


class EfficiencyDatabase:
    """Relational SQLite storage backend and query interface for task efficiency metrics."""

    def __init__(self, *, db_path: Path | None = None) -> None:
        """Initialize database connection to db_path.

        Args:
            db_path: Path to SQLite database file. Defaults to DEFAULT_DB_PATH.
        """
        self.db_path = db_path if db_path is not None else DEFAULT_DB_PATH
        self.init_schema()

    def _get_connection(self) -> sqlite3.Connection:
        """Create and configure a SQLite connection with WAL and foreign keys enabled."""
        if not self.db_path.parent.exists():
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        return conn

    def init_schema(self) -> None:
        """Execute DDL statements and idempotent migrations to ensure all tables and columns exist."""
        with self._get_connection() as conn:
            conn.executescript(SCHEMA_SQL)
            apply_schema_migrations(conn=conn)

    def upsert_task_report(
        self,
        *,
        report: TaskEfficiencyReport,
        codebase_size: dict[str, Any] | None = None,
        commit_hash: str | None = None,
        commit_timestamp: str | None = None,
        task_title: str | None = None,
        task_type: str | None = None,
    ) -> None:
        """Idempotently insert or update a TaskEfficiencyReport in the SQLite database.

        Args:
            report: Populated TaskEfficiencyReport instance.
            codebase_size: Optional dictionary of codebase size metrics.
            commit_hash: Optional git commit hash.
            commit_timestamp: Optional ISO-8601 commit timestamp.
            task_title: Optional human-readable title.
            task_type: Optional task type.
        """
        title = task_title if task_title else report.task_id
        t_type = task_type if task_type else "REFACTORING"
        c_hash = commit_hash if commit_hash else ""
        c_time = commit_timestamp if commit_timestamp else ""

        with self._get_connection() as conn:
            # 1. Upsert tasks row
            conn.execute(
                """
                INSERT INTO tasks (
                    task_id, task_title, task_type, commit_hash, commit_timestamp,
                    total_steps, user_turns, planner_turns, total_tool_calls,
                    failed_commands_count, failed_edits_count,
                    orientation_tool_calls_before_first_edit,
                    prep_tool_calls, impl_tool_calls, prep_user_turns, impl_user_turns,
                    prep_orientation_calls, impl_orientation_calls,
                    prep_failed_commands_count, impl_failed_commands_count,
                    prep_failed_edits_count, impl_failed_edits_count,
                    has_separate_prep_log, lines_added, lines_deleted, net_lines_changed,
                    modified_files_count, inspected_lines_count, read_to_write_ratio,
                    effort_to_churn_ratio, re_edited_files_count, code_index_inspections,
                    test_index_inspections, module_map_inspections, ast_inspection_count,
                    ast_to_view_ratio, targeted_inspection_ratio,
                    models_used_json, recommendations_json, inspection_loops_json,
                    prep_active_duration_s, impl_active_duration_s,
                    prep_input_tokens, prep_output_tokens, prep_cache_read_tokens,
                    impl_input_tokens, impl_output_tokens, impl_cache_read_tokens,
                    impl_tokens_per_100_churn, total_tokens_per_100_churn,
                    shared_session_overlap_steps
                ) VALUES (
                    :task_id, :task_title, :task_type, :commit_hash, :commit_timestamp,
                    :total_steps, :user_turns, :planner_turns, :total_tool_calls,
                    :failed_commands_count, :failed_edits_count,
                    :orientation_tool_calls_before_first_edit,
                    :prep_tool_calls, :impl_tool_calls, :prep_user_turns, :impl_user_turns,
                    :prep_orientation_calls, :impl_orientation_calls,
                    :prep_failed_commands_count, :impl_failed_commands_count,
                    :prep_failed_edits_count, :impl_failed_edits_count,
                    :has_separate_prep_log, :lines_added, :lines_deleted, :net_lines_changed,
                    :modified_files_count, :inspected_lines_count, :read_to_write_ratio,
                    :effort_to_churn_ratio, :re_edited_files_count, :code_index_inspections,
                    :test_index_inspections, :module_map_inspections, :ast_inspection_count,
                    :ast_to_view_ratio, :targeted_inspection_ratio,
                    :models_used_json, :recommendations_json, :inspection_loops_json,
                    :prep_active_duration_s, :impl_active_duration_s,
                    :prep_input_tokens, :prep_output_tokens, :prep_cache_read_tokens,
                    :impl_input_tokens, :impl_output_tokens, :impl_cache_read_tokens,
                    :impl_tokens_per_100_churn, :total_tokens_per_100_churn,
                    :shared_session_overlap_steps
                ) ON CONFLICT(task_id) DO UPDATE SET
                    task_title = excluded.task_title,
                    task_type = excluded.task_type,
                    commit_hash = CASE
                        WHEN excluded.commit_hash != '' THEN excluded.commit_hash
                        ELSE tasks.commit_hash
                    END,
                    commit_timestamp = CASE
                        WHEN excluded.commit_timestamp != '' THEN excluded.commit_timestamp
                        ELSE tasks.commit_timestamp
                    END,
                    total_steps = excluded.total_steps,
                    user_turns = excluded.user_turns,
                    planner_turns = excluded.planner_turns,
                    total_tool_calls = excluded.total_tool_calls,
                    failed_commands_count = excluded.failed_commands_count,
                    failed_edits_count = excluded.failed_edits_count,
                    orientation_tool_calls_before_first_edit = excluded.orientation_tool_calls_before_first_edit,
                    prep_tool_calls = excluded.prep_tool_calls,
                    impl_tool_calls = excluded.impl_tool_calls,
                    prep_user_turns = excluded.prep_user_turns,
                    impl_user_turns = excluded.impl_user_turns,
                    prep_orientation_calls = excluded.prep_orientation_calls,
                    impl_orientation_calls = excluded.impl_orientation_calls,
                    prep_failed_commands_count = excluded.prep_failed_commands_count,
                    impl_failed_commands_count = excluded.impl_failed_commands_count,
                    prep_failed_edits_count = excluded.prep_failed_edits_count,
                    impl_failed_edits_count = excluded.impl_failed_edits_count,
                    has_separate_prep_log = excluded.has_separate_prep_log,
                    lines_added = excluded.lines_added,
                    lines_deleted = excluded.lines_deleted,
                    net_lines_changed = excluded.net_lines_changed,
                    modified_files_count = excluded.modified_files_count,
                    inspected_lines_count = excluded.inspected_lines_count,
                    read_to_write_ratio = excluded.read_to_write_ratio,
                    effort_to_churn_ratio = excluded.effort_to_churn_ratio,
                    re_edited_files_count = excluded.re_edited_files_count,
                    code_index_inspections = excluded.code_index_inspections,
                    test_index_inspections = excluded.test_index_inspections,
                    module_map_inspections = excluded.module_map_inspections,
                    ast_inspection_count = excluded.ast_inspection_count,
                    ast_to_view_ratio = excluded.ast_to_view_ratio,
                    targeted_inspection_ratio = excluded.targeted_inspection_ratio,
                    models_used_json = excluded.models_used_json,
                    recommendations_json = excluded.recommendations_json,
                    inspection_loops_json = excluded.inspection_loops_json,
                    prep_active_duration_s = excluded.prep_active_duration_s,
                    impl_active_duration_s = excluded.impl_active_duration_s,
                    prep_input_tokens = excluded.prep_input_tokens,
                    prep_output_tokens = excluded.prep_output_tokens,
                    prep_cache_read_tokens = excluded.prep_cache_read_tokens,
                    impl_input_tokens = excluded.impl_input_tokens,
                    impl_output_tokens = excluded.impl_output_tokens,
                    impl_cache_read_tokens = excluded.impl_cache_read_tokens,
                    impl_tokens_per_100_churn = excluded.impl_tokens_per_100_churn,
                    total_tokens_per_100_churn = excluded.total_tokens_per_100_churn,
                    shared_session_overlap_steps = excluded.shared_session_overlap_steps;
                """,
                {
                    "task_id": report.task_id,
                    "task_title": title,
                    "task_type": t_type,
                    "commit_hash": c_hash,
                    "commit_timestamp": c_time,
                    "total_steps": report.total_steps,
                    "user_turns": report.user_turns,
                    "planner_turns": report.planner_turns,
                    "total_tool_calls": report.total_tool_calls,
                    "failed_commands_count": report.failed_commands_count,
                    "failed_edits_count": report.failed_edits_count,
                    "orientation_tool_calls_before_first_edit": report.orientation_tool_calls_before_first_edit,
                    "prep_tool_calls": report.prep_tool_calls,
                    "impl_tool_calls": report.impl_tool_calls
                    if (report.impl_tool_calls > 0 or report.has_separate_prep_log)
                    else report.total_tool_calls,
                    "prep_user_turns": report.prep_user_turns,
                    "impl_user_turns": report.impl_user_turns
                    if (report.impl_user_turns > 0 or report.has_separate_prep_log)
                    else report.user_turns,
                    "prep_orientation_calls": report.prep_orientation_calls,
                    "impl_orientation_calls": report.impl_orientation_calls
                    if (report.impl_orientation_calls > 0 or report.has_separate_prep_log)
                    else report.orientation_tool_calls_before_first_edit,
                    "prep_failed_commands_count": report.prep_failed_commands_count,
                    "impl_failed_commands_count": report.impl_failed_commands_count,
                    "prep_failed_edits_count": report.prep_failed_edits_count,
                    "impl_failed_edits_count": report.impl_failed_edits_count,
                    "has_separate_prep_log": 1 if report.has_separate_prep_log else 0,
                    "lines_added": report.lines_added,
                    "lines_deleted": report.lines_deleted,
                    "net_lines_changed": report.net_lines_changed,
                    "modified_files_count": report.modified_files_count,
                    "inspected_lines_count": report.inspected_lines_count,
                    "read_to_write_ratio": report.read_to_write_ratio,
                    "effort_to_churn_ratio": report.effort_to_churn_ratio,
                    "re_edited_files_count": report.re_edited_files_count,
                    "code_index_inspections": report.code_index_inspections,
                    "test_index_inspections": report.test_index_inspections,
                    "module_map_inspections": report.module_map_inspections,
                    "ast_inspection_count": report.ast_inspection_count,
                    "ast_to_view_ratio": report.ast_to_view_ratio,
                    "targeted_inspection_ratio": report.targeted_inspection_ratio,
                    "models_used_json": json.dumps(report.models_used),
                    "recommendations_json": json.dumps(report.recommendations),
                    "inspection_loops_json": json.dumps(report.inspection_loops),
                    "prep_active_duration_s": report.prep_active_duration_s,
                    "impl_active_duration_s": report.impl_active_duration_s,
                    "prep_input_tokens": report.prep_input_tokens,
                    "prep_output_tokens": report.prep_output_tokens,
                    "prep_cache_read_tokens": report.prep_cache_read_tokens,
                    "impl_input_tokens": report.impl_input_tokens,
                    "impl_output_tokens": report.impl_output_tokens,
                    "impl_cache_read_tokens": report.impl_cache_read_tokens,
                    "impl_tokens_per_100_churn": report.impl_tokens_per_100_churn,
                    "total_tokens_per_100_churn": report.total_tokens_per_100_churn,
                    "shared_session_overlap_steps": report.shared_session_overlap_steps,
                },
            )

            # 2. Refresh tool usage
            conn.execute("DELETE FROM tool_usage WHERE task_id = ?;", (report.task_id,))
            for tool_name, count in report.tool_frequencies.items():
                conn.execute(
                    "INSERT INTO tool_usage (task_id, tool_name, call_count) VALUES (?, ?, ?);",
                    (report.task_id, tool_name, count),
                )

            # 3. Refresh file inspections
            conn.execute("DELETE FROM file_inspections WHERE task_id = ?;", (report.task_id,))
            for stat in report.top_inspected_files:
                conn.execute(
                    "INSERT INTO file_inspections (task_id, file_path, inspection_count) VALUES (?, ?, ?);",
                    (report.task_id, stat.file_path, stat.inspection_count),
                )

            # 4. Upsert codebase snapshot
            cb = codebase_size if codebase_size is not None else report.codebase_size
            if cb:
                conn.execute(
                    """
                    INSERT INTO codebase_snapshots (
                        task_id, src_files, src_lines, src_avg_lines_per_module,
                        test_files, test_lines, test_avg_lines_per_module,
                        total_code_lines, test_to_code_ratio, docs_lines, tools_lines
                    ) VALUES (
                        :task_id, :src_files, :src_lines, :src_avg_lines_per_module,
                        :test_files, :test_lines, :test_avg_lines_per_module,
                        :total_code_lines, :test_to_code_ratio, :docs_lines, :tools_lines
                    ) ON CONFLICT(task_id) DO UPDATE SET
                        src_files = excluded.src_files,
                        src_lines = excluded.src_lines,
                        src_avg_lines_per_module = excluded.src_avg_lines_per_module,
                        test_files = excluded.test_files,
                        test_lines = excluded.test_lines,
                        test_avg_lines_per_module = excluded.test_avg_lines_per_module,
                        total_code_lines = excluded.total_code_lines,
                        test_to_code_ratio = excluded.test_to_code_ratio,
                        docs_lines = excluded.docs_lines,
                        tools_lines = excluded.tools_lines;
                    """,
                    {
                        "task_id": report.task_id,
                        "src_files": cb.get("src_files", 0),
                        "src_lines": cb.get("src_lines", 0),
                        "src_avg_lines_per_module": cb.get("src_avg_lines_per_module", 0.0),
                        "test_files": cb.get("test_files", 0),
                        "test_lines": cb.get("test_lines", 0),
                        "test_avg_lines_per_module": cb.get("test_avg_lines_per_module", 0.0),
                        "total_code_lines": cb.get("total_code_lines", 0),
                        "test_to_code_ratio": cb.get("test_to_code_ratio", 0.0),
                        "docs_lines": cb.get("docs_lines"),
                        "tools_lines": cb.get("tools_lines"),
                    },
                )

    def get_task(self, *, task_id: str) -> dict[str, Any] | None:
        """Fetch a single task record including child relations.

        Args:
            task_id: Task identifier.

        Returns:
            Dictionary representation of task or None if not found.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT t.*,
                       cs.src_files, cs.src_lines, cs.src_avg_lines_per_module,
                       cs.test_files, cs.test_lines, cs.test_avg_lines_per_module,
                       cs.total_code_lines, cs.test_to_code_ratio,
                       cs.docs_lines, cs.tools_lines
                FROM tasks t
                LEFT JOIN codebase_snapshots cs ON t.task_id = cs.task_id
                WHERE t.task_id = ?;
                """,
                (task_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None

            result = dict(row)
            result["models_used"] = json.loads(result.pop("models_used_json", "[]"))
            result["recommendations"] = json.loads(result.pop("recommendations_json", "[]"))
            result["inspection_loops"] = json.loads(result.pop("inspection_loops_json", "[]"))

            # Attach tool frequencies
            tools_cur = conn.execute(
                "SELECT tool_name, call_count FROM tool_usage WHERE task_id = ?;",
                (task_id,),
            )
            result["tool_frequencies"] = {r["tool_name"]: r["call_count"] for r in tools_cur}

            # Attach file inspections
            files_cur = conn.execute(
                """
                SELECT file_path, inspection_count
                FROM file_inspections
                WHERE task_id = ?
                ORDER BY inspection_count DESC;
                """,
                (task_id,),
            )
            result["top_inspected_files"] = [
                {"file_path": r["file_path"], "inspection_count": r["inspection_count"]} for r in files_cur
            ]

            # Reconstruct codebase_size dict
            result["codebase_size"] = {
                "src_files": result.pop("src_files", 0),
                "src_lines": result.pop("src_lines", 0),
                "src_avg_lines_per_module": result.pop("src_avg_lines_per_module", 0.0),
                "test_files": result.pop("test_files", 0),
                "test_lines": result.pop("test_lines", 0),
                "test_avg_lines_per_module": result.pop("test_avg_lines_per_module", 0.0),
                "total_code_lines": result.pop("total_code_lines", 0),
                "test_to_code_ratio": result.pop("test_to_code_ratio", 0.0),
                "docs_lines": result.pop("docs_lines", None),
                "tools_lines": result.pop("tools_lines", None),
            }
            return result

    def get_all_tasks(self) -> list[dict[str, Any]]:
        """Fetch all task records sorted by completion timestamp descending.

        Returns:
            List of task dictionaries.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT t.*,
                       cs.src_files, cs.src_lines, cs.src_avg_lines_per_module,
                       cs.test_files, cs.test_lines, cs.test_avg_lines_per_module,
                       cs.total_code_lines, cs.test_to_code_ratio,
                       cs.docs_lines, cs.tools_lines
                FROM tasks t
                LEFT JOIN codebase_snapshots cs ON t.task_id = cs.task_id
                ORDER BY t.commit_timestamp DESC, t.task_id DESC;
                """
            )
            records: list[dict[str, Any]] = []
            for row in cursor:
                d = dict(row)
                d["models_used"] = json.loads(d.pop("models_used_json", "[]"))
                d["recommendations"] = json.loads(d.pop("recommendations_json", "[]"))
                d["inspection_loops"] = json.loads(d.pop("inspection_loops_json", "[]"))
                d["codebase_size"] = {
                    "src_files": d.pop("src_files", 0),
                    "src_lines": d.pop("src_lines", 0),
                    "src_avg_lines_per_module": d.pop("src_avg_lines_per_module", 0.0),
                    "test_files": d.pop("test_files", 0),
                    "test_lines": d.pop("test_lines", 0),
                    "test_avg_lines_per_module": d.pop("test_avg_lines_per_module", 0.0),
                    "total_code_lines": d.pop("total_code_lines", 0),
                    "test_to_code_ratio": d.pop("test_to_code_ratio", 0.0),
                    "docs_lines": d.pop("docs_lines", None),
                    "tools_lines": d.pop("tools_lines", None),
                }
                records.append(d)
            return records

    def get_dashboard_dataset(self) -> list[dict[str, Any]]:
        """Extract and format task records for the interactive Chart.js dashboard.

        Returns:
            List of formatted records sorted chronologically ascending.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT t.*,
                       cs.src_lines, cs.test_lines, cs.src_avg_lines_per_module, cs.test_avg_lines_per_module,
                       cs.docs_lines, cs.tools_lines
                FROM tasks t
                LEFT JOIN codebase_snapshots cs ON t.task_id = cs.task_id
                ORDER BY CASE WHEN t.commit_timestamp != '' THEN t.commit_timestamp ELSE '9999-' || t.task_id END ASC;
                """
            )
            dataset: list[dict[str, Any]] = []
            for row in cursor:
                raw_ts = str(row["commit_timestamp"] or "")
                date_str = raw_ts[:10] if len(raw_ts) >= 10 else "-"
                tid = str(row["task_id"])
                task_type = str(row["task_type"] or "REFACTORING")
                category = "harness" if task_type == "HARNESS_OPTIMIZATION" else "framework"
                lines_add = int(row["lines_added"])
                lines_del = int(row["lines_deleted"])

                dataset.append(
                    {
                        "task_id": tid,
                        "label": f"{tid} ({date_str})",
                        "title": str(row["task_title"] or tid),
                        "date": date_str,
                        "task_type": task_type,
                        "category": category,
                        "total_churn": lines_add + lines_del,
                        "src_lines": row["src_lines"] or 0,
                        "test_lines": row["test_lines"] or 0,
                        "src_avg_loc": round(row["src_avg_lines_per_module"] or 0.0, 1),
                        "test_avg_loc": round(row["test_avg_lines_per_module"] or 0.0, 1),
                        "total_tools": int(row["total_tool_calls"]),
                        "prep_tools": int(row["prep_tool_calls"]),
                        "impl_tools": int(row["impl_tool_calls"]),
                        "total_steps": int(row["total_steps"]),
                        "lines_added": lines_add,
                        "lines_deleted": lines_del,
                        "net_lines": int(row["net_lines_changed"]),
                        "read_write_ratio": round(float(row["read_to_write_ratio"]), 1),
                        "re_edits": int(row["re_edited_files_count"]),
                        "failed_cmds": int(row["failed_commands_count"]),
                        "failed_edits": int(row["failed_edits_count"]),
                        "ast_to_view_ratio": round(float(row["ast_to_view_ratio"]), 2),
                        "orientation_calls": int(row["orientation_tool_calls_before_first_edit"]),
                        "prep_orient": int(row["prep_orientation_calls"]),
                        "impl_orient": int(row["impl_orientation_calls"]),
                        "has_separate_prep_log": bool(row["has_separate_prep_log"]),
                        "commit_hash": str(row["commit_hash"] or "-")[:7],
                        "docs_lines": row["docs_lines"],
                        "tools_lines": row["tools_lines"],
                        "prep_active_duration_s": row["prep_active_duration_s"],
                        "impl_active_duration_s": row["impl_active_duration_s"],
                        "prep_input_tokens": row["prep_input_tokens"],
                        "prep_output_tokens": row["prep_output_tokens"],
                        "prep_cache_read_tokens": row["prep_cache_read_tokens"],
                        "impl_input_tokens": row["impl_input_tokens"],
                        "impl_output_tokens": row["impl_output_tokens"],
                        "impl_cache_read_tokens": row["impl_cache_read_tokens"],
                        "impl_tokens_per_100_churn": row["impl_tokens_per_100_churn"],
                        "total_tokens_per_100_churn": row["total_tokens_per_100_churn"],
                        "shared_session_overlap_steps": int(row["shared_session_overlap_steps"] or 0),
                    }
                )
            return dataset

    def query_top_inspected_files(self, *, limit: int = 20) -> list[tuple[str, int, int]]:
        """Query top inspected hotspot files across all tasks.

        Args:
            limit: Maximum number of files to return.

        Returns:
            List of (file_path, total_inspections, distinct_tasks_count).
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT file_path, SUM(inspection_count) AS total_inspections, COUNT(DISTINCT task_id) AS task_count
                FROM file_inspections
                GROUP BY file_path
                ORDER BY total_inspections DESC
                LIMIT ?;
                """,
                (limit,),
            )
            return [(r["file_path"], r["total_inspections"], r["task_count"]) for r in cursor]

    def query_tool_distribution(self, *, task_type: str | None = None) -> dict[str, int]:
        """Query aggregate tool usage counts, optionally filtered by task type.

        Args:
            task_type: Optional task type filter (e.g. HARNESS_OPTIMIZATION).

        Returns:
            Dictionary mapping tool_name to total invocation count.
        """
        with self._get_connection() as conn:
            if task_type:
                cursor = conn.execute(
                    """
                    SELECT u.tool_name, SUM(u.call_count) AS total_calls
                    FROM tool_usage u
                    JOIN tasks t ON u.task_id = t.task_id
                    WHERE t.task_type = ?
                    GROUP BY u.tool_name
                    ORDER BY total_calls DESC;
                    """,
                    (task_type,),
                )
            else:
                cursor = conn.execute(
                    """
                    SELECT tool_name, SUM(call_count) AS total_calls
                    FROM tool_usage
                    GROUP BY tool_name
                    ORDER BY total_calls DESC;
                    """
                )
            return {r["tool_name"]: r["total_calls"] for r in cursor}

    def export_markdown_table(self, *, output_path: Path) -> str:
        """Render and write the chronological markdown summary table directly from SQLite.

        Args:
            output_path: File path to save the generated markdown table.

        Returns:
            Rendered markdown table content.
        """
        tasks = self.get_all_tasks()

        lines: list[str] = [
            "---",
            "id: DOC-TASK-EFFICIENCY-GROWTH-TABLE",
            "title: Task Execution Efficiency and Codebase Growth Table",
            "type: general",
            "status: approved",
            (
                "description: Chronological and cumulative metrics index tracking "
                "task execution efficiency, code churn, and codebase growth."
            ),
            "tags: [report, metrics, efficiency, token-optimization, codebase-growth, task-audit]",
            "---",
            "",
            "# Task Efficiency & Codebase Growth Table",
            "",
            f"Total Tasks Tracked: **{len(tasks)}** (Chronologically sorted by completion date)",
            "",
            (
                "| Date | Task | Title | Steps | Tools (Prep/Impl) | Impl Orient | Added | Deleted | Net | "
                "Read/Write | Re-Edits | src Modules (LOC) | tests/func (LOC) | Commit |"
            ),
            (
                "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | "
                ":---: | :---: | :---: | :--- |"
            ),
        ]

        for row in tasks:
            raw_date = str(row.get("commit_timestamp") or "")
            date_str = raw_date[:10] if len(raw_date) >= 10 else "-"
            tid = str(row.get("task_id") or "")
            title = str(row.get("task_title") or tid)
            if len(title) > 40:
                title = f"{title[:37]}..."

            steps = f"{row.get('total_steps', 0)} ({row.get('user_turns', 0)}/{row.get('planner_turns', 0)})"
            tools = row.get("total_tool_calls", 0)
            prep_tools = row.get("prep_tool_calls", 0)
            impl_tools = row.get("impl_tool_calls", tools)
            tools_str = f"{tools} ({prep_tools}/{impl_tools})"
            impl_orient = row.get("impl_orientation_calls", row.get("orientation_tool_calls_before_first_edit", 0))

            added = f"+{row.get('lines_added', 0)}"
            deleted = f"-{row.get('lines_deleted', 0)}"
            net = row.get("net_lines_changed", 0)
            net_str = f"+{net}" if net >= 0 else str(net)
            rw = f"{float(row.get('read_to_write_ratio', 0.0)):.1f}:1"
            re_edits = row.get("re_edited_files_count", 0)

            cs = row.get("codebase_size", {})
            src_str = f"{cs.get('src_files', 0)} ({cs.get('src_lines', 0)})"
            test_str = f"{cs.get('test_files', 0)} ({cs.get('test_lines', 0)})"

            chash = str(row.get("commit_hash") or "")
            chash_short = f"`{chash[:7]}`" if chash else "-"

            part1 = f"| {date_str} | `{tid}` | {title} | {steps} | {tools_str} | {impl_orient} |"
            part2 = f" {added} | {deleted} | {net_str} | {rw} | {re_edits} | {src_str} | {test_str} | {chash_short} |"
            lines.append(part1 + part2)

        content = "\n".join(lines) + "\n"
        if not output_path.parent.exists():
            output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8", newline="\n")
        return content

    def bootstrap_from_json(self, *, json_path: Path) -> int:
        """Seed SQLite database directly from an existing task_efficiency_index.json file.

        Args:
            json_path: Path to existing JSON index file.

        Returns:
            Number of task records ingested into SQLite.
        """
        if not json_path.exists():
            return 0

        data: dict[str, dict[str, Any]] = json.loads(json_path.read_text(encoding="utf-8"))
        count = 0
        for tid, row in data.items():
            top_files = [
                FileInspectionStat(
                    file_path=item.get("file_path", ""),
                    inspection_count=item.get("inspection_count", 0),
                )
                for item in row.get("top_inspected_files", [])
            ]
            rep = TaskEfficiencyReport(
                task_id=tid,
                total_steps=row.get("total_steps", 0),
                user_turns=row.get("user_turns", 0),
                planner_turns=row.get("planner_turns", 0),
                total_tool_calls=row.get("total_tool_calls", 0),
                tool_frequencies=row.get("tool_frequencies", {}),
                top_inspected_files=top_files,
                failed_commands_count=row.get("failed_commands_count", 0),
                orientation_tool_calls_before_first_edit=row.get("orientation_tool_calls_before_first_edit", 0),
                prep_tool_calls=row.get("prep_tool_calls", 0),
                impl_tool_calls=row.get("impl_tool_calls", row.get("total_tool_calls", 0)),
                prep_user_turns=row.get("prep_user_turns", 0),
                impl_user_turns=row.get("impl_user_turns", 0),
                prep_orientation_calls=row.get("prep_orientation_calls", 0),
                impl_orientation_calls=row.get(
                    "impl_orientation_calls", row.get("orientation_tool_calls_before_first_edit", 0)
                ),
                prep_failed_commands_count=row.get("prep_failed_commands_count", 0),
                impl_failed_commands_count=row.get("impl_failed_commands_count", 0),
                prep_failed_edits_count=row.get("prep_failed_edits_count", 0),
                impl_failed_edits_count=row.get("impl_failed_edits_count", 0),
                has_separate_prep_log=bool(row.get("has_separate_prep_log", False)),
                code_index_inspections=row.get("code_index_inspections", 0),
                test_index_inspections=row.get("test_index_inspections", 0),
                module_map_inspections=row.get("module_map_inspections", 0),
                skill_consultations=row.get("skill_consultations", {}),
                efficiency_script_invocations=row.get("efficiency_script_invocations", {}),
                ast_inspection_count=row.get("ast_inspection_count", 0),
                ast_to_view_ratio=float(row.get("ast_to_view_ratio", 0.0)),
                targeted_inspection_ratio=float(row.get("targeted_inspection_ratio", 0.0)),
                models_used=row.get("models_used", []),
                recommendations=row.get("recommendations", []),
                inspection_loops=row.get("inspection_loops", []),
                lines_added=row.get("lines_added", 0),
                lines_deleted=row.get("lines_deleted", 0),
                net_lines_changed=row.get("net_lines_changed", 0),
                modified_files_count=row.get("modified_files_count", 0),
                inspected_lines_count=row.get("inspected_lines_count", 0),
                read_to_write_ratio=float(row.get("read_to_write_ratio", 0.0)),
                effort_to_churn_ratio=float(row.get("effort_to_churn_ratio", 0.0)),
                re_edited_files_count=row.get("re_edited_files_count", 0),
                failed_edits_count=row.get("failed_edits_count", 0),
                codebase_size=row.get("codebase_size", {}),
            )
            self.upsert_task_report(
                report=rep,
                codebase_size=row.get("codebase_size"),
                commit_hash=row.get("commit_hash"),
                commit_timestamp=row.get("commit_timestamp"),
                task_title=row.get("task_title"),
                task_type=row.get("task_type"),
            )
            count += 1
        return count

    def get_task_ids(self) -> set[str]:
        """Return the set of all task IDs currently stored in SQLite."""
        with self._get_connection() as conn:
            return {str(row[0]) for row in conn.execute("SELECT task_id FROM tasks;").fetchall()}

    def open_connection(self) -> sqlite3.Connection:
        """Open a configured SQLite connection for transactional batch operations."""
        return self._get_connection()
