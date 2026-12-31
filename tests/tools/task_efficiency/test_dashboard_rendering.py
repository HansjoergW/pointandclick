"""Unit tests for the modular tabbed dashboard renderer and Phase 1 constraints."""

from __future__ import annotations

import json
from pathlib import Path

from tools.task_efficiency.dashboard.builder import generate_dashboard_html
from tools.task_efficiency.dashboard.templates import render_dashboard_html


def test_render_dashboard_html_contains_tabs_hash_router_and_header_pills() -> None:
    """Verify F-TOOL-DASH-001: 4-tab navigation, URL hash routing, and persistent header pills."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}, "project_stats": {}}')
    for tab_id in ("tab-overview", "tab-specs", "tab-history", "tab-tasks", "tab-guide"):
        assert tab_id in html
    assert "info-tip" in html
    assert "data-tip=" in html
    for pill_id in ("pill-drift", "pill-active-task", "pill-escalations", "header-timestamp"):
        assert pill_id in html
    assert "window.location.hash" in html
    assert "hashchange" in html


def test_render_dashboard_html_contains_overview_clusters_and_spec_filters() -> None:
    """Verify F-TOOL-DASH-002 and F-TOOL-DASH-003: 4 KPI clusters, context bars, and SpecDocs filters."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}, "project_stats": {}}')
    for kpi_id in (
        "kpi-src-loc",
        "kpi-fw-dsn",
        "kpi-tests-breakdown",
        "kpi-tools-docs",
        "kpi-spec-docs",
        "kpi-spec-features",
        "kpi-spec-constraints",
        "kpi-spec-e2e",
        "kpi-spec-drift",
        "kpi-total-tasks",
        "kpi-backlog-active",
        "kpi-backlog-planned",
        "kpi-lessons-escalate",
        "kpi-avg-tools",
        "kpi-avg-rw",
        "kpi-avg-ast",
        "overview-context-bars",
        "overview-recent-tbody",
    ):
        assert kpi_id in html

    for spec_ctrl in ("spec-context-pills", "spec-only-drift", "spec-only-uncovered", "data-spec-sort"):
        assert spec_ctrl in html


def test_render_dashboard_html_enforces_chart_refinements() -> None:
    """Verify F-TOOL-DASH-004: density, negative churn, normalized guardrails, dual Y-axis, date X-axis."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}, "project_stats": {}}')
    # Chart 1: Module Density on secondary Y-axis
    assert "Src Density (LOC/mod)" in html
    assert "d.src_avg_loc" in html
    assert 'yAxisID: "y1"' in html
    # Chart 3: Lines Deleted plotted downward as negative
    assert "-Math.abs(d.lines_deleted || 0)" in html
    # Chart 4: Guardrails normalized per 100 gross churned lines with min denominator 50
    assert "Math.max((d.lines_added || 0) + (d.lines_deleted || 0), 50)" in html
    assert "Re-Edits / 100 Churn" in html
    assert "Failed Cmds / 100 Churn" in html
    assert "bar-pct" in html
    # Chart 5a & 5b: Separate Read-to-Write Ratio and Orientation Overhead charts
    assert "chart-rw-ratio" in html
    assert "chart-orientation" in html
    assert "repeat(2, minmax(0, 1fr))" in html
    # Shared X-axis: sparse date ticks + task/title hover tooltip
    assert "autoSkip: true" in html
    assert "maxTicksLimit: 12" in html


def test_render_dashboard_html_enforces_complete_paginated_task_list() -> None:
    """Verify F-TOOL-DASH-005: No 50-task truncation cap, full search/filter/sort/pagination controls."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}, "project_stats": {}}')
    assert "data.slice(-50)" not in html
    for ctrl in (
        "tasks-search",
        "tasks-status",
        "tasks-category",
        "tasks-type",
        "tasks-page-size",
        "tasks-tbody",
        "tasks-prev-btn",
        "tasks-next-btn",
        "getAllMergedTasks",
    ):
        assert ctrl in html


def test_dashboard_submodules_respect_500_loc_ceiling() -> None:
    """Verify F-TOOL-DASH-001-C-004: All dashboard generator submodules remain <= 500 LOC."""
    dashboard_dir = Path("tools/task_efficiency/dashboard")
    py_files = sorted(dashboard_dir.glob("*.py"))
    assert len(py_files) >= 5
    for path in py_files:
        loc = len(path.read_text(encoding="utf-8").splitlines())
        assert loc <= 500, f"{path} exceeds 500 LOC ({loc} lines)"


