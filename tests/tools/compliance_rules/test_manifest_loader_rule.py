"""Isolated unit tests for CompanionManifestResolutionRule (P-DOC-AST-004)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.game.manifest_loader_rule import CompanionManifestResolutionRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_companion_manifest_rule_namespace_and_loader_check(tmp_path: Path) -> None:
    """Verify P-DOC-AST-004 namespace registration and load_data_file binary guard detection."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=CompanionManifestResolutionRule, is_builtin=False)

    rule = CompanionManifestResolutionRule()
    assert rule.metadata.id == "P-DOC-AST-004"
    assert all(check.id.startswith("P-DOC-AST-004-C-") for check in rule.metadata.checks)

    bad_loader = tmp_path / "src" / "pacframework" / "core" / "json" / "loader.py"
    bad_loader.parent.mkdir(parents=True)
    bad_loader.write_text(
        "def load_data_file(*, path):\n    return {}\n",
        encoding="utf-8",
        newline="\n",
    )
    assert rule.applies_to(file_path=bad_loader)
    bad_ctx = ASTContext.from_file(path=bad_loader)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-AST-004"

    good_loader = tmp_path / "good_loader" / "src" / "pacframework" / "core" / "json" / "loader.py"
    good_loader.parent.mkdir(parents=True)
    good_loader.write_text(
        "BINARY_IMAGE_EXTENSIONS = frozenset({'.png'})\n"
        "def load_data_file(*, path):\n"
        "    if path in BINARY_IMAGE_EXTENSIONS:\n"
        "        raise InvalidAssetManifestError(file_path=str(path))\n"
        "    return {}\n",
        encoding="utf-8",
        newline="\n",
    )
    good_ctx = ASTContext.from_file(path=good_loader)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []


def test_companion_manifest_rule_spritesheet_check(tmp_path: Path) -> None:
    """Verify P-DOC-AST-004 detects missing binary-extension companion probe in ManifestSpriteSheet.__init__."""
    rule = CompanionManifestResolutionRule()

    bad_manifest = tmp_path / "src" / "pacframework" / "rendering" / "animation" / "manifest.py"
    bad_manifest.parent.mkdir(parents=True)
    bad_manifest.write_text(
        "class ManifestSpriteSheet:\n"
        "    def __init__(self, *, manifest_path):\n"
        "        self.manifest_path = manifest_path\n",
        encoding="utf-8",
        newline="\n",
    )
    assert rule.applies_to(file_path=bad_manifest)
    bad_ctx = ASTContext.from_file(path=bad_manifest)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-AST-004"

    good_manifest = tmp_path / "good" / "src" / "pacframework" / "rendering" / "animation" / "manifest.py"
    good_manifest.parent.mkdir(parents=True)
    good_manifest.write_text(
        "class ManifestSpriteSheet:\n"
        "    def __init__(self, *, manifest_path):\n"
        "        if manifest_path in BINARY_IMAGE_EXTENSIONS:\n"
        "            pass\n",
        encoding="utf-8",
        newline="\n",
    )
    good_ctx = ASTContext.from_file(path=good_manifest)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []
