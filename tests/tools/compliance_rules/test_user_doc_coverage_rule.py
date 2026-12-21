"""Unit tests for project-specific User Documentation Coverage rules (P-DOC-SPC-008 & P-DOC-SPC-009)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.spec.user_doc_coverage_rule import (
    DesignerUserDocCoverageRule,
    FrameworkUserDocCoverageRule,
)

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.registry import RuleRegistry


def _write_file(*, path: Path, content: str) -> None:
    """Create parent directories and write UTF-8 LF text."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def _seed_spec(
    *,
    workspace: Path,
    filename: str,
    features: list[tuple[str, str]],
    domain: str = "fw",
) -> Path:
    """Write a minimal specification file with the given (feature_id, status) entries."""
    blocks = [f"# SPEC-{filename.removesuffix('.md')}\n\n## Features\n"]
    for feature_id, status in features:
        blocks.append(
            f"### {feature_id}: Sample Feature\n"
            f"- **Status:** {status}\n"
            f"- **Tested:** true\n"
            f"- **Hash:** `abcde`\n\n"
            f"Sample description for {feature_id}.\n"
        )
    spec_path = workspace / "docs" / "product" / "specs" / domain / filename
    _write_file(path=spec_path, content="\n".join(blocks))
    return spec_path


def test_rule_registers_in_project_namespace() -> None:
    """Verify P-DOC-SPC-008 obeys the project P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=FrameworkUserDocCoverageRule, is_builtin=False)

    rule = FrameworkUserDocCoverageRule()
    assert rule.metadata.id == "P-DOC-SPC-008"
    assert [c.id for c in rule.metadata.checks] == [
        "P-DOC-SPC-008-C-01",
        "P-DOC-SPC-008-C-02",
    ]


def test_compliant_workspace_passes_and_excludes_draft_features(tmp_path: Path) -> None:
    """Verify compliant docs pass while DRAFT features are not required to be documented."""
    _seed_spec(
        workspace=tmp_path,
        filename="FW-AUDIO.md",
        features=[("F-FW-AUDIO-001", "IMPLEMENTED")],
    )
    _seed_spec(
        workspace=tmp_path,
        filename="FW-LPC-CLI.md",
        features=[
            ("F-FW-LPC-CLI-001", "DRAFT"),
            ("F-FW-LPC-CLI-002", "IMPLEMENTED"),
        ],
    )
    _write_file(
        path=tmp_path / "docs" / "user" / "framework" / "audio.md",
        content="# Audio\n\nCovers `F-FW-AUDIO-001` and `F-FW-LPC-CLI-002`.\n",
    )

    rule = FrameworkUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert violations == []


def test_detects_uncovered_implemented_feature(tmp_path: Path) -> None:
    """Verify P-DOC-SPC-008-C-01 flags IMPLEMENTED F-FW-* features missing from docs/user/framework/."""
    spec_path = _seed_spec(
        workspace=tmp_path,
        filename="FW-AUDIO.md",
        features=[
            ("F-FW-AUDIO-001", "IMPLEMENTED"),
            ("F-FW-AUDIO-002", "IMPLEMENTED"),
        ],
    )
    _write_file(
        path=tmp_path / "docs" / "user" / "framework" / "audio.md",
        content="# Audio\n\nCovers `F-FW-AUDIO-001` only.\n",
    )

    rule = FrameworkUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-008"
    assert violations[0].file_path == spec_path
    assert "P-DOC-SPC-008-C-01" in violations[0].message
    assert "F-FW-AUDIO-002" in violations[0].message


def test_detects_stale_and_draft_feature_references_in_user_docs(tmp_path: Path) -> None:
    """Verify P-DOC-SPC-008-C-02 flags unknown or DRAFT F-FW-* IDs referenced in user docs."""
    _seed_spec(
        workspace=tmp_path,
        filename="FW-LPC-CLI.md",
        features=[
            ("F-FW-LPC-CLI-001", "DRAFT"),
            ("F-FW-LPC-CLI-002", "IMPLEMENTED"),
        ],
    )
    doc_path = tmp_path / "docs" / "user" / "framework" / "cli.md"
    _write_file(
        path=doc_path,
        content="# CLI\n\nValid: `F-FW-LPC-CLI-002`\nDraft: `F-FW-LPC-CLI-001`\nStale: `F-FW-UNKNOWN-999`\n",
    )

    rule = FrameworkUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert len(violations) == 2
    assert all(v.rule_id == "P-DOC-SPC-008" for v in violations)
    assert all(v.file_path == doc_path for v in violations)
    messages = {v.message for v in violations}
    assert any("F-FW-LPC-CLI-001" in m and "P-DOC-SPC-008-C-02" in m for m in messages)
    assert any("F-FW-UNKNOWN-999" in m and "P-DOC-SPC-008-C-02" in m for m in messages)


def test_detects_missing_user_docs_directory(tmp_path: Path) -> None:
    """Verify P-DOC-SPC-008-C-01 reports missing docs/user/framework/ directory."""
    _seed_spec(
        workspace=tmp_path,
        filename="FW-AUDIO.md",
        features=[("F-FW-AUDIO-001", "IMPLEMENTED")],
    )

    rule = FrameworkUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-008"
    assert "P-DOC-SPC-008-C-01" in violations[0].message


def test_empty_workspace_without_fw_specs_returns_no_violations(tmp_path: Path) -> None:
    """Verify synthetic workspaces without FW specs do not produce false positives."""
    rule = FrameworkUserDocCoverageRule()
    assert rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[])) == []


def test_designer_rule_registers_in_project_namespace() -> None:
    """Verify P-DOC-SPC-009 obeys the project P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=DesignerUserDocCoverageRule, is_builtin=False)

    rule = DesignerUserDocCoverageRule()
    assert rule.metadata.id == "P-DOC-SPC-009"
    assert [c.id for c in rule.metadata.checks] == [
        "P-DOC-SPC-009-C-01",
        "P-DOC-SPC-009-C-02",
    ]


def test_designer_compliant_workspace_passes_and_handles_backticked_status_and_defined_exclusion(
    tmp_path: Path,
) -> None:
    """Verify P-DOC-SPC-009 parses backticked IMPLEMENTED status and excludes DEFINED features."""
    _seed_spec(
        workspace=tmp_path,
        domain="dsn",
        filename="DSN-CANVAS.md",
        features=[
            ("F-DSN-CANVAS-001", "IMPLEMENTED"),
            ("F-DSN-CANVAS-016", "`IMPLEMENTED`"),
        ],
    )
    _seed_spec(
        workspace=tmp_path,
        domain="dsn",
        filename="DSN-CUTSCENE-EDITOR.md",
        features=[
            ("F-DSN-CUTSCENE-EDITOR-001", "IMPLEMENTED"),
            ("F-DSN-CUTSCENE-EDITOR-006", "DEFINED"),
        ],
    )
    _write_file(
        path=tmp_path / "docs" / "user" / "designer" / "canvas.md",
        content="# Canvas\n\nCovers `F-DSN-CANVAS-001`, `F-DSN-CANVAS-016`, and `F-DSN-CUTSCENE-EDITOR-001`.\n",
    )

    rule = DesignerUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert violations == []


def test_designer_detects_uncovered_implemented_feature_including_backticked_status(tmp_path: Path) -> None:
    """Verify P-DOC-SPC-009-C-01 flags uncovered IMPLEMENTED F-DSN-* features including backticked status."""
    spec_path = _seed_spec(
        workspace=tmp_path,
        domain="dsn",
        filename="DSN-CANVAS.md",
        features=[
            ("F-DSN-CANVAS-001", "IMPLEMENTED"),
            ("F-DSN-CANVAS-016", "`IMPLEMENTED`"),
        ],
    )
    _write_file(
        path=tmp_path / "docs" / "user" / "designer" / "canvas.md",
        content="# Canvas\n\nCovers `F-DSN-CANVAS-001` only.\n",
    )

    rule = DesignerUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-009"
    assert violations[0].file_path == spec_path
    assert "P-DOC-SPC-009-C-01" in violations[0].message
    assert "F-DSN-CANVAS-016" in violations[0].message


def test_designer_detects_stale_and_defined_feature_references_in_user_docs(tmp_path: Path) -> None:
    """Verify P-DOC-SPC-009-C-02 flags unknown or DEFINED F-DSN-* IDs referenced in user docs."""
    _seed_spec(
        workspace=tmp_path,
        domain="dsn",
        filename="DSN-CUTSCENE-EDITOR.md",
        features=[
            ("F-DSN-CUTSCENE-EDITOR-001", "IMPLEMENTED"),
            ("F-DSN-CUTSCENE-EDITOR-006", "DEFINED"),
        ],
    )
    doc_path = tmp_path / "docs" / "user" / "designer" / "cutscene.md"
    _write_file(
        path=doc_path,
        content=(
            "# Cutscene\n\n"
            "Valid: `F-DSN-CUTSCENE-EDITOR-001`\n"
            "Defined: `F-DSN-CUTSCENE-EDITOR-006`\n"
            "Stale: `F-DSN-UNKNOWN-999`\n"
        ),
    )

    rule = DesignerUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert len(violations) == 2
    assert all(v.rule_id == "P-DOC-SPC-009" for v in violations)
    assert all(v.file_path == doc_path for v in violations)
    messages = {v.message for v in violations}
    assert any("F-DSN-CUTSCENE-EDITOR-006" in m and "P-DOC-SPC-009-C-02" in m for m in messages)
    assert any("F-DSN-UNKNOWN-999" in m and "P-DOC-SPC-009-C-02" in m for m in messages)


def test_designer_detects_missing_user_docs_directory(tmp_path: Path) -> None:
    """Verify P-DOC-SPC-009-C-01 reports missing docs/user/designer/ directory."""
    _seed_spec(
        workspace=tmp_path,
        domain="dsn",
        filename="DSN-SHELL.md",
        features=[("F-DSN-SHELL-001", "IMPLEMENTED")],
    )

    rule = DesignerUserDocCoverageRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-009"
    assert "P-DOC-SPC-009-C-01" in violations[0].message


def test_empty_workspace_without_dsn_specs_returns_no_violations(tmp_path: Path) -> None:
    """Verify synthetic workspaces without DSN specs do not produce false positives."""
    rule = DesignerUserDocCoverageRule()
    assert rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[])) == []
