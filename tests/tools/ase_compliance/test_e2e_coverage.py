"""Unit tests for E2E coverage engine, DOC-SPC-006 rule, and CLI subcommand."""

from __future__ import annotations

import json
from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.e2e_coverage_rule import E2ECoverageRule
from tools.ase_compliance.cli import run_cli
from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import Severity
from tools.ase_compliance.governance.spec.drift import scan_specification_items
from tools.ase_compliance.governance.spec.e2e_coverage import (
    compute_e2e_coverage,
    format_coverage_report,
)


def _create_synthetic_workspace(*, root: Path) -> dict[str, str]:
    """Create a minimal synthetic specs/usecases/e2e workspace and return computed hashes."""
    specs_dsn = root / "docs" / "product" / "specs" / "dsn"
    specs_dsn.mkdir(parents=True)
    (specs_dsn / "DSN-DEMO.md").write_text(
        "---\n"
        "id: DSN-DEMO\n"
        "title: Demo Spec\n"
        "type: spec\n"
        "status: active\n"
        "---\n\n"
        "### F-DSN-DEMO-001: Constrained Feature\n"
        "Feature with two constraints.\n\n"
        "| ID | Constraint | Status | Tested | Hash |\n"
        "| :--- | :--- | :--- | :--- | :--- |\n"
        "| F-DSN-DEMO-001-C-001 | First constraint | IMPLEMENTED | true | aaaaa |\n"
        "| F-DSN-DEMO-001-C-002 | Second constraint | IMPLEMENTED | true | bbbbb |\n\n"
        "### F-DSN-DEMO-002: Unconstrained Feature\n"
        "Feature without constraints.\n\n"
        "### F-DSN-DEMO-003: Skipped Feature\n"
        "Feature with one skipped constraint.\n\n"
        "| ID | Constraint | Status | Tested | Hash |\n"
        "| :--- | :--- | :--- | :--- | :--- |\n"
        "| F-DSN-DEMO-003-C-001 | Internal serialization rule | IMPLEMENTED | true | ccccc |\n",
        encoding="utf-8",
        newline="\n",
    )

    uc_dsn = root / "docs" / "product" / "usecases" / "dsn"
    uc_dsn.mkdir(parents=True)
    (uc_dsn / "UC-DSN-001-demo.md").write_text(
        "---\n"
        "id: UC-DSN-001\n"
        "title: Demo UC\n"
        "type: usecase\n"
        "status: approved\n"
        "traceability:\n"
        "  test_file: tests/functional/e2e/pacdesigner/test_demo_e2e.py\n"
        "  test_marker: UC-DSN-001\n"
        "---\n# UC-DSN-001\n",
        encoding="utf-8",
        newline="\n",
    )

    e2e_dir = root / "tests" / "functional" / "e2e" / "pacdesigner"
    e2e_dir.mkdir(parents=True)
    (e2e_dir / "test_demo_e2e.py").write_text(
        "import pytest\n\n@pytest.mark.e2e\n@pytest.mark.usecase('UC-DSN-001')\ndef test_demo():\n    assert True\n",
        encoding="utf-8",
        newline="\n",
    )

    spec_items = scan_specification_items(specs_dir=specs_dsn, repo_root=root / "docs" / "product" / "specs")
    return {k: v.spec_hash for k, v in spec_items.items()}


def test_compute_e2e_coverage_rollup_and_dispositions(tmp_path: Path) -> None:
    """Verify COVERED, PARTIAL, IMPLICIT, SKIPPED, and UNCOVERED roll-up semantics."""
    hashes = _create_synthetic_workspace(root=tmp_path)
    manifest = tmp_path / "docs" / "product" / "usecases" / "dsn" / "e2e_coverage.yaml"
    manifest.write_text(
        "covered:\n"
        "  F-DSN-DEMO-001-C-001:\n"
        f'    hash: "{hashes["F-DSN-DEMO-001-C-001"]}"\n'
        "    by: [UC-DSN-001]\n"
        "  F-DSN-DEMO-002:\n"
        f'    hash: "{hashes["F-DSN-DEMO-002"]}"\n'
        "    by: [UC-DSN-001]\n"
        "skipped:\n"
        "  F-DSN-DEMO-003-C-001:\n"
        f'    hash: "{hashes["F-DSN-DEMO-003-C-001"]}"\n'
        '    reason: "Pure unit serialization detail."\n',
        encoding="utf-8",
        newline="\n",
    )

    report = compute_e2e_coverage(
        specs_dir=tmp_path / "docs" / "product" / "specs",
        usecases_dir=tmp_path / "docs" / "product" / "usecases",
        e2e_tests_dir=tmp_path / "tests" / "functional" / "e2e",
        context="dsn",
    )

    assert report.issues == ()
    status_map = {item.spec_id: item.status for item in report.items}
    assert status_map["F-DSN-DEMO-001"] == "PARTIAL"
    assert status_map["F-DSN-DEMO-001-C-001"] == "COVERED"
    assert status_map["F-DSN-DEMO-001-C-002"] == "UNCOVERED"
    assert status_map["F-DSN-DEMO-002"] == "COVERED"
    assert status_map["F-DSN-DEMO-003"] == "SKIPPED"


def test_parent_feature_does_not_auto_cover_child_constraints(tmp_path: Path) -> None:
    """Listing a parent Feature ID with constraints must roll up as PARTIAL, not COVERED."""
    hashes = _create_synthetic_workspace(root=tmp_path)
    manifest = tmp_path / "docs" / "product" / "usecases" / "dsn" / "e2e_coverage.yaml"
    manifest.write_text(
        f'covered:\n  F-DSN-DEMO-001:\n    hash: "{hashes["F-DSN-DEMO-001"]}"\n    by: [UC-DSN-001]\n',
        encoding="utf-8",
        newline="\n",
    )

    report = compute_e2e_coverage(
        specs_dir=tmp_path / "docs" / "product" / "specs",
        usecases_dir=tmp_path / "docs" / "product" / "usecases",
        e2e_tests_dir=tmp_path / "tests" / "functional" / "e2e",
        context="dsn",
    )
    status_map = {item.spec_id: item.status for item in report.items}
    assert status_map["F-DSN-DEMO-001"] == "PARTIAL"
    assert status_map["F-DSN-DEMO-001-C-001"] == "UNCOVERED"


def test_integrity_errors_hash_drift_unknown_ids_and_conflicts(tmp_path: Path) -> None:
    """Verify hash mismatch, unknown IDs, schema errors, conflicts, and orphan markers."""
    hashes = _create_synthetic_workspace(root=tmp_path)
    manifest = tmp_path / "docs" / "product" / "usecases" / "dsn" / "e2e_coverage.yaml"
    manifest.write_text(
        "covered:\n"
        "  F-DSN-DEMO-001-C-001:\n"
        '    hash: "00000"\n'
        "    by: [UC-DSN-999]\n"
        "  F-DSN-DOES-NOT-EXIST:\n"
        '    hash: "abcde"\n'
        "    by: [UC-DSN-001]\n"
        "skipped:\n"
        "  F-DSN-DEMO-001-C-001:\n"
        f'    hash: "{hashes["F-DSN-DEMO-001-C-001"]}"\n'
        '    reason: "Conflicting duplicate."\n'
        "  F-DSN-DEMO-003-C-001:\n"
        '    hash: "stale"\n'
        '    reason: "Stale hash on skipped."\n'
        "unknown_bucket: {}\n",
        encoding="utf-8",
        newline="\n",
    )
    # Add draft UC (allowed without test) and approved UC without test (error)
    uc_dir = tmp_path / "docs" / "product" / "usecases" / "dsn"
    (uc_dir / "UC-DSN-002-draft.md").write_text(
        "---\nid: UC-DSN-002\nstatus: draft\ntraceability:\n  test_marker: UC-DSN-002\n---\n",
        encoding="utf-8",
        newline="\n",
    )
    (uc_dir / "UC-DSN-003-missing-test.md").write_text(
        "---\nid: UC-DSN-003\nstatus: approved\ntraceability:\n  test_marker: UC-DSN-003\n---\n",
        encoding="utf-8",
        newline="\n",
    )
    # Add orphan test marker
    e2e_dir = tmp_path / "tests" / "functional" / "e2e" / "pacdesigner"
    (e2e_dir / "test_orphan_e2e.py").write_text(
        "import pytest\n@pytest.mark.usecase('UC-DSN-404')\ndef test_orphan():\n    pass\n",
        encoding="utf-8",
        newline="\n",
    )

    report = compute_e2e_coverage(
        specs_dir=tmp_path / "docs" / "product" / "specs",
        usecases_dir=tmp_path / "docs" / "product" / "usecases",
        e2e_tests_dir=tmp_path / "tests" / "functional" / "e2e",
        context="dsn",
    )
    codes = {issue.code for issue in report.issues}
    assert "SPEC_HASH_MISMATCH" in codes
    assert "UNKNOWN_SPEC_ID" in codes
    assert "UNKNOWN_UC_ID" in codes
    assert "CONFLICTING_COVERAGE_ENTRY" in codes
    assert "INVALID_COVERAGE_SCHEMA" in codes
    assert "MISSING_E2E_TEST_MARKER" in codes
    assert "ORPHAN_TEST_MARKER" in codes
    # Draft UC-DSN-002 must not trigger MISSING_E2E_TEST_MARKER
    assert not any("UC-DSN-002" in i.message for i in report.issues)


