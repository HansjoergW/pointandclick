"""General built-in rules for module size policies (CDE-PYT-018 and CDE-TST-011)."""

from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class SourceModuleSizeRule(TextFileRule):
    """Rule enforcing source module line ceiling (CDE-PYT-018)."""

    metadata = RuleMetadata(
        id="CDE-PYT-018",
        title="Source Module Size Limits and Proactive Decomposition",
        description="Source modules under src/ must strictly remain <= 400 lines.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-018-C-01",
                description="Source modules <= 400 lines of code.",
                check_type="Static",
                reference="SourceModuleSizeRule",
            )
        ],
        rationale="Monolithic files increase cognitive load, create merge conflicts, and exceed agent token windows.",
        bad_example="# Monolithic file with > 400 lines",
        good_example="# Decomposed into submodules, handlers, or coordinators",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Check line count against max_lines threshold."""
        max_lines = self.config.get("max_lines", 400)
        line_count = len(context.lines)
        if line_count > max_lines:
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=max_lines + 1,
                    column=1,
                    message=f"File length ({line_count} lines) exceeds ceiling of {max_lines} lines.",
                    severity=self.metadata.default_severity,
                    suggestion="Decompose into submodules, handlers, builders, or helper packages.",
                )
            ]
        return []


class TestSuiteModuleSizeRule(TextFileRule):
    """Rule enforcing test module line ceiling (CDE-TST-011)."""

    __test__ = False  # Prevent pytest from attempting to collect this rule class as a test suite

    metadata = RuleMetadata(
        id="CDE-TST-011",
        title="Test File Maximum Length Limit",
        description="Test modules under tests/ must strictly remain <= 400 lines.",
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-011-C-01",
                description="Test modules <= 400 lines of code.",
                check_type="Static",
                reference="TestSuiteModuleSizeRule",
            )
        ],
        rationale="Large test files make diagnosing assertion failures harder and exceed token limits.",
        bad_example="# Monolithic test file with > 400 lines",
        good_example="# Decomposed into separate test scenarios or helper fixtures",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python test files under tests/ or demo_game/tests/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        is_test_dir = (
            "/tests/" in path_str
            or path_str.startswith("tests/")
            or "/demo_game/tests/" in path_str
            or path_str.startswith("demo_game/tests/")
        )
        return file_path.suffix == ".py" and is_test_dir

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Check test file line count against max_lines threshold."""
        max_lines = self.config.get("max_lines", 400)
        line_count = len(context.lines)
        if line_count > max_lines:
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=max_lines + 1,
                    column=1,
                    message=f"Test file length ({line_count} lines) exceeds ceiling of {max_lines} lines.",
                    severity=self.metadata.default_severity,
                    suggestion="Decompose into dedicated scenario test files or extract reusable fixtures.",
                )
            ]
        return []
