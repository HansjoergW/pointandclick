"""Unit tests for DOC-GEN-002 and CDE-TST-008 built-in rules."""

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.frontmatter import MarkdownFrontmatterRule
from tools.ase_compliance.builtin_rules.tests.test_assertion_rules import AssertionAndPluginLocationRule
from tools.ase_compliance.core.context import ASTContext, FileContext


def test_frontmatter_rule_clean_passes() -> None:
    rule = MarkdownFrontmatterRule()
    content = """---
id: DOC-001
title: Sample Architecture
type: architecture
status: active
---
# Sample Architecture
"""
    context = FileContext(file_path=Path("docs/architecture/sample.md"), content=content, lines=content.splitlines())
    assert not rule.check_text(context=context)


def test_frontmatter_rule_detects_missing_fields() -> None:
    rule = MarkdownFrontmatterRule()
    content = """---
title: Sample Architecture
---
# Sample Architecture
"""
    context = FileContext(file_path=Path("docs/architecture/sample.md"), content=content, lines=content.splitlines())
    violations = rule.check_text(context=context)
    assert len(violations) >= 2


def test_frontmatter_rule_detects_invalid_task_type() -> None:
    rule = MarkdownFrontmatterRule()
    content = """---
id: TASK-001
title: Sample Task
type: task
status: planned
task_type: INVALID_TYPE
---
# Sample Task
"""
    context = FileContext(
        file_path=Path("docs/engineering/tasks/active/sample.md"), content=content, lines=content.splitlines()
    )
    violations = rule.check_text(context=context)
    assert any("Invalid task_type" in v.message for v in violations)


def test_frontmatter_rule_accepts_general_task_type() -> None:
    rule = MarkdownFrontmatterRule()
    content = """---
id: TASK-002
title: General Chore
type: task
status: planned
task_type: GENERAL
---
# General Chore
"""
    context = FileContext(
        file_path=Path("docs/engineering/tasks/planned/TASK-002-general.md"),
        content=content,
        lines=content.splitlines(),
    )
    assert not rule.check_text(context=context)


def test_compound_assertion_detected() -> None:
    rule = AssertionAndPluginLocationRule()
    snippet = "def test_foo():\n    assert a and b\n"
    tree = ast.parse(snippet)
    file_ctx = FileContext(file_path=Path("tests/functional/test_foo.py"), content=snippet, lines=snippet.splitlines())
    context = ASTContext(file_context=file_ctx, tree=tree)
    violations = rule.check_ast(context=context)
    assert len(violations) == 1
    assert "Compound 'assert ... and ...' detected" in violations[0].message


def test_pytest_plugins_in_nested_conftest_detected() -> None:
    rule = AssertionAndPluginLocationRule()
    snippet = "pytest_plugins = ['tests.fixtures']\n"
    tree = ast.parse(snippet)
    file_ctx = FileContext(file_path=Path("tests/functional/conftest.py"), content=snippet, lines=snippet.splitlines())
    context = ASTContext(file_context=file_ctx, tree=tree)
    violations = rule.check_ast(context=context)
    assert len(violations) == 1
    assert "Defining 'pytest_plugins' in non-root conftests is forbidden" in violations[0].message