def test_e2e_coverage_rule_emits_single_compact_warning(tmp_path: Path) -> None:
    """DOC-SPC-006 emits at most one compact WARNING per context when uncovered items exist."""
    hashes = _create_synthetic_workspace(root=tmp_path)
    manifest = tmp_path / "docs" / "product" / "usecases" / "dsn" / "e2e_coverage.yaml"
    manifest.write_text(
        f'covered:\n  F-DSN-DEMO-001-C-001:\n    hash: "{hashes["F-DSN-DEMO-001-C-001"]}"\n    by: [UC-DSN-001]\n',
        encoding="utf-8",
        newline="\n",
    )

    rule = E2ECoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    errors = [v for v in violations if v.severity == Severity.ERROR]
    warnings = [v for v in violations if v.severity == Severity.WARNING]
    assert errors == []
    assert len(warnings) == 1
    assert "E2E coverage advisory (dsn)" in warnings[0].message


def test_cli_e2e_coverage_text_and_json(tmp_path: Path, capsys: object) -> None:
    """Verify CLI e2e-coverage subcommand outputs valid JSON and text reports."""
    hashes = _create_synthetic_workspace(root=tmp_path)
    manifest = tmp_path / "docs" / "product" / "usecases" / "dsn" / "e2e_coverage.yaml"
    manifest.write_text(
        f'covered:\n  F-DSN-DEMO-002:\n    hash: "{hashes["F-DSN-DEMO-002"]}"\n    by: [UC-DSN-001]\n',
        encoding="utf-8",
        newline="\n",
    )

    exit_code = run_cli(
        args=[
            "e2e-coverage",
            "--context",
            "dsn",
            "--format",
            "json",
            "--only-uncovered",
            "--workspace-root",
            str(tmp_path),
        ]
    )
    assert exit_code == 0

    report = compute_e2e_coverage(
        specs_dir=tmp_path / "docs" / "product" / "specs",
        usecases_dir=tmp_path / "docs" / "product" / "usecases",
        e2e_tests_dir=tmp_path / "tests" / "functional" / "e2e",
        context="dsn",
    )
    parsed = json.loads(format_coverage_report(report=report, fmt="json", only_uncovered=True))
    assert parsed["context"] == "dsn"
    assert all(i["status"] in {"UNCOVERED", "PARTIAL"} for i in parsed["items"])
    text_out = format_coverage_report(report=report, fmt="text", only_uncovered=True)
    assert "DSN-DEMO" in text_out
    assert "Uncovered / Partial Items" in text_out
