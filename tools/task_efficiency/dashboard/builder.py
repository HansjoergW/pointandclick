"""Dashboard builder that fetches metrics from EfficiencyDatabase and orchestrates HTML generation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tools.task_efficiency.dashboard.templates import render_dashboard_html
from tools.task_efficiency.db import DEFAULT_DB_PATH, EfficiencyDatabase


def classify_task_category(*, task_type: str | None = None) -> str:
    """Classify task into 'harness' or 'framework' strictly based on standardized task_type."""
    if task_type == "HARNESS_OPTIMIZATION":
        return "harness"
    return "framework"


def generate_dashboard_html(
    *,
    db_path: Path = DEFAULT_DB_PATH,
    index_path: Path = Path("docs/engineering/reports/task_efficiency_index.json"),
    out_html: Path = Path("docs/engineering/reports/task_efficiency_dashboard.html"),
) -> None:
    """Generate standalone interactive dashboard HTML directly from EfficiencyDatabase or JSON index."""
    tasks_records: list[dict[str, Any]] = []

    if db_path.exists():
        db = EfficiencyDatabase(db_path=db_path)
        tasks_records = db.get_dashboard_dataset()
    elif index_path.exists():
        index_data: dict[str, dict[str, Any]] = json.loads(index_path.read_text(encoding="utf-8"))

        def _sort_key(item: tuple[str, dict[str, Any]]) -> str:
            ts = str(item[1].get("commit_timestamp") or "")
            return ts if ts else f"9999-{item[0]}"

        sorted_items = sorted(index_data.items(), key=_sort_key)
        for tid, row in sorted_items:
            raw_ts = str(row.get("commit_timestamp") or "")
            date_str = raw_ts[:10] if len(raw_ts) >= 10 else "-"
            title = str(row.get("task_title") or tid)
            cs = row.get("codebase_size") or {}
            task_type = str(row.get("task_type") or "REFACTORING")
            category = classify_task_category(task_type=task_type)
            lines_add = row.get("lines_added", 0)
            lines_del = row.get("lines_deleted", 0)
            total_churn = lines_add + lines_del

            tasks_records.append(
                {
                    "task_id": tid,
                    "label": f"{tid} ({date_str})",
                    "title": title,
                    "date": date_str,
                    "task_type": task_type,
                    "category": category,
                    "total_churn": total_churn,
                    "src_lines": cs.get("src_lines", 0),
                    "test_lines": cs.get("test_lines", 0),
                    "src_avg_loc": round(cs.get("src_avg_lines_per_module", 0.0), 1),
                    "test_avg_loc": round(cs.get("test_avg_lines_per_module", 0.0), 1),
                    "total_tools": row.get("total_tool_calls", 0),
                    "prep_tools": row.get("prep_tool_calls", 0),
                    "impl_tools": row.get("impl_tool_calls", 0),
                    "total_steps": row.get("total_steps", 0),
                    "lines_added": lines_add,
                    "lines_deleted": lines_del,
                    "net_lines": row.get("net_lines_changed", 0),
                    "read_write_ratio": round(row.get("read_to_write_ratio", 0.0), 1),
                    "re_edits": row.get("re_edited_files_count", 0),
                    "failed_cmds": row.get("failed_commands_count", 0),
                    "orientation_calls": row.get("orientation_tool_calls_before_first_edit", 0),
                    "prep_orient": row.get("prep_orientation_calls", 0),
                    "impl_orient": row.get(
                        "impl_orientation_calls", row.get("orientation_tool_calls_before_first_edit", 0)
                    ),
                    "has_separate_prep_log": bool(row.get("has_separate_prep_log", False)),
                    "commit_hash": str(row.get("commit_hash") or "-")[:7],
                }
            )
    else:
        raise FileNotFoundError(f"Neither SQLite database ({db_path}) nor index ({index_path}) found.")

    milestones = [
        {"id": "TASK-082", "name": "Guidelines & Clean Arch", "color": "#10b981"},
        {"id": "TASK-095", "name": "AST Refactoring Tooling", "color": "#f59e0b"},
        {"id": "TASK-120", "name": "Codebase Index", "color": "#8b5cf6"},
        {"id": "TASK-123", "name": "inspect-ast CLI", "color": "#06b6d4"},
        {"id": "TASK-140", "name": "Token-Optimized QA Runner", "color": "#38bdf8"},
    ]

    json_payload = json.dumps(
        {
            "tasks": tasks_records,
            "milestones": milestones,
        }
    )

    html_content = render_dashboard_html(json_payload=json_payload)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_content, encoding="utf-8")