def test_generate_dashboard_html_end_to_end_from_index(tmp_path: Path) -> None:
    """Verify generate_dashboard_html writes standalone HTML with embedded project_stats and generated_at."""
    index_path = tmp_path / "index.json"
    out_html = tmp_path / "dashboard.html"
    index_data = {
        "TASK-001": {
            "task_title": "Sample Task",
            "task_type": "FEATURE_IMPLEMENTATION",
            "commit_timestamp": "2026-12-01T10:00:00Z",
            "lines_added": 120,
            "lines_deleted": 30,
            "net_lines_changed": 90,
            "total_tool_calls": 25,
            "re_edited_files_count": 1,
            "failed_commands_count": 0,
            "failed_edits_count": 1,
            "ast_to_view_ratio": 0.75,
            "codebase_size": {"src_lines": 1000, "test_lines": 800, "src_avg_lines_per_module": 125.0},
        }
    }
    index_path.write_text(json.dumps(index_data), encoding="utf-8", newline="\n")

    generate_dashboard_html(db_path=tmp_path / "missing.db", index_path=index_path, out_html=out_html)
    assert out_html.exists()
    content = out_html.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in content
    assert '"generated_at":' in content
    assert '"project_stats":' in content
    assert '"TASK-001"' in content


def test_spec_stats_schema_contract_and_script_escaping(tmp_path: Path) -> None:
    """Verify JS consumes canonical _compute_spec_stats() keys, guards Chart CDN, and escapes </script>."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}, "project_stats": {}}')
    # Canonical spec_stats keys emitted by builder._compute_spec_stats()
    for canonical_key in (
        "specStats.documents",
        "specStats.spec_docs",
        "dist.draft_defined",
        "dist.implemented_untested",
        "dist.implemented_tested",
        "e2eDist.covered",
        "e2eDist.implicit",
        "e2eDist.skipped",
        "e2eDist.partial_uncovered",
        'typeof Chart === "undefined"',
    ):
        assert canonical_key in html

    # Verify </script> in task title is escaped in generated HTML
    index_path = tmp_path / "index.json"
    out_html = tmp_path / "escaped.html"
    index_path.write_text(
        json.dumps({"TASK-999": {"task_title": "Break </script> tag", "task_type": "GENERAL"}}),
        encoding="utf-8",
        newline="\n",
    )
    generate_dashboard_html(db_path=tmp_path / "missing.db", index_path=index_path, out_html=out_html)
    rendered = out_html.read_text(encoding="utf-8")
    assert "Break <\\/script> tag" in rendered
    assert "Break </script> tag" not in rendered


def test_phase2_extended_telemetry_elements_and_payload(tmp_path: Path) -> None:
    """Verify Phase 2 KPIs, charts, table columns, and qa_runs payload are rendered."""
    index_path = tmp_path / "index.json"
    out_html = tmp_path / "phase2.html"
    index_path.write_text(
        json.dumps(
            {
                "TASK-296": {
                    "task_title": "Phase 2 Telemetry",
                    "task_type": "HARNESS_OPTIMIZATION",
                    "commit_timestamp": "2026-12-06T14:00:00Z",
                    "prep_active_duration_s": 90.0,
                    "impl_active_duration_s": 240.0,
                    "impl_tokens_per_100_churn": 1850.5,
                    "codebase_size": {"src_lines": 1000, "test_lines": 800, "docs_lines": 5000, "tools_lines": 3000},
                }
            }
        ),
        encoding="utf-8",
        newline="\n",
    )
    generate_dashboard_html(db_path=tmp_path / "missing.db", index_path=index_path, out_html=out_html)
    rendered = out_html.read_text(encoding="utf-8")
    for token in (
        'id="kpi-latest-qa"',
        'id="kpi-avg-duration"',
        'id="kpi-avg-tokens"',
        'id="chart-telemetry"',
        'id="chart-qa-runs"',
        '"Docs LOC"',
        '"Tools LOC"',
        'data-task-sort="total_active_duration_s"',
        'data-task-sort="impl_tokens_per_100_churn"',
        '"qa_runs":',
        '"impl_tokens_per_100_churn": 1850.5',
    ):
        assert token in rendered


def test_overview_weekly_task_mix_charts_kpi_and_guide() -> None:
    """Verify F-TOOL-DASH-002-C-006 and C-007: Overview weekly mix charts, KPI, isolated lifecycle, and guide."""
    html = render_dashboard_html(
        json_payload='{"tasks": [], "milestones": [], "spec_stats": {}, "project_stats": {}, "weekly_task_mix": {}}'
    )
    for token in (
        'id="kpi-harness-share"',
        '<div class="chart-wrapper"><canvas id="chart-overview-harness-ratio"></canvas></div>',
        '<div class="chart-wrapper"><canvas id="chart-overview-task-mix"></canvas></div>',
        "const overviewCharts = {};",
        "function renderOverviewTaskMixCharts()",
        "Harness 4W Rolling Avg (%)",
        "Weekly Harness vs. Non-Harness Share (%)",
        "Weekly Task-Type Mix (%)",
        "Harness Share (4W vs All)",
        "Weekly Task-Mix Charts",
        '"HARNESS_OPTIMIZATION"',
        '"FEATURE_IMPLEMENTATION"',
        '"BUG_FIX"',
        '"REFACTORING"',
        '"GENERAL"',
    ):
        assert token in html
