"""Unit tests for WP4 architecture rules."""

import ast
from pathlib import Path

from rules.compliance.architecture.event_driven import EventDrivenArchitectureRule
from rules.compliance.architecture.framework_cleanliness import FrameworkCleanlinessRule
from rules.compliance.architecture.submodule_encapsulation import SubmoduleEncapsulationRule

from tools.ase_compliance.core.context import ASTContext, FileContext


def test_framework_cleanliness_rule():
    code = "from demo_game.src.game import something\n"
    tree = ast.parse(code)
    fctx = FileContext(file_path=Path("src/pacframework/test.py"), content=code, lines=code.splitlines())
    actx = ASTContext(file_context=fctx, tree=tree)

    rule = FrameworkCleanlinessRule()
    violations = rule.check_ast(context=actx)
    assert len(violations) >= 1
    assert "[P-ARC-LAY-001-C-01]" in violations[0].message


def test_submodule_encapsulation_rule():
    content = "from pacframework.core.scene._private import secret"
    fctx = FileContext(file_path=Path("src/pacframework/test.py"), content=content, lines=content.splitlines())

    rule = SubmoduleEncapsulationRule()
    violations = rule.check_text(context=fctx)
    assert len(violations) >= 1
    assert "[P-ARC-LAY-013-C-01]" in violations[0].message


def test_event_driven_architecture_rule():
    code = "class Scene:\n    def on_draw(self):\n        pass\n"
    tree = ast.parse(code)
    fctx = FileContext(file_path=Path("src/pacframework/core/scene.py"), content=code, lines=code.splitlines())
    actx = ASTContext(file_context=fctx, tree=tree)

    rule = EventDrivenArchitectureRule()
    violations = rule.check_ast(context=actx)
    assert len(violations) >= 1
    assert "[P-ARC-LAY-009-C-01]" in violations[0].message
