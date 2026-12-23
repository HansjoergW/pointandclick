"""Rules CDE-TST-004, CDE-TST-006, CDE-TST-012: Generic test hygiene and separation rules."""

from __future__ import annotations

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

DEFAULT_SOURCE_PACKAGES: tuple[str, ...] = ("pacframework", "pacdesigner", "paccli")
DEFAULT_SCRIPT_PACKAGES: tuple[str, ...] = ("scripts", "tools")


class UnitTestTargetImportRule(ASTFileRule):
    """Enforces that unit test modules import from their target source packages (CDE-TST-004)."""

    metadata = RuleMetadata(
        id="CDE-TST-004",
        title="Target Module Import and Direct Invocation in Unit Tests",
        description="Unit test files must import at least one symbol from the target source package.",
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-004-C-01",
                description="Unit test modules under tests/functional/unit/ import from target source packages.",
                check_type="Static",
                reference="UnitTestTargetImportRule",
            ),
        ],
        rationale="Unit tests must exercise real target modules directly rather than testing only local mocks.",
        bad_example="def test_math(): assert 1 + 1 == 2",
        good_example="from pacframework.core.navigation.geometry import Point",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to test_*.py files under tests/functional/unit/."""
        norm = file_path.as_posix()
        return (
            ("tests/functional/unit/" in norm or norm.startswith("tests/functional/unit/"))
            and file_path.name.startswith("test_")
            and norm.endswith(".py")
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Verify at least one import targets a configured source package."""
        raw = self.config.get("source_packages")
        packages = tuple(x for x in raw if isinstance(x, str)) if isinstance(raw, list) else DEFAULT_SOURCE_PACKAGES
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                if any(alias.name.split(".", 1)[0] in packages for alias in node.names):
                    return []
            elif isinstance(node, ast.ImportFrom) and node.module and node.module.split(".", 1)[0] in packages:
                return []

        return [
            Violation(
                rule_id=self.metadata.id,
                file_path=context.file_path,
                line=1,
                column=1,
                message=(
                    f"[CDE-TST-004-C-01] Unit test module '{context.file_path.name}' does not import "
                    f"any target source package ({', '.join(packages)})."
                ),
                suggestion="Import and invoke the mirrored module under src/ directly.",
            )
        ]


class IntegrationTestDocstringRule(ASTFileRule):
    """Enforces scenario docstrings on integration test functions (CDE-TST-006)."""

    metadata = RuleMetadata(
        id="CDE-TST-006",
        title="Mandatory Scenario Documentation for Integration Tests",
        description="Every integration test function must include a docstring describing the tested scenario.",
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-006-C-01",
                description="Integration test functions under tests/functional/integration/ have non-empty docstrings.",
                check_type="Static",
                reference="IntegrationTestDocstringRule",
            ),
        ],
        rationale="Integration tests span multiple subsystems; scenario docstrings clarify the expected contract.",
        bad_example="def test_scene_flow(): ...",
        good_example='def test_scene_flow():\n    """Verify scene transition updates inventory and camera."""',
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to test_*.py files under tests/functional/integration/."""
        norm = file_path.as_posix()
        return (
            ("tests/functional/integration/" in norm or norm.startswith("tests/functional/integration/"))
            and file_path.name.startswith("test_")
            and norm.endswith(".py")
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check all test_* functions for non-empty docstrings."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                doc = ast.get_docstring(node)
                if not doc or not doc.strip():
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=(
                                f"[CDE-TST-006-C-01] Integration test '{node.name}' is missing a scenario docstring."
                            ),
                            suggestion="Add a concise Google-style docstring describing the integration scenario.",
                        )
                    )
        return violations


class ScriptTestSeparationRule(ASTFileRule):
    """Enforces separation of repository script/tooling tests from functional engine tests (CDE-TST-012)."""

    metadata = RuleMetadata(
        id="CDE-TST-012",
        title="Separation of Repository Script Tests",
        description=(
            "Tests for repository scripts and developer tools must reside under tests/scripts/ or tests/tools/."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-012-C-01",
                description="Tests under tests/functional/ do not import scripts or tools packages.",
                check_type="Static",
                reference="ScriptTestSeparationRule",
            ),
        ],
        rationale="Keeps engine functional test suites decoupled from developer tooling and governance scripts.",
        bad_example="from tools.task_efficiency import builder  # inside tests/functional/",
        good_example="from tools.task_efficiency import builder  # inside tests/tools/",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to test_*.py files under tests/functional/."""
        norm = file_path.as_posix()
        return (
            ("tests/functional/" in norm or norm.startswith("tests/functional/"))
            and file_path.name.startswith("test_")
            and norm.endswith(".py")
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag imports of script/tooling packages inside tests/functional/."""
        raw = self.config.get("script_packages")
        packages = tuple(x for x in raw if isinstance(x, str)) if isinstance(raw, list) else DEFAULT_SCRIPT_PACKAGES
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".", 1)[0] in packages:
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=(
                                    f"[CDE-TST-012-C-01] Script/tool import '{alias.name}' "
                                    "is not allowed in tests/functional/."
                                ),
                                suggestion="Move this test module to tests/tools/ or tests/scripts/.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom) and node.module and node.module.split(".", 1)[0] in packages:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=(
                            f"[CDE-TST-012-C-01] Script/tool import '{node.module}' "
                            "is not allowed in tests/functional/."
                        ),
                        suggestion="Move this test module to tests/tools/ or tests/scripts/.",
                    )
                )
        return violations
