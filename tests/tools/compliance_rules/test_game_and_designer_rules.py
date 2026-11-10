"""Unit tests for WP5 game and designer rules."""

import ast
from pathlib import Path

from rules.compliance.game.game_and_designer_rules import GameArchitectureRule
from tools.ase_compliance.core.context import ASTContext, FileContext


def test_game_architecture_detects_mutation_in_on_draw():
    code = (
        "class MyView:\n"
        "    def on_draw(self):\n"
        "        self.count += 1\n"
    )
    tree = ast.parse(code)
    fctx = FileContext(file_path=Path("src/pacframework/presentation/view.py"), content=code, lines=code.splitlines())
    actx = ASTContext(file_context=fctx, tree=tree)

    rule = GameArchitectureRule()
    violations = rule.check_ast(context=actx)
    assert len(violations) >= 1
    assert "[ARC-GAM-001-C-01]" in violations[0].message
