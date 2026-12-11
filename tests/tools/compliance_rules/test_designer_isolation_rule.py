"""Unit tests for DesignerLayerIsolationRule (P-DES-ARC-001)."""

from pathlib import Path

from rules.compliance.architecture.designer_isolation import DesignerLayerIsolationRule

from tools.ase_compliance.core.context import ASTContext


def test_designer_layer_isolation_catches_illegal_import(tmp_path: Path) -> None:
    rule = DesignerLayerIsolationRule()

    # Positive test: illegal import from pacdesigner inside pacframework
    violating_file = tmp_path / "src" / "pacframework" / "core" / "scene.py"
    violating_file.parent.mkdir(parents=True)
    violating_file.write_text("from pacdesigner.canvas import CanvasWidget\n", encoding="utf-8")

    ctx = ASTContext.from_file(path=violating_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DES-ARC-001"
    assert violations[0].line == 1

    # Negative test: compliant import
    clean_file = tmp_path / "src" / "pacframework" / "core" / "clean.py"
    clean_file.write_text("from pacframework.exceptions import EngineError\n", encoding="utf-8")
    ctx_clean = ASTContext.from_file(path=clean_file)
    assert ctx_clean is not None
    assert rule.check_ast(context=ctx_clean) == []
