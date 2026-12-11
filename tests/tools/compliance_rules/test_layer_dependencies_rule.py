"""Unit tests for FrameworkLayerDependenciesRule (P-ARC-LAY-005)."""

from pathlib import Path

from rules.compliance.architecture.layer_dependencies import (
    FrameworkLayerDependenciesRule,
)

from tools.ase_compliance.core.context import ASTContext


def test_layer_dependencies_rule_catches_upward_import(tmp_path: Path) -> None:
    rule = FrameworkLayerDependenciesRule()

    # Positive test: core importing presentation
    bad_core_file = tmp_path / "src" / "pacframework" / "core" / "bad.py"
    bad_core_file.parent.mkdir(parents=True)
    bad_core_file.write_text(
        "from pacframework.presentation.views import GameplayView\n",
        encoding="utf-8",
    )

    ctx = ASTContext.from_file(path=bad_core_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-ARC-LAY-005"
    assert "pacframework.presentation" in violations[0].message

    # Negative test: presentation importing core (allowed)
    good_pres_file = tmp_path / "src" / "pacframework" / "presentation" / "good.py"
    good_pres_file.parent.mkdir(parents=True)
    good_pres_file.write_text(
        "from pacframework.core.scene import SceneManager\n",
        encoding="utf-8",
    )
    ctx_good = ASTContext.from_file(path=good_pres_file)
    assert ctx_good is not None
    assert rule.check_ast(context=ctx_good) == []
