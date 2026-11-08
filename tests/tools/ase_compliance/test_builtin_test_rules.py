"""Unit tests for built-in test rules (CDE-TST-001, CDE-TST-014)."""

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.tests.test_rules import (
    AncestryArithmeticRule,
    UnitTestPathMirroringRule,
)
from tools.ase_compliance.core.context import ASTContext, FileContext, ProjectContext


def _make_ast_context(content: str, file_path: str = "tests/test_something.py") -> ASTContext:
    f_path = Path(file_path)
    file_ctx = FileContext(file_path=f_path, content=content, lines=content.splitlines())
    tree = ast.parse(content, filename=file_path)
    return ASTContext(file_context=file_ctx, tree=tree)


def test_test_ancestry_arithmetic_rule() -> None:
    rule = AncestryArithmeticRule()
    assert rule.applies_to(file_path=Path("tests/functional/test_view.py"))
    assert not rule.applies_to(file_path=Path("tests/support/paths.py"))

    bad_ctx1 = _make_ast_context("ROOT = Path(__file__).resolve().parents[2]")
    assert len(rule.check_ast(context=bad_ctx1)) == 1

    bad_ctx2 = _make_ast_context("ROOT = Path(__file__).parent.parent")
    assert len(rule.check_ast(context=bad_ctx2)) == 1

    good_ctx = _make_ast_context("from tests.support.paths import REPO_ROOT")
    assert not rule.check_ast(context=good_ctx)


def test_unit_test_path_mirroring_rule(tmp_path: Path) -> None:
    rule = UnitTestPathMirroringRule()
    context = ProjectContext.from_workspace(workspace_root=tmp_path)
    assert not rule.check_project(context=context)
