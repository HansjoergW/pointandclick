"""Unit tests for docstring and markdown/task builtin rules."""

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.code.docstrings import (
    DocstringExceptionDocumentationRule,
    GoogleDocstringCompletenessRule,
)
from tools.ase_compliance.builtin_rules.docs.markdown_rules import MarkdownSvgProhibitionRule
from tools.ase_compliance.builtin_rules.docs.task_rules import TaskWorkflowIntegrityRule
from tools.ase_compliance.core.context import ASTContext, FileContext


def test_google_docstrings_rule():
    code = (
        "def missing_doc(a: int) -> int:\n"
        "    return a\n"
    )
    tree = ast.parse(code)
    fctx = FileContext(file_path=Path("src/pacframework/test.py"), content=code, lines=code.splitlines())
    actx = ASTContext(file_context=fctx, tree=tree)

    rule = GoogleDocstringCompletenessRule()
    violations = rule.check_ast(context=actx)
    assert len(violations) >= 1
    assert "[CDE-PYT-016-C-01]" in violations[0].message


def test_docstring_exceptions_rule():
    code = (
        "def raises_val():\n"
        "    \"\"\"Summary.\"\"\"\n"
        "    raise ValueError('fail')\n"
    )
    tree = ast.parse(code)
    fctx = FileContext(file_path=Path("src/pacframework/test.py"), content=code, lines=code.splitlines())
    actx = ASTContext(file_context=fctx, tree=tree)

    rule = DocstringExceptionDocumentationRule()
    violations = rule.check_ast(context=actx)
    assert len(violations) >= 1
    assert "[CDE-PYT-010-C-01]" in violations[0].message


def test_markdown_svg_rule():
    content = "```xml\n<svg>\n</svg>\n```"
    fctx = FileContext(file_path=Path("docs/test.md"), content=content, lines=content.splitlines())
    rule = MarkdownSvgProhibitionRule()
    violations = rule.check_text(context=fctx)
    assert len(violations) >= 1
    assert "[DOC-GEN-001-C-01]" in violations[0].message


def test_task_workflow_rule():
    content = "## Broken Template"
    fctx = FileContext(file_path=Path("docs/engineering/tasks/task_template.md"), content=content, lines=content.splitlines())
    rule = TaskWorkflowIntegrityRule()
    violations = rule.check_text(context=fctx)
    assert len(violations) >= 1
    assert "[DOC-TSK-001-C-02]" in violations[0].message
