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
    - P-CDE-E2E-001: Prohibition of direct QTest imports (must use DesignerAppDriver).
    - P-CDE-E2E-002: Mandatory step announcements via driver.step(...).
    - P-CDE-E2E-003: Mandatory @pytest.mark.e2e and @pytest.mark.usecase markers.
    """

    metadata = RuleMetadata(
        id="P-CDE-E2E-001",
        title="PySide6 End-to-End Testing Guidelines",
        description="E2E test files must not directly import QTest, must announce steps, and must declare traceability markers.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-E2E-001-C-01",
                description="E2E tests do not import or call QTest directly.",
                check_type="Static",
                reference="PySide6E2ETestingRule",
            ),
            CheckItem(
                id="P-CDE-E2E-002-C-01",
                description="E2E test functions announce scenario steps via driver.step(...).",
                check_type="Static",
                reference="PySide6E2ETestingRule",
            ),
            CheckItem(
                id="P-CDE-E2E-003-C-01",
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
            and ("tests/functional/e2e/pacdesigner/" in path_str or path_str.startswith("tests/functional/e2e/pacdesigner/"))
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect E2E test files against CDE-E2E rules."""
        violations: list[Violation] = []

        # 1. P-CDE-E2E-001: Prohibition of direct QTest import
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if "QTest" in alias.name:
                        violations.append(
                            Violation(
                                rule_id="P-CDE-E2E-001",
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
                            rule_id="P-CDE-E2E-001",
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
                            rule_id="P-CDE-E2E-002",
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
                            rule_id="P-CDE-E2E-003",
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
                            rule_id="P-CDE-E2E-003",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"E2E test '{node.name}' is missing @pytest.mark.usecase marker.",
                            severity=Severity.ERROR,
                            suggestion="Add @pytest.mark.usecase('UC-...') decorator.",
                        )
                    )

        return violations


class E2EHeadedCompatibilityRule(ASTFileRule):
    """Enforces headed and slow-motion compatibility in E2E tests (P-CDE-E2E-004)."""

    metadata = RuleMetadata(
        id="P-CDE-E2E-004",
        title="Headed and Slow-Motion Compatibility",
        description="E2E tests must not hardcode QT_QPA_PLATFORM or raw time.sleep() calls.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-E2E-004-C-01",
                description="E2E tests do not hardcode QT_QPA_PLATFORM or call time.sleep() directly.",
                check_type="Static",
                reference="E2EHeadedCompatibilityRule",
            ),
        ],
        rationale="Headed (--designer-headed) and pacing (--slowmo) are controlled centrally by conftest.py and driver.step().",
        bad_example='os.environ["QT_QPA_PLATFORM"] = "offscreen"\ntime.sleep(0.5)',
        good_example='driver.step("Wait for layout settle")',
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to E2E test_*.py files under tests/functional/e2e/."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".py"
            and file_path.name.startswith("test_")
            and ("tests/functional/e2e/pacdesigner/" in path_str or path_str.startswith("tests/functional/e2e/pacdesigner/"))
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag hardcoded QT_QPA_PLATFORM mutations and time.sleep() calls."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Constant) and node.value == "QT_QPA_PLATFORM":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="[P-CDE-E2E-004-C-01] Do not hardcode QT_QPA_PLATFORM inside E2E test modules.",
                        suggestion="Rely on conftest.py --designer-headed fixture configuration.",
                    )
                )
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "sleep"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "time"
            ):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="[P-CDE-E2E-004-C-01] Avoid raw time.sleep() in E2E tests.",
                        suggestion="Use driver.step() or qtbot.waitUntil() instead of raw sleeps.",
                    )
                )
        return violations


class E2EQuantizationToleranceRule(ASTFileRule):
    """Recommends tolerance assertions for floating-point drag/geometry checks in E2E tests (P-CDE-E2E-005)."""

    metadata = RuleMetadata(
        id="P-CDE-E2E-005",
        title="Sub-Pixel Quantization Tolerance in UI Drag Assertions",
        description="E2E drag coordinate assertions should tolerate sub-pixel Qt viewport quantization.",
        category="designer",
        default_severity=Severity.WARNING,
        checks=[
            CheckItem(
                id="P-CDE-E2E-005-C-01",
                description="E2E float coordinate comparisons in drag tests use tolerance or pytest.approx.",
                check_type="Static",
                reference="E2EQuantizationToleranceRule",
            ),
        ],
        rationale="Qt viewport transforms quantize mouse drag deltas; exact float equality causes flaky tests.",
        bad_example="assert point.x == 123.456",
        good_example="assert abs(point.x - 123.456) <= 2.0",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to E2E test_*.py files under tests/functional/e2e/."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".py"
            and file_path.name.startswith("test_")
            and ("tests/functional/e2e/pacdesigner/" in path_str or path_str.startswith("tests/functional/e2e/pacdesigner/"))
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Warn on exact equality comparisons against non-integer float literals in asserts."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Assert) or not isinstance(node.test, ast.Compare):
                continue
            if not any(isinstance(op, ast.Eq) for op in node.test.ops):
                continue
            for comp in node.test.comparators:
                if isinstance(comp, ast.Constant) and isinstance(comp.value, float) and not comp.value.is_integer():
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            severity=Severity.WARNING,
                            message=f"[P-CDE-E2E-005-C-01] Exact float equality against '{comp.value}' may be flaky.",
                            suggestion="Use pytest.approx(...) or abs(a - b) <= tolerance.",
                        )
                    )
        return violations


class E2ESyntheticAssetIntegrityRule(ASTFileRule):
    """Enforces synthetic sandbox asset usage in pacdesigner E2E tests (P-CDE-E2E-006)."""

    metadata = RuleMetadata(
        id="P-CDE-E2E-006",
        title="Synthetic Texture & Asset Integrity",
        description="E2E tests must use synthetic assets in designer_sandbox/tmp_path and never load demo_game/localtools assets.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-E2E-006-C-01",
                description="E2E tests do not reference demo_game or localtools asset paths.",
                check_type="Static",
                reference="E2ESyntheticAssetIntegrityRule",
            ),
        ],
        rationale="E2E suites must remain hermetic and independent of demo_game or localtools downloads.",
        bad_example='context.load_scene(path="demo_game/assets/data/scenes/room_street.yaml")',
        good_example='context.load_scene(path=str(designer_sandbox / "assets/data/scenes/room_test.yaml"))',
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to E2E test_*.py files under tests/functional/e2e/."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".py"
            and file_path.name.startswith("test_")
            and ("tests/functional/e2e/pacdesigner/" in path_str or path_str.startswith("tests/functional/e2e/pacdesigner/"))
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag any string literal referencing demo_game or localtools."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                norm = node.value.replace("\\", "/")
                if "demo_game" in norm or "localtools" in norm:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"[P-CDE-E2E-006-C-01] External asset reference '{node.value}' forbidden in E2E tests.",
                            suggestion="Use synthetic assets from designer_sandbox or tmp_path.",
                        )
                    )
        return violations

