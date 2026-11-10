"""Unit tests for LegacyShimsAndUntypedHandlersRule (CDE-PYT-009)."""

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.code.shims import LegacyShimsAndUntypedHandlersRule
from tools.ase_compliance.core.context import ASTContext, FileContext


def test_shims_rule_detects_alias_and_hasattr():
    code = (
        "class Old:\n"
        "    pass\n"
        "New = Old\n"
        "def foo(x):\n"
        "    return hasattr(x, 'bar')\n"
    )
    tree = ast.parse(code, filename="src/pacframework/test.py")
    file_ctx = FileContext(
        file_path=Path("src/pacframework/test.py"),
        content=code,
        lines=code.splitlines(),
    )
    ctx = ASTContext(file_context=file_ctx, tree=tree)

    rule = LegacyShimsAndUntypedHandlersRule()
    violations = rule.check_ast(context=ctx)

    messages = [v.message for v in violations]
    assert any("[CDE-PYT-009-C-01]" in m for m in messages)
    assert any("[CDE-PYT-009-C-02]" in m for m in messages)


def test_shims_rule_detects_untyped_context():
    code = (
        "from typing import Any\n"
        "class GameContext:\n"
        "    @property\n"
        "    def event_bus(self) -> Any:\n"
        "        pass\n"
        "def handle(context: Any):\n"
        "    pass\n"
    )
    tree = ast.parse(code, filename="src/pacframework/test.py")
    file_ctx = FileContext(
        file_path=Path("src/pacframework/test.py"),
        content=code,
        lines=code.splitlines(),
    )
    ctx = ASTContext(file_context=file_ctx, tree=tree)

    rule = LegacyShimsAndUntypedHandlersRule()
    violations = rule.check_ast(context=ctx)

    messages = [v.message for v in violations]
    assert any("[CDE-PYT-009-C-03]" in m for m in messages)
