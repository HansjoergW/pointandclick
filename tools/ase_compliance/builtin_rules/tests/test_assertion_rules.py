"""Rule: General test suite integrity (CDE-TST-008, CDE-TST-015)."""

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


class AssertionAndPluginLocationRule(ASTFileRule):
    """Enforces atomic assertions and pytest plugin locations in tests/:
    - CDE-TST-008: Prohibits composite 'assert a and b' statements.
    - CDE-TST-015: Prohibits 'pytest_plugins' assignments outside root conftest.py.
    """

    metadata = RuleMetadata(
        id="CDE-TST-008",
        title="Atomic Pytest Assertions and Plugin Hygiene",
        description="Enforces atomic assertions (no composite 'and' in asserts) and root conftest exclusivity for pytest_plugins.",
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-008-C-02",
                description="Test functions use atomic assertions rather than compound 'and' expressions.",
                check_type="Static",
                reference="TestAssertionAndPluginRule",
            ),
            CheckItem(
                id="CDE-TST-015-C-01",
                description="pytest_plugins is defined strictly in root tests/conftest.py.",
                check_type="Static",
                reference="TestAssertionAndPluginRule",
            ),
        ],
        rationale="Guarantees clear, precise failure reporting when an assertion fails.",
        bad_example="assert condition_a and condition_b",
        good_example="assert condition_a\nassert condition_b",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python files under tests/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and ("tests/" in path_str or path_str.startswith("tests/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect test files for compound asserts and non-root pytest_plugins."""
        violations: list[Violation] = []
        path_str = context.file_path.as_posix()
        is_root_conftest = path_str.endswith("tests/conftest.py") and (
            "functional" not in path_str and "compliance" not in path_str
        )

        for node in ast.walk(context.tree):
            # 1. CDE-TST-008: Compound assertions
            if isinstance(node, ast.Assert):
                if isinstance(node.test, ast.BoolOp) and isinstance(node.test.op, ast.And):
                    violations.append(
                        Violation(
                            rule_id="CDE-TST-008",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message="Compound 'assert ... and ...' detected. Split into atomic assertions.",
                            severity=Severity.ERROR,
                            suggestion="Split into separate sequential assert statements.",
                        )
                    )

            # 2. CDE-TST-015: pytest_plugins in nested conftest
            if not is_root_conftest and isinstance(node, ast.Assign):
                targets = [t for t in node.targets if isinstance(t, ast.Name) and t.id == "pytest_plugins"]
                if targets:
                    violations.append(
                        Violation(
                            rule_id="CDE-TST-015",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message="Defining 'pytest_plugins' in non-root conftests is forbidden.",
                            severity=Severity.ERROR,
                            suggestion="Move 'pytest_plugins' definition to tests/conftest.py.",
                        )
                    )

        return violations
