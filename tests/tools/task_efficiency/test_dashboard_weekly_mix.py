"""Unit tests for ISO-weekly Harness vs. Non-Harness task mix aggregation."""

from __future__ import annotations

import json
import re
from pathlib import Path

from tools.task_efficiency.dashboard.builder import generate_dashboard_html
from tools.task_efficiency.dashboard.weekly_mix import TASK_TYPE_ORDER, compute_weekly_task_mix


def test_compute_weekly_task_mix_empty_and_undated_tasks() -> None:
    """Empty inputs or undated tasks return an empty weeks list and null summary metrics."""
    result = compute_weekly_task_mix(
        tasks=[
            {"task_id": "TASK-001", "date": "-", "task_type": "HARNESS_OPTIMIZATION"},
            {"task_id": "TASK-002", "date": "invalid", "task_type": "FEATURE_IMPLEMENTATION"},
            {"task_id": "TASK-003", "task_type": "BUG_FIX"},
        ]
    )
    assert result["weeks"] == []
    assert result["summary"]["total_dated_tasks"] == 0
    assert result["summary"]["overall_harness_pct"] is None
    assert result["summary"]["last_4w_harness_pct"] is None
    assert result["summary"]["delta_pp"] is None


def test_compute_weekly_task_mix_iso_weeks_types_and_rolling_average() -> None:
    """Tasks group chronologically by ISO week with exact shares, unknown fallback, and 4W rolling avg."""
    tasks = [
        # 2026-W49: 2/2 Harness (100.0%)
        {"date": "2026-12-01", "task_type": "HARNESS_OPTIMIZATION"},
        {"date": "2026-12-03", "task_type": "HARNESS_OPTIMIZATION"},
        # 2026-W50: 1/2 Harness (50.0%), 1 Feature
        {"date": "2026-12-08", "task_type": "HARNESS_OPTIMIZATION"},
        {"date": "2026-12-10", "task_type": "FEATURE_IMPLEMENTATION"},
        # 2026-W51: 1/4 Harness (25.0%), 1 Bug, 1 Refactor, 1 Unknown -> GENERAL
        {"date": "2026-12-15", "task_type": "HARNESS_OPTIMIZATION"},
        {"date": "2026-12-16", "task_type": "BUG_FIX"},
        {"date": "2026-12-17", "task_type": "REFACTORING"},
        {"date": "2026-12-18", "task_type": "CUSTOM_UNKNOWN"},
        # 2026-W52: 0/2 Harness (0.0%), 1 Feature, 1 General
        {"date": "2026-12-22", "task_type": "FEATURE_IMPLEMENTATION"},
        {"date": "2026-12-24", "task_type": "GENERAL"},
        # 2026-W53: 0/2 Harness (0.0%), 2 Feature
        {"date": "2026-12-29", "task_type": "FEATURE_IMPLEMENTATION"},
        {"commit_timestamp": "2026-12-30T15:00:00+01:00", "task_type": "FEATURE_IMPLEMENTATION"},
    ]

    result = compute_weekly_task_mix(tasks=tasks, rolling_window=4)
    weeks = result["weeks"]
    assert [w["week"] for w in weeks] == [
        "2026-W49",
        "2026-W50",
        "2026-W51",
        "2026-W52",
        "2026-W53",
    ]

    # Rolling 4-week trailing average over harness_pct: [100, 50, 25, 0, 0]
    assert weeks[0]["harness_rolling_4w_pct"] == 100.0
    assert weeks[1]["harness_rolling_4w_pct"] == 75.0
    assert weeks[2]["harness_rolling_4w_pct"] == 58.3
    assert weeks[3]["harness_rolling_4w_pct"] == 43.8
    assert weeks[4]["harness_rolling_4w_pct"] == 18.8

    # W51 unknown type mapped cleanly to GENERAL
    w51 = weeks[2]
    assert w51["total"] == 4
    assert w51["harness_pct"] == 25.0
    assert w51["non_harness_pct"] == 75.0
    assert set(w51["counts"].keys()) == set(TASK_TYPE_ORDER)
    assert w51["counts"]["GENERAL"] == 1
    assert w51["pcts"]["BUG_FIX"] == 25.0

    # Summary: overall 4/12 = 33.3%; last 4 weeks (W50..W53) = 2/10 = 20.0%; delta = -13.3 pp
    summary = result["summary"]
    assert summary["total_dated_tasks"] == 12
    assert summary["overall_harness_count"] == 4
    assert summary["overall_non_harness_count"] == 8
    assert summary["overall_harness_pct"] == 33.3
    assert summary["last_4w_weeks"] == ["2026-W50", "2026-W51", "2026-W52", "2026-W53"]
    assert summary["last_4w_total"] == 10
    assert summary["last_4w_harness_count"] == 2
    assert summary["last_4w_harness_pct"] == 20.0
    assert summary["delta_pp"] == -13.3


def test_generate_dashboard_html_embeds_weekly_task_mix_payload(tmp_path: Path) -> None:
    """generate_dashboard_html embeds weekly_task_mix inside RAW_DATA."""
    index_path = tmp_path / "index.json"
    out_html = tmp_path / "dashboard.html"
    index_path.write_text(
        json.dumps(
            {
                "TASK-100": {
                    "task_title": "Harness tuning",
                    "task_type": "HARNESS_OPTIMIZATION",
                    "commit_timestamp": "2026-12-22T10:00:00+01:00",
                    "total_tool_calls": 10,
                    "lines_added": 20,
                    "lines_deleted": 5,
                },
                "TASK-101": {
                    "task_title": "New gameplay feature",
                    "task_type": "FEATURE_IMPLEMENTATION",
                    "commit_timestamp": "2026-12-23T10:00:00+01:00",
                    "total_tool_calls": 12,
                    "lines_added": 50,
                    "lines_deleted": 0,
                },
            }
        ),
        encoding="utf-8",
    )

    generate_dashboard_html(
        db_path=tmp_path / "missing.db",
        index_path=index_path,
        out_html=out_html,
    )
    html = out_html.read_text(encoding="utf-8")
    match = re.search(r"const RAW_DATA = (\{.*?\});\n", html)
    assert match is not None
    payload = json.loads(match.group(1))
    weekly = payload["weekly_task_mix"]
    assert weekly["summary"]["total_dated_tasks"] == 2
    assert weekly["summary"]["overall_harness_pct"] == 50.0
    assert len(weekly["weeks"]) == 1
    assert weekly["weeks"][0]["week"] == "2026-W52"
