"""Built-in compliance rules for test suites and testing standards (CDE-TST-001, CDE-TST-003, CDE-TST-014)."""

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext, ProjectContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)


class AncestryArithmeticRule(ASTFileRule):
    """Enforces importing REPO_ROOT / SUPPORT_RESOURCES_DIR instead of __file__ arithmetic (CDE-TST-014)."""

    metadata = RuleMetadata(
        id="CDE-TST-014",
        title="Central Test Path Constants Enforcement",
        description="Test modules must import REPO_ROOT or SUPPORT_RESOURCES_DIR instead of using __file__ ancestry arithmetic.",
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
                        message="File ancestry arithmetic (__file__.parents[N] or chained .parent) detected in test file.",
                        severity=self.metadata.default_severity,
                        suggestion="Import REPO_ROOT or SUPPORT_RESOURCES_DIR from 'tests/support/paths.py' instead.",
                    )
                )

        return violations


class UnitTestPathMirroringRule(ProjectRule):
    """Enforces bi-directional unit test path mirroring (CDE-TST-001)."""

    metadata = RuleMetadata(
        id="CDE-TST-001",
        title="Bi-Directional Unit Test Path Mirroring",
        description="Unit test files under tests/functional/unit/ must mirror source structure under src/.",
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-001-C-01",
                description="Unit test files mirror existing source files in src/.",
                check_type="Static",
                reference="UnitTestPathMirroringRule",
            )
        ],
        rationale="Path mirroring guarantees 1:1 traceability, eliminates ambiguity, and simplifies automated discovery.",
        bad_example="tests/functional/unit/test_random.py (without matching src/random.py)",
        good_example="tests/functional/unit/pacframework/core/test_engine.py <-> src/pacframework/core/engine.py",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Verify that every test in tests/functional/unit/ maps to a source module."""
        unit_dir = context.workspace_root / "tests" / "functional" / "unit"
        src_dir = context.workspace_root / "src"

        if not unit_dir.exists() or not src_dir.exists():
            return []

        violations: list[Violation] = []

        for test_file in unit_dir.rglob("*.py"):
            if test_file.name == "__init__.py":
                continue
            if not test_file.name.startswith("test_"):
                continue

            rel_to_unit = test_file.relative_to(unit_dir)
            stem_without_test = test_file.stem[5:]
            candidate_src_dir = src_dir / rel_to_unit.parent

            matched = False
            if (candidate_src_dir / f"{stem_without_test}.py").exists() or (
                candidate_src_dir / stem_without_test / "__init__.py"
            ).exists():
                matched = True
            else:
                parts = stem_without_test.split("_")
                for i in range(len(parts) - 1, 0, -1):
                    base_name = "_".join(parts[:i])
                    if (candidate_src_dir / f"{base_name}.py").exists() or (
                        candidate_src_dir / base_name / "__init__.py"
                    ).exists():
                        matched = True
                        break

            if not matched:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=test_file,
                        line=1,
                        column=1,
                        message=f"Unit test '{rel_to_unit.as_posix()}' has no matching source module in 'src/{rel_to_unit.parent.as_posix()}'.",
                        severity=self.metadata.default_severity,
                        suggestion=f"Ensure '{stem_without_test}.py' exists in 'src/{rel_to_unit.parent.as_posix()}'.",
                    )
                )

        return violations
