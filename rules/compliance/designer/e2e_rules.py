"""Rules: PySide6 End-to-End Testing Guidelines (CDE-E2E)."""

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


class PySide6E2ETestingRule(ASTFileRule):
    """Enforces E2E testing discipline under tests/functional/e2e/:
    - CDE-E2E-001: Prohibition of direct QTest imports (must use DesignerAppDriver).
    - CDE-E2E-002: Mandatory step announcements via driver.step(...).
    - CDE-E2E-003: Mandatory @pytest.mark.e2e and @pytest.mark.usecase markers.
    """

    metadata = RuleMetadata(
        id="CDE-E2E-001",
        title="PySide6 End-to-End Testing Guidelines",
        description="E2E test files must not directly import QTest, must announce steps, and must declare traceability markers.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-E2E-001-C-01",
                description="E2E tests do not import or call QTest directly.",
                check_type="Static",
                reference="PySide6E2ETestingRule",
            ),
            CheckItem(
                id="CDE-E2E-002-C-01",
                description="E2E test functions announce scenario steps via driver.step(...).",
                check_type="Static",
                reference="PySide6E2ETestingRule",
            ),
            CheckItem(
                id="CDE-E2E-003-C-01",
                description="E2E test functions carry @pytest.mark.e2e and @pytest.mark.usecase markers.",
                check_type="Static",
                reference="PySide6E2ETestingRule",
            ),
        ],
        rationale="Prevents flaky Qt event loops and guarantees full scenario traceability in E2E tests.",
        bad_example="from PySide6.QtTest import QTest\nQTest.mouseClick(button)",
        good_example="driver.step('Click button')\ndriver.click_button('ok')",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to E2E test files."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".py"
            and file_path.name.startswith("test_")
            and ("tests/functional/e2e/" in path_str or path_str.startswith("tests/functional/e2e/"))
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect E2E test files against CDE-E2E rules."""
        violations: list[Violation] = []

        # 1. CDE-E2E-001: Prohibition of direct QTest import
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if "QTest" in alias.name:
                        violations.append(
                            Violation(
                                rule_id="CDE-E2E-001",
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Direct import of QTest alias '{alias.name}' is forbidden.",
                                severity=Severity.ERROR,
                                suggestion="Interact with the UI exclusively through DesignerAppDriver.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if "QtTest" in module or any(alias.name == "QTest" for alias in node.names):
                    violations.append(
                        Violation(
                            rule_id="CDE-E2E-001",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Direct import of QTest from '{module}' is forbidden.",
                            severity=Severity.ERROR,
                            suggestion="Interact with the UI exclusively through DesignerAppDriver.",
                        )
                    )

        # 2 & 3: Function-level checks (driver.step and decorators)
        for node in context.tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                # Check for step calls
                has_step = any(
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr == "step"
                    for sub in ast.walk(node)
                )
                if not has_step:
                    violations.append(
                        Violation(
                            rule_id="CDE-E2E-002",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"E2E test function '{node.name}' has no driver.step(...) announcements.",
                            severity=Severity.ERROR,
                            suggestion="Announce each scenario step via driver.step('Step description').",
                        )
                    )

                # Check for decorators
                decorator_names: list[str] = []
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Attribute):
                        decorator_names.append(dec.attr)
                    elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
                        decorator_names.append(dec.func.attr)

                if "e2e" not in decorator_names:
                    violations.append(
                        Violation(
                            rule_id="CDE-E2E-003",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"E2E test '{node.name}' is missing @pytest.mark.e2e marker.",
                            severity=Severity.ERROR,
                            suggestion="Add @pytest.mark.e2e decorator.",
                        )
                    )
                if "usecase" not in decorator_names:
                    violations.append(
                        Violation(
                            rule_id="CDE-E2E-003",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"E2E test '{node.name}' is missing @pytest.mark.usecase marker.",
                            severity=Severity.ERROR,
                            suggestion="Add @pytest.mark.usecase('UC-...') decorator.",
                        )
                    )

        return violations

