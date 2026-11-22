"""Rule DOC-TSK-001: Task workflow, active task branch matching, and template integrity."""

from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    LifecycleStage,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)
from tools.ase_compliance.governance.task.validator import validate_task_content


class TaskWorkflowIntegrityRule(TextFileRule):
    """Enforces active task branch matching, task template structure, and stage-aware task governance (DOC-TSK-001)."""

    metadata = RuleMetadata(
        id="DOC-TSK-001",
        title="Task Lifecycle and Workflow Integrity",
        description=(
            "Verify task templates, single active task limit, feature branch matching, "
            "and type-specific workflow contracts (HRN-TSK-001)."
        ),
        category="docs",
        default_severity=Severity.ERROR,
        stages=(
            LifecycleStage.DRAFT,
            LifecycleStage.READY,
            LifecycleStage.QA,
            LifecycleStage.ARCHIVE,
        ),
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
            CheckItem(
                id="DOC-TSK-001-C-04",
                description="Stage-aware type-specific task workflow contracts (draft/ready).",
                check_type="Static",
                reference="TaskWorkflowIntegrityRule",
            ),
        ],
        rationale="Guarantees clean traceability between task definitions, git branches, specs, and execution logs.",
        bad_example="Working on main with multiple active tasks or missing type-specific workflow sections",
        good_example="feat/task-266 branch with 1 active task passing validator --stage ready",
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
                        message=(
                            "[DOC-TSK-001-C-02] task_template.md missing Section IV Retrospective "
                            "or Section V Archiving."
                        ),
                        suggestion="Ensure Sections IV and V are present in task_template.md.",
                    )
                )
            return violations

        # Historical archive tasks are exempt from type-specific structural checks
        if "tasks/archive/" in norm or not context.file_path.name.startswith("TASK-"):
            return violations

        target_stage: str | None = None
        if context.stage == LifecycleStage.QA:
            if "tasks/planned/" in norm:
                target_stage = "draft"
            elif "tasks/active/" in norm:
                target_stage = "ready"
        else:
            target_stage = context.stage.value

        if target_stage is None:
            return violations

        result = validate_task_content(
            content=context.content,
            task_path=context.file_path,
            stage=target_stage,
            check_qa_stamp=(target_stage == "archive"),
        )
        for issue in result.issues:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=issue.line,
                    column=1,
                    message=f"[DOC-TSK-001-C-04][{issue.code}] {issue.message}",
                    suggestion=f"Align task with task_workflows.md (--stage {target_stage}).",
                )
            )

        return violations
