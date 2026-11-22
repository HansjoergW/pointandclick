"""Unit tests for built-in doc rules (DOC-GEN-001, DOC-TSK-001)."""

from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.doc_rules import (
    LanguagePolicyRule,
    TaskWorkflowRule,
)
from tools.ase_compliance.builtin_rules.docs.task_rules import TaskWorkflowIntegrityRule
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


def test_task_workflow_integrity_rule_stage_gating() -> None:
    rule = TaskWorkflowIntegrityRule()
    # Archive tasks are exempt from new type-specific structural checks
    arch_ctx = FileContext(
        file_path=Path("docs/engineering/tasks/archive/TASK-001-old.md"),
        content="# Legacy archived task",
        lines=["# Legacy archived task"],
    )
    assert not rule.check_text(context=arch_ctx)

    # Planned tasks validate --stage draft
    bad_planned = FileContext(
        file_path=Path("docs/engineering/tasks/planned/TASK-300-bad.md"),
        content="# Missing frontmatter",
        lines=["# Missing frontmatter"],
    )
    planned_violations = rule.check_text(context=bad_planned)
    assert any("TSK-DRAFT-001" in v.message for v in planned_violations)

    # Active tasks validate --stage ready
    incomplete_active = """---
id: TASK-301
title: Bug Task
type: task
status: in_progress
task_type: BUG_FIX
---
## I. WHAT (Definition & Scope)
### 1. Goal
Fix bug.
### 2. Functional & Technical Acceptance Criteria
- [ ] Bug is fixed.
### 3. Architecture & Design Specification (The "Design-Freeze")
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/example.py` | Source | 10 | ~2 | Keep |
## II. HOW (Implementation Log)
## III. QA (Validation & Quality Gate)
## IV. Retrospective & Efficiency Analysis
## V. Post-Implementation & Archiving
"""
    active_ctx = FileContext(
        file_path=Path("docs/engineering/tasks/active/TASK-301-bug.md"),
        content=incomplete_active,
        lines=incomplete_active.splitlines(),
    )
    active_violations = rule.check_text(context=active_ctx)
    assert any("TSK-READY-BUG-001" in v.message for v in active_violations)
    assert any("TSK-READY-BUG-002" in v.message for v in active_violations)
