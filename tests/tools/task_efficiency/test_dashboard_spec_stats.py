"""Unit tests for Spec Document statistics in the Task Efficiency Dashboard."""

from __future__ import annotations

from pathlib import Path

from tools.ase_compliance.governance.spec.drift import scan_specification_items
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

    stats = _compute_spec_stats(
        specs_root=tmp_path,
        usecases_root=tmp_path / "usecases",
        e2e_tests_root=tmp_path / "e2e",
    )

    assert stats["spec_docs"] == 1
    assert stats["features"] == {
        "total": 3,
        "draft_planned": 2,
        "implemented": 1,
        "tested": 1,
        "e2e_covered": 0,
        "e2e_implicit": 0,
    }
    assert stats["constraints"] == {
        "total": 2,
        "draft_planned": 1,
        "implemented": 1,
        "tested": 1,
        "e2e_covered": 0,
        "e2e_implicit": 0,
    }
    assert len(stats["documents"]) == 1
    doc = stats["documents"][0]
    assert doc["name"] == "DSN-TEST.md"
    assert doc["e2e_features"] is None
    assert doc["e2e_constraints"] is None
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


def test_compute_spec_stats_includes_e2e_distribution(tmp_path: Path) -> None:
    """Verify _compute_spec_stats aggregates E2E distribution per context with e2e_coverage.yaml."""
    specs_root = tmp_path / "specs"
    dsn_dir = specs_root / "dsn"
    fw_dir = specs_root / "fw"
    dsn_dir.mkdir(parents=True)
    fw_dir.mkdir(parents=True)

    (dsn_dir / "DSN-TEST.md").write_text(
        """---
id: DSN-TEST
context_id: DSN-TEST
title: Test DSN Spec
status: IMPLEMENTED
domain: dsn
description: Test DSN spec
---

### F-DSN-TEST-001: Covered Feature
- **Status:** `IMPLEMENTED`
- **Tested:** `true`

| ID | Constraint | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| F-DSN-TEST-001-C-001 | Covered constraint | `IMPLEMENTED` | `true` | `aaaaa` |

### F-DSN-TEST-002: Implicit Feature
- **Status:** `IMPLEMENTED`
- **Tested:** `true`

| ID | Constraint | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| F-DSN-TEST-002-C-001 | Implicit constraint | `IMPLEMENTED` | `true` | `bbbbb` |
| F-DSN-TEST-002-C-002 | Skipped constraint | `IMPLEMENTED` | `true` | `ccccc` |
""",
        encoding="utf-8",
        newline="\n",
    )
    (fw_dir / "FW-TEST.md").write_text(
        """---
id: FW-TEST
context_id: FW-TEST
title: Test FW Spec
status: DRAFT
domain: fw
description: Test FW spec
---

### F-FW-TEST-001: Unmapped Context Feature
- **Status:** `DRAFT`
- **Tested:** `false`
""",
        encoding="utf-8",
        newline="\n",
    )

    items = scan_specification_items(specs_dir=dsn_dir, repo_root=specs_root)
    usecases_root = tmp_path / "usecases"
    uc_dsn_dir = usecases_root / "dsn"
    uc_dsn_dir.mkdir(parents=True)
    (uc_dsn_dir / "UC-DSN-001-test.md").write_text(
        """---
id: UC-DSN-001
title: Test UC
status: APPROVED
test_file: tests/functional/e2e/test_dummy.py
test_marker: UC-DSN-001
---
""",
        encoding="utf-8",
        newline="\n",
    )
    (uc_dsn_dir / "e2e_coverage.yaml").write_text(
        f"""covered:
  F-DSN-TEST-001-C-001:
    hash: "{items["F-DSN-TEST-001-C-001"].spec_hash}"
    by: [UC-DSN-001]
implicit:
  F-DSN-TEST-002-C-001:
    hash: "{items["F-DSN-TEST-002-C-001"].spec_hash}"
    by: UC-DSN-001
    reason: "Bootstrapped"
skipped:
  F-DSN-TEST-002-C-002:
    hash: "{items["F-DSN-TEST-002-C-002"].spec_hash}"
    reason: "Unit-only invariant"
""",
        encoding="utf-8",
        newline="\n",
    )

    stats = _compute_spec_stats(
        specs_root=specs_root,
        usecases_root=usecases_root,
        e2e_tests_root=tmp_path / "e2e",
    )

    assert stats["features"]["e2e_covered"] == 1
    assert stats["features"]["e2e_implicit"] == 1
    assert stats["constraints"]["e2e_covered"] == 1
    assert stats["constraints"]["e2e_implicit"] == 1

    by_name = {d["name"]: d for d in stats["documents"]}
    assert by_name["DSN-TEST.md"]["e2e_features"] == {
        "total": 2,
        "covered": 1,
        "implicit": 1,
        "skipped": 0,
        "partial_uncovered": 0,
    }
    assert by_name["DSN-TEST.md"]["e2e_constraints"] == {
        "total": 3,
        "covered": 1,
        "implicit": 1,
        "skipped": 1,
        "partial_uncovered": 0,
    }
    assert by_name["FW-TEST.md"]["e2e_features"] is None
    assert by_name["FW-TEST.md"]["e2e_constraints"] is None


def test_render_dashboard_html_includes_spec_kpi_elements() -> None:
    """Verify rendered dashboard HTML contains the Specification Coverage KPI elements."""
    html = render_dashboard_html(json_payload='{"tasks": [], "milestones": [], "spec_stats": {}}')
    assert "kpi-spec-docs" in html
    assert "kpi-spec-features" in html
    assert "kpi-spec-constraints" in html
    assert "spec-docs-tbody" in html
    assert "renderSpecBar" in html
    assert "renderE2EBar" in html
    assert "E2E Distribution F" in html
    assert "E2E Distribution C" in html
    assert "No E2E manifest" in html
