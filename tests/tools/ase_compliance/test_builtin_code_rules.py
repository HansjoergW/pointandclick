"""Unit tests for built-in code rules (CDE-PYT-001, CDE-PYT-005, CDE-PYT-006, CDE-PYT-008, CDE-PYT-010, CDE-PYT-015)."""

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.code.keyword_only import KeywordOnlyCallsRule
from tools.ase_compliance.builtin_rules.code.python_rules import (
    LoggingEnforcementRule,
    PathlibEnforcementRule,
    ProhibitDynamicImportsRule,
    ProhibitHasattrRule,
    ProhibitRuntimeMutationRule,
)
from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ast_context(content: str, file_path: str = "src/pacframework/test_mod.py") -> ASTContext:
    f_path = Path(file_path)
    file_ctx = FileContext(file_path=f_path, content=content, lines=content.splitlines())
    tree = ast.parse(content, filename=file_path)
    return ASTContext(file_context=file_ctx, tree=tree)


def test_logging_enforcement_rule() -> None:
    rule = LoggingEnforcementRule()
    assert rule.applies_to(file_path=Path("src/pacframework/module.py"))
    assert not rule.applies_to(file_path=Path("src/pacframework/cli/main.py"))

    bad_ctx = _make_ast_context("print('hello world')")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-PYT-006"

    good_ctx = _make_ast_context("logger.info('hello world')")
    assert not rule.check_ast(context=good_ctx)


def test_prohibit_hasattr_rule() -> None:
    rule = ProhibitHasattrRule()
    bad_ctx = _make_ast_context("if hasattr(obj, 'prop'): pass")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-PYT-008"

    # Whitelisted dunder check
    good_ctx = _make_ast_context("if hasattr(cls, '__iter__'): pass")
    assert not rule.check_ast(context=good_ctx)


def test_prohibit_runtime_mutation_rule() -> None:
    rule = ProhibitRuntimeMutationRule()
    bad_ctx = _make_ast_context("object.__setattr__(event, 'timestamp', 100)")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-PYT-010"

    good_ctx = _make_ast_context("event = dataclasses.replace(event, timestamp=100)")
    assert not rule.check_ast(context=good_ctx)


def test_prohibit_dynamic_imports_rule() -> None:
    rule = ProhibitDynamicImportsRule()
    bad_ctx1 = _make_ast_context("import importlib")
    assert len(rule.check_ast(context=bad_ctx1)) == 1

    bad_ctx2 = _make_ast_context("from importlib import import_module")
    assert len(rule.check_ast(context=bad_ctx2)) == 1

    bad_ctx3 = _make_ast_context("__import__('math')")
    assert len(rule.check_ast(context=bad_ctx3)) == 1

    good_ctx = _make_ast_context("import math\nfrom pathlib import Path")
    assert not rule.check_ast(context=good_ctx)


def test_pathlib_enforcement_rule() -> None:
    rule = PathlibEnforcementRule()
    bad_ctx = _make_ast_context("with open('file.txt', 'r') as f: pass")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-PYT-005"

    good_ctx = _make_ast_context("content = Path('file.txt').read_text()")
    assert not rule.check_ast(context=good_ctx)


def test_keyword_only_calls_rule() -> None:
    rule = KeywordOnlyCallsRule()
    bad_ctx = _make_ast_context("custom_function(1, 2)")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-PYT-001"

    # Whitelisted built-in len()
    good_ctx1 = _make_ast_context("len(my_list)")
    assert not rule.check_ast(context=good_ctx1)

    # Keyword call
    good_ctx2 = _make_ast_context("custom_function(x=1, y=2)")
    assert not rule.check_ast(context=good_ctx2)
