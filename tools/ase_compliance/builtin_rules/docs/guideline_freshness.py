"""Rule DOC-GDL-001: Verify generated guideline documentation freshness."""

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.reporter import DiagnosticReporter
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)

REGEN_COMMAND = (
    "poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories"
)


class GuidelineFreshnessRule(ProjectRule):
    """Enforces that generated guideline docs under docs/engineering/guidelines/ match active rules (DOC-GDL-001)."""

    metadata = RuleMetadata(
        id="DOC-GDL-001",
        title="Generated Guidelines Freshness",
        description=(
            "Generated markdown files in docs/engineering/guidelines/ must stay synchronized with "
            "ase_compliance docs output."
        ),
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-GDL-001-C-01",
                description="Every active compliance rule category has a generated guideline markdown file.",
                check_type="Static",
                reference="GuidelineFreshnessRule",
            ),
            CheckItem(
                id="DOC-GDL-001-C-02",
                description="Each generated guideline markdown file matches rendered ase_compliance docs output.",
                check_type="Static",
                reference="GuidelineFreshnessRule",
            ),
            CheckItem(
                id="DOC-GDL-001-C-03",
                description="No orphaned category guideline markdown files exist without an active rule category.",
                check_type="Static",
                reference="GuidelineFreshnessRule",
            ),
        ],
        rationale=(
            "Stale generated guidelines hide newly added or renamed compliance rules from developers and AI agents."
        ),
        bad_example="Adding a new compliance rule without regenerating docs/engineering/guidelines/*.md.",
        good_example=f"Running `{REGEN_COMMAND}` after adding or modifying compliance rules.",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Compare rendered category guideline docs in memory against files on disk."""
        if not context.active_rules:
            return []

        guidelines_dir = context.workspace_root / "docs" / "engineering" / "guidelines"
        if not guidelines_dir.exists() and not guidelines_dir.parent.exists():
            return []

        expected_files = DiagnosticReporter.render_category_guidelines(rules=context.active_rules)
        violations: list[Violation] = []
        suggestion = f"Run '{REGEN_COMMAND}' to synchronize generated guidelines."

        for filename, expected_content in sorted(expected_files.items()):
            target_path = guidelines_dir / filename
            if not target_path.exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=target_path,
                        line=1,
                        column=1,
                        message=(
                            f"[DOC-GDL-001-C-01] Generated guideline file "
                            f"'docs/engineering/guidelines/{filename}' is missing."
                        ),
                        severity=self.metadata.default_severity,
                        suggestion=suggestion,
                    )
                )
                continue

            actual_content = target_path.read_text(encoding="utf-8").replace("\r\n", "\n")
            if actual_content != expected_content:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=target_path,
                        line=1,
                        column=1,
                        message=(
                            f"[DOC-GDL-001-C-02] Generated guideline file "
                            f"'docs/engineering/guidelines/{filename}' is out of date with registered compliance rules."
                        ),
                        severity=self.metadata.default_severity,
                        suggestion=suggestion,
                    )
                )

        if guidelines_dir.exists():
            for existing_file in sorted(guidelines_dir.glob("*.md")):
                if existing_file.name == "README.md":
                    continue
                if existing_file.name not in expected_files:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=existing_file,
                            line=1,
                            column=1,
                            message=(
                                f"[DOC-GDL-001-C-03] Stale/orphaned guideline file "
                                f"'docs/engineering/guidelines/{existing_file.name}' has no matching "
                                "active rule category."
                            ),
                            severity=self.metadata.default_severity,
                            suggestion=f"Remove orphaned file or re-run '{REGEN_COMMAND}'.",
                        )
                    )

        return violations
