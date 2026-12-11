"""Unit tests for PAC exception hierarchy rule (P-CDE-PYT-002)."""

import ast
from pathlib import Path

from rules.compliance.code.exception_hierarchy import PacExceptionHierarchyRule

from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ast_context(content: str, file_path: str = "src/pacframework/test_mod.py") -> ASTContext:
    f_path = Path(file_path)
    file_ctx = FileContext(file_path=f_path, content=content, lines=content.splitlines())
    tree = ast.parse(content, filename=file_path)
    return ASTContext(file_context=file_ctx, tree=tree)


def test_pac_exception_hierarchy_rule() -> None:
    rule = PacExceptionHierarchyRule()
    assert rule.applies_to(file_path=Path("src/pacframework/core/errors.py"))
    assert not rule.applies_to(file_path=Path("tests/test_something.py"))

    bad_ctx = _make_ast_context("class BadError(Exception): pass")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-CDE-PYT-002"

    good_ctx = _make_ast_context("class GoodError(EngineError): pass")
    assert not rule.check_ast(context=good_ctx)

    # EngineError itself is allowed to inherit from Exception
    root_ctx = _make_ast_context("class EngineError(Exception): pass")
    assert not rule.check_ast(context=root_ctx)
