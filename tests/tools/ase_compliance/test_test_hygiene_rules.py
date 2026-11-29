"""Unit tests for CDE-TST-004, CDE-TST-006, and CDE-TST-012 test hygiene rules."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.tests.test_hygiene import (
    IntegrationTestDocstringRule,
    ScriptTestSeparationRule,
    UnitTestTargetImportRule,
)
from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ctx(*, code: str, file_path: str) -> ASTContext:
    """Build an ASTContext for hygiene rule testing."""
    path = Path(file_path)
    fctx = FileContext(file_path=path, content=code, lines=code.splitlines())
    return ASTContext(file_context=fctx, tree=ast.parse(code, filename=file_path))


def test_unit_test_target_import_rule() -> None:
    """Unit tests must import from target source packages."""
    rule = UnitTestTargetImportRule()
    assert rule.applies_to(file_path=Path("tests/functional/unit/pacframework/test_geo.py"))
    assert not rule.applies_to(file_path=Path("tests/functional/integration/test_flow.py"))

    bad = _make_ctx(code="def test_x():\n    assert True\n", file_path="tests/functional/unit/pacframework/test_geo.py")
    assert len(rule.check_ast(context=bad)) == 1

    good = _make_ctx(
        code="from pacframework.core.navigation.geometry import Point\ndef test_x():\n    assert Point(x=1, y=2)\n",
        file_path="tests/functional/unit/pacframework/test_geo.py",
    )
    assert rule.check_ast(context=good) == []


def test_integration_test_docstring_rule() -> None:
    """Integration test functions must have non-empty docstrings."""
    rule = IntegrationTestDocstringRule()
    assert rule.applies_to(file_path=Path("tests/functional/integration/pacframework/test_flow.py"))

    bad = _make_ctx(
        code="def test_flow():\n    assert True\n",
        file_path="tests/functional/integration/pacframework/test_flow.py",
    )
    assert len(rule.check_ast(context=bad)) == 1

    good = _make_ctx(
        code='def test_flow():\n    """Verify flow."""\n    assert True\n',
        file_path="tests/functional/integration/pacframework/test_flow.py",
    )
    assert rule.check_ast(context=good) == []


def test_script_test_separation_rule() -> None:
    """Functional tests must not import scripts or tools packages."""
    rule = ScriptTestSeparationRule()
    bad = _make_ctx(
        code="from tools.ase_compliance import engine\n",
        file_path="tests/functional/unit/tools/test_engine.py",
    )
    assert len(rule.check_ast(context=bad)) == 1

    good = _make_ctx(
        code="from pacframework.core.engine import game_config\n",
        file_path="tests/functional/unit/pacframework/test_cfg.py",
    )
    assert rule.check_ast(context=good) == []
