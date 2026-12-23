"""Built-in compliance rules for test suites and testing standards (CDE-TST-014)."""

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class AncestryArithmeticRule(ASTFileRule):
    """Enforces importing REPO_ROOT / SUPPORT_RESOURCES_DIR instead of __file__ arithmetic (CDE-TST-014)."""

    metadata = RuleMetadata(
        id="CDE-TST-014",
        title="Central Test Path Constants Enforcement",
        description=(
            "Test modules must import REPO_ROOT or SUPPORT_RESOURCES_DIR instead of using __file__ ancestry arithmetic."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-014-C-01",
                description="Zero __file__.parents[N] or chained .parent.parent arithmetic in test files.",
                check_type="Static",
                reference="TestAncestryArithmeticRule",
            )
        ],
        rationale="Ancestry arithmetic is fragile and breaks when tests are moved or executed from different workdirs.",
        bad_example="ROOT = Path(__file__).resolve().parents[2]",
        good_example="from tests.support.paths import REPO_ROOT",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python test files in tests/ (excluding paths.py itself)."""
        path_str = file_path.as_posix()
        if "tests/support/paths.py" in path_str:
            return False
        return file_path.suffix == ".py" and ("/tests/" in path_str or path_str.startswith("tests/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Detect __file__ based ancestry arithmetic."""
        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            is_parents_index = (
                isinstance(node, ast.Subscript)
                and isinstance(node.value, ast.Attribute)
                and node.value.attr == "parents"
            )
            is_chained_parent = (
                isinstance(node, ast.Attribute)
                and node.attr == "parent"
                and isinstance(node.value, ast.Attribute)
                and node.value.attr == "parent"
            )
            if not (is_parents_index or is_chained_parent):
                continue

            if any(isinstance(child, ast.Name) and child.id == "__file__" for child in ast.walk(node)):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=(
                            "File ancestry arithmetic (__file__.parents[N] or chained .parent) detected in test file."
                        ),
                        severity=self.metadata.default_severity,
                        suggestion="Import REPO_ROOT or SUPPORT_RESOURCES_DIR from 'tests/support/paths.py' instead.",
                    )
                )

        return violations
