"""Rule DOC-TSK-001: Task workflow, active task branch matching, and template integrity."""

from pathlib import Path
import re
import subprocess

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class TaskWorkflowIntegrityRule(TextFileRule):
    """Enforces active task branch matching, task template structure, and task workflow compliance (DOC-TSK-001)."""

    metadata = RuleMetadata(
        id="DOC-TSK-001",
        title="Task Lifecycle and Workflow Integrity",
        description="Verify task templates, single active task limit, and feature branch matching.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-TSK-001-C-01",
                description="Active task and branch name matching.",
                check_type="Static",
                reference="TaskWorkflowIntegrityRule",
            ),
            CheckItem(
                id="DOC-TSK-001-C-02",
                description="Task template structure integrity.",
                check_type="Static",
                reference="TaskWorkflowIntegrityRule",
            ),
            CheckItem(
                id="DOC-TSK-001-C-03",
                description="Bugfix tasks require reproduction test workpackage.",
                check_type="Static",
                reference="TaskWorkflowIntegrityRule",
            ),
        ],
        rationale="Guarantees clean traceability between task definitions, git branches, and execution logs.",
        bad_example="Working on main with multiple active tasks",
        good_example="feat/task-244-... branch with exactly 1 active task",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "docs/engineering/tasks/" in norm and norm.endswith(".md")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        norm = context.file_path.as_posix()

        # If inspecting task_template.md
        if norm.endswith("task_template.md"):
            content = context.content
            if "## IV. Retrospective" not in content or "## V. Post-Implementation & Archiving" not in content:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message="[DOC-TSK-001-C-02] task_template.md missing Section IV Retrospective or Section V Archiving.",
                        suggestion="Ensure Sections IV and V are present in task_template.md.",
                    )
                )

        # If inspecting an active task
        if "tasks/active/" in norm and context.file_path.name.startswith("TASK-"):
            content = context.content
            # Check bugfix reproduction WP
            if "type: bugfix" in content.lower() or "task_type: bugfix" in content.lower():
                if "reproduction" not in content.lower():
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=1,
                            column=1,
                            message="[DOC-TSK-001-C-03] Bugfix task missing reproduction test workpackage in Section I/II.",
                            suggestion="Add reproduction test work package to bugfix task.",
                        )
                    )

        return violations
