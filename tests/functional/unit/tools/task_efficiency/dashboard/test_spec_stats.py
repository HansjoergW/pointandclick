"""Unit tests for Spec Document statistics in the Task Efficiency Dashboard."""

from __future__ import annotations

from pathlib import Path

from tools.task_efficiency.dashboard.builder import _compute_spec_stats
from tools.task_efficiency.dashboard.templates import render_dashboard_html


def test_compute_spec_stats_aggregates_features_and_constraints(tmp_path: Path) -> None:
    """Verify _compute_spec_stats counts spec docs, features, and constraints by status and tested flag."""
    dsn_dir = tmp_path / "dsn"
    dsn_dir.mkdir(parents=True)
    spec_file = dsn_dir / "DSN-TEST.md"
    spec_file.write_text(
        """---
id: DSN-TEST
context_id: DSN-TEST
title: Test Spec
status: DRAFT
domain: dsn
description: Test spec
---

### F-001: Feature One
- **Status:** `DRAFT`
- **Tested:** `false`

### F-002: Feature Two
- **Status:** `IMPLEMENTED`
- **Tested:** `true`

### F-003: Feature Three
- **Status:** `DEFINED`
- **Tested:** `false`

| ID | Constraint | Status | Tested |
| :--- | :--- | :--- | :--- |
| C-001 | Must be fast | `IMPLEMENTED` | `true` |
| C-002 | Must be safe | `PLANNED` | `false` |
""",
        encoding="utf-8",
    )

    stats = _compute_spec_stats(specs_root=tmp_path)

    assert stats["spec_docs"] == 1
    assert stats["features"] == {"total": 3, "draft_planned": 2, "implemented": 1, "tested": 1}
    assert stats["constraints"] == {"total": 2, "draft_planned": 1, "implemented": 1, "tested": 1}
    assert len(stats["documents"]) == 1
    doc = stats["documents"][0]
    assert doc["name"] == "DSN-TEST.md"
    assert doc["features"] == {
        "total": 3,
        "drift": 0,
        "draft_defined": 2,
        "implemented_untested": 0,
        "implemented_tested": 1,
    }
    assert doc["constraints"] == {
        "total": 2,
        "drift": 0,
        "draft_defined": 1,
        "implemented_untested": 0,
        "implemented_tested": 1,
    }


def test_render_dashboard_html_includes_spec_kpi_elements() -> None:
    """Verify rendered dashboard HTML contains the Specification Coverage KPI elements."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}}')
    assert "kpi-spec-docs" in html
    assert "kpi-spec-features" in html
    assert "kpi-spec-constraints" in html
    assert "spec-docs-tbody" in html
    assert "renderSpecBar" in html
