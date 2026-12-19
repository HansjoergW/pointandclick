"""Unit tests for P-DOC-SPC-007 (FrameworkSurfaceOwnershipRule)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.spec.surface_ownership_rule import FrameworkSurfaceOwnershipRule

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.registry import RuleRegistry


def _create_compliant_workspace(*, tmp_path: Path) -> Path:
    """Create a minimal compliant synthetic workspace with packages, specs, pyproject.toml, and manifest."""
    for pkg in ("src/pacframework", "src/pacframework/core", "src/paccli"):
        pkg_dir = tmp_path / pkg
        pkg_dir.mkdir(parents=True, exist_ok=True)
        (pkg_dir / "__init__.py").write_text("", encoding="utf-8", newline="\n")

    specs_dir = tmp_path / "docs" / "product" / "specs" / "fw"
    specs_dir.mkdir(parents=True, exist_ok=True)
    (specs_dir / "FW-ENGINE-BOOTSTRAP.md").write_text("# FW-ENGINE-BOOTSTRAP\n", encoding="utf-8", newline="\n")
    (specs_dir / "FW-CLI.md").write_text("# FW-CLI\n", encoding="utf-8", newline="\n")

    (tmp_path / "pyproject.toml").write_text(
        (
            '[project]\nname = "demo"\n\n[project.scripts]\n'
            'pac = "paccli.main:main"\n'
            'pac-designer = "pacdesigner.main:main"\n'
        ),
        encoding="utf-8",
        newline="\n",
    )

    (specs_dir / "surface_ownership.yaml").write_text(
        (
            "packages:\n"
            "  src/pacframework: [FW-ENGINE-BOOTSTRAP]\n"
            "  src/pacframework/core: internal\n"
            "  src/paccli: [FW-CLI]\n"
            "entrypoints:\n"
            "  pac: [FW-CLI]\n"
            "  pac-designer: internal\n"
        ),
        encoding="utf-8",
        newline="\n",
    )
    return tmp_path


def test_rule_metadata_and_project_namespace_registration() -> None:
    """Verify P-DOC-SPC-007 obeys the project-specific P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=FrameworkSurfaceOwnershipRule, is_builtin=False)

    rule = FrameworkSurfaceOwnershipRule()
    assert rule.metadata.id == "P-DOC-SPC-007"
    assert rule.metadata.category == "spec"
    assert [c.id for c in rule.metadata.checks] == [
        "P-DOC-SPC-007-C-01",
        "P-DOC-SPC-007-C-02",
        "P-DOC-SPC-007-C-03",
    ]


def test_compliant_workspace_passes(tmp_path: Path) -> None:
    """Verify a fully mapped workspace produces zero violations."""
    ws = _create_compliant_workspace(tmp_path=tmp_path)
    rule = FrameworkSurfaceOwnershipRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=ws, all_files=[]))
    assert violations == []


def test_unmapped_package_reports_violation(tmp_path: Path) -> None:
    """Verify an unmapped package under src/pacframework/ fails P-DOC-SPC-007-C-01."""
    ws = _create_compliant_workspace(tmp_path=tmp_path)
    new_pkg = ws / "src" / "pacframework" / "new_feature"
    new_pkg.mkdir(parents=True)
    (new_pkg / "__init__.py").write_text("", encoding="utf-8", newline="\n")

    rule = FrameworkSurfaceOwnershipRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=ws, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-007"
    assert "src/pacframework/new_feature" in violations[0].message


def test_stale_package_and_unknown_spec_id_report_violations(tmp_path: Path) -> None:
    """Verify stale package entries and unknown FW-* spec IDs fail P-DOC-SPC-007-C-02."""
    ws = _create_compliant_workspace(tmp_path=tmp_path)
    manifest = ws / "docs" / "product" / "specs" / "fw" / "surface_ownership.yaml"
    manifest.write_text(
        (
            "packages:\n"
            "  src/pacframework: [FW-NONEXISTENT]\n"
            "  src/pacframework/core: internal\n"
            "  src/pacframework/ghost: [FW-ENGINE-BOOTSTRAP]\n"
            "  src/paccli: [FW-CLI]\n"
            "entrypoints:\n"
            "  pac: [FW-CLI]\n"
            "  pac-designer: internal\n"
        ),
        encoding="utf-8",
        newline="\n",
    )

    rule = FrameworkSurfaceOwnershipRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=ws, all_files=[]))
    assert len(violations) == 2
    messages = [v.message for v in violations]
    assert any("src/pacframework/ghost" in m for m in messages)
    assert any("FW-NONEXISTENT" in m for m in messages)


def test_unmapped_cli_entrypoint_reports_violation(tmp_path: Path) -> None:
    """Verify an unmapped [project.scripts] entrypoint fails P-DOC-SPC-007-C-03."""
    ws = _create_compliant_workspace(tmp_path=tmp_path)
    (ws / "pyproject.toml").write_text(
        (
            '[project]\nname = "demo"\n\n[project.scripts]\n'
            'pac = "paccli.main:main"\n'
            'pac-designer = "pacdesigner.main:main"\n'
            'pac-extra = "paccli.extra:main"\n'
        ),
        encoding="utf-8",
        newline="\n",
    )

    rule = FrameworkSurfaceOwnershipRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=ws, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-007"
    assert "pac-extra" in violations[0].message


def test_missing_manifest_reports_violation(tmp_path: Path) -> None:
    """Verify missing surface_ownership.yaml reports a clear violation."""
    ws = _create_compliant_workspace(tmp_path=tmp_path)
    (ws / "docs" / "product" / "specs" / "fw" / "surface_ownership.yaml").unlink()

    rule = FrameworkSurfaceOwnershipRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=ws, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-007"
    assert "surface_ownership.yaml" in violations[0].message
