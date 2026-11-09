"""Unit tests for PySide6 desktop and E2E compliance rules."""

import ast
from pathlib import Path

from rules.compliance.designer.e2e_rules import PySide6E2ETestingRule
from rules.compliance.designer.pyside6_rules import PySide6DesktopGuidelinesRule

from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ast_context(path_str: str, snippet: str) -> ASTContext:
    path = Path(path_str)
    file_ctx = FileContext(file_path=path, content=snippet, lines=snippet.splitlines())
    tree = ast.parse(snippet, filename=str(path))
    return ASTContext(file_context=file_ctx, tree=tree)


def test_pyside6_desktop_rule_clean_passes() -> None:
    rule = PySide6DesktopGuidelinesRule()
    snippet = "signal.connect(lambda val: on_click(value=val))\n"
    context = _make_ast_context("src/pacdesigner/views/foo.py", snippet)
    assert not rule.check_ast(context=context)


def test_pyside6_desktop_rule_detects_positional_lambda() -> None:
    rule = PySide6DesktopGuidelinesRule()
    snippet = "signal.connect(lambda val: on_click(val))\n"
    context = _make_ast_context("src/pacdesigner/views/foo.py", snippet)
    violations = rule.check_ast(context=context)
    assert len(violations) == 1
    assert "positional args" in violations[0].message


def test_pyside6_desktop_rule_detects_callback_lists_in_doc_context() -> None:
    rule = PySide6DesktopGuidelinesRule()
    snippet = "class DocumentContext:\n    def __init__(self):\n        self.change_callbacks = []\n"
    context = _make_ast_context("src/pacdesigner/state/document_context.py", snippet)
    violations = rule.check_ast(context=context)
    assert len(violations) == 1
    assert "manual callback list" in violations[0].message


def test_e2e_rule_clean_passes() -> None:
    rule = PySide6E2ETestingRule()
    snippet = """
@pytest.mark.e2e
@pytest.mark.usecase("UC-01")
def test_workflow(driver):
    driver.step("Launch app")
"""
    context = _make_ast_context("tests/functional/e2e/test_foo.py", snippet)
    assert not rule.check_ast(context=context)


def test_e2e_rule_detects_direct_qtest_and_missing_steps() -> None:
    rule = PySide6E2ETestingRule()
    snippet = """
from PySide6.QtTest import QTest

def test_workflow():
    pass
"""
    context = _make_ast_context("tests/functional/e2e/test_foo.py", snippet)
    violations = rule.check_ast(context=context)
    messages = [v.message for v in violations]
    assert any("Direct import of QTest" in m for m in messages)
    assert any("no driver.step" in m for m in messages)
    assert any("missing @pytest.mark.e2e" in m for m in messages)
