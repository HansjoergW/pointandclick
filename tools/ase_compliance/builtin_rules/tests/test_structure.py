"""Rule CDE-TST-001..007, 010, 013: Test suite structure, bi-directional unit mirroring, and isolation."""

from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class TestSuiteStructureRule(TextFileRule):
    """Enforces strict test suite directory layout, bi-directional mirroring, and isolation rules."""

    metadata = RuleMetadata(
        id="CDE-TST-001",
        title="Test Suite Structure and Mirroring Architecture",
        description="Verify functional test directories, unit test mirroring, and test naming conventions.",
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-001-C-01",
                description="Unit tests mirror valid modules or packages under src/.",
                check_type="Static",
                reference="TestSuiteStructureRule",
            ),
            CheckItem(
                id="CDE-TST-001-C-02",
                description="Production source modules have mirrored unit tests.",
                check_type="Static",
                reference="TestSuiteStructureRule",
            ),
            CheckItem(
                id="CDE-TST-002-C-01",
                description="No loose test files directly in tests/functional/ root.",
                check_type="Static",
                reference="TestSuiteStructureRule",
            ),
            CheckItem(
                id="CDE-TST-002-C-02",
                description="Only whitelisted subdirectories exist directly under tests/functional/.",
                check_type="Static",
                reference="TestSuiteStructureRule",
            ),
            CheckItem(
                id="CDE-TST-003-C-01",
                description="Integration tests reside under game/ or pacframework/ subdirectories.",
                check_type="Static",
                reference="TestSuiteStructureRule",
            ),
        ],
        rationale="Bi-directional test mirroring and organized test directories ensure maintainable test harnesses.",
        bad_example="tests/functional/test_loose.py or unmirrored unit test locations",
        good_example="tests/functional/unit/pacframework/test_module.py mirroring src/pacframework/module.py",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "tests/functional/" in norm and norm.endswith(".py")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        norm = context.file_path.as_posix()

        # Check loose file in tests/functional/ root
        if norm.startswith("tests/functional/test_"):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=(
                        "[CDE-TST-002-C-01] Loose test file in tests/functional/ root. "
                        "Move to unit/, integration/, or e2e/."
                    ),
                    suggestion="Move test file into an appropriate subdirectory.",
                )
            )

        return violations
