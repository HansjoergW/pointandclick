"""Compliance test for CDE-TST-008: Atomic Pytest Assertions."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

TESTS_DIR = PROJECT_ROOT / "tests"


class CompoundAssertionVisitor(ast.NodeVisitor):
    """AST Visitor detecting compound `assert a and b` statements."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_Assert(self, node: ast.Assert) -> None:
        if isinstance(node.test, ast.BoolOp) and isinstance(node.test.op, ast.And):
            self.violations.append(
                f"{self.filepath}:{node.lineno} Compound 'assert ... and ...' detected. Split into atomic assertions."
            )
        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-TST-008", check="CDE-TST-008-C-02")
def test_no_composite_and_assertions_in_tests() -> None:
    """Verifies that tests use atomic assertions rather than compound 'and' expressions."""
    all_violations: list[str] = []

    for py_file in TESTS_DIR.rglob("test_*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        visitor = CompoundAssertionVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        all_violations.extend(visitor.violations)

    assert not all_violations, "Compound assertions in tests/:\n" + "\n".join(all_violations)
