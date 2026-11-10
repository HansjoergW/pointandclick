"""Unit tests for markdown/task builtin rules."""

from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.markdown_rules import MarkdownSvgProhibitionRule
from tools.ase_compliance.builtin_rules.docs.task_rules import TaskWorkflowIntegrityRule
from tools.ase_compliance.core.context import FileContext


def test_markdown_svg_rule():
    content = "```xml\n<svg>\n</svg>\n```"
    fctx = FileContext(file_path=Path("docs/test.md"), content=content, lines=content.splitlines())
    rule = MarkdownSvgProhibitionRule()
    violations = rule.check_text(context=fctx)
    assert len(violations) >= 1
    assert "[DOC-GEN-001-C-01]" in violations[0].message


def test_task_workflow_rule():
    content = "## Broken Template"
    fctx = FileContext(
        file_path=Path("docs/engineering/tasks/task_template.md"), content=content, lines=content.splitlines()
    )
    rule = TaskWorkflowIntegrityRule()
    violations = rule.check_text(context=fctx)
    assert len(violations) >= 1
    assert "[DOC-TSK-001-C-02]" in violations[0].message
