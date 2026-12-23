"""Rule CDE-PYT-004: Python packaging and dependency hygiene."""

from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class PackagingHygieneRule(TextFileRule):
    """Enforces pyproject.toml packaging and reproducible lock file hygiene (CDE-PYT-004)."""

    metadata = RuleMetadata(
        id="CDE-PYT-004",
        title="Python Packaging and Dependency Hygiene",
        description="Verify pyproject.toml, poetry.lock presence, and absence of legacy requirements.txt.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-004-C-01",
                description="pyproject.toml contains valid [tool.poetry] or [project] section.",
                check_type="Static",
                reference="PackagingHygieneRule",
            ),
            CheckItem(
                id="CDE-PYT-004-C-02",
                description="poetry.lock exists in repository root for reproducible builds.",
                check_type="Static",
                reference="PackagingHygieneRule",
            ),
            CheckItem(
                id="CDE-PYT-004-C-03",
                description="requirements.txt is absent from repository root.",
                check_type="Static",
                reference="PackagingHygieneRule",
            ),
        ],
        rationale="Standardizing on Poetry avoids fragmented dependency specifications and non-deterministic builds.",
        bad_example="requirements.txt in root without lock file",
        good_example="pyproject.toml with poetry.lock",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return norm in ("pyproject.toml", "poetry.lock", "requirements.txt")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        norm = context.file_path.as_posix()

        if norm == "pyproject.toml":
            if "[tool.poetry]" not in context.content and "[project]" not in context.content:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message=(
                            "[CDE-PYT-004-C-01] pyproject.toml lacks valid packaging section "
                            "([tool.poetry] or [project])."
                        ),
                        suggestion="Add [tool.poetry] or [project] configuration.",
                    )
                )
            # Check requirements.txt absence
            root = context.file_path.parent
            if (root / "requirements.txt").exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=Path("requirements.txt"),
                        line=1,
                        column=1,
                        message="[CDE-PYT-004-C-03] Legacy requirements.txt found in repository root.",
                        suggestion="Remove requirements.txt and use pyproject.toml / poetry.lock exclusively.",
                    )
                )
            if not (root / "poetry.lock").exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message="[CDE-PYT-004-C-02] poetry.lock is missing in repository root.",
                        suggestion="Run poetry lock to generate a lock file.",
                    )
                )

        return violations
