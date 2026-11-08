"""Unit tests for built-in doc rules (DOC-GEN-001, DOC-TSK-001)."""

from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.doc_rules import (
    LanguagePolicyRule,
    TaskWorkflowRule,
)
from tools.ase_compliance.core.context import FileContext


def test_language_policy_rule() -> None:
    rule = LanguagePolicyRule()
    assert rule.applies_to(file_path=Path("docs/engineering/guide.md"))
    assert not rule.applies_to(file_path=Path("docs/domain/glossary.md"))
    assert not rule.applies_to(file_path=Path("docs/engineering/tasks/archive/TASK-001.md"))

    bad_text = "Dieser Task wurde erstellt für das Feature und muss getestet werden."
    bad_ctx = FileContext(file_path=Path("docs/task.md"), content=bad_text, lines=bad_text.splitlines())
    violations = rule.check_text(context=bad_ctx)
    assert len(violations) >= 1
    assert violations[0].rule_id == "DOC-GEN-001"

    good_text = "This task was created for the feature and must be tested."
    good_ctx = FileContext(file_path=Path("docs/task.md"), content=good_text, lines=good_text.splitlines())
    assert not rule.check_text(context=good_ctx)


def test_task_workflow_rule() -> None:
    rule = TaskWorkflowRule()
    assert rule.applies_to(file_path=Path("docs/engineering/tasks/active/TASK-100-test.md"))
    assert not rule.applies_to(file_path=Path("docs/engineering/tasks/task_template.md"))

    bad_text = "# Task without sections"
    bad_ctx = FileContext(
        file_path=Path("docs/engineering/tasks/active/TASK-100.md"), content=bad_text, lines=bad_text.splitlines()
    )
    violations = rule.check_text(context=bad_ctx)
    assert len(violations) == 3
    assert violations[0].rule_id == "DOC-TSK-001"

    good_text = "# TASK-100\n## I. WHAT\n## II. HOW\n## III. QA"
    good_ctx = FileContext(
        file_path=Path("docs/engineering/tasks/active/TASK-100.md"), content=good_text, lines=good_text.splitlines()
    )
    assert not rule.check_text(context=good_ctx)
