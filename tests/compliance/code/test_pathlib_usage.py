"""Compliance test for CDE-PYT-014: Idiomatic Pathlib Operations."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


class OpenCallVisitor(ast.NodeVisitor):
    """AST Visitor detecting calls to builtin open()."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id == "open":
            self.violations.append(f"{self.filepath}:{node.lineno} Built-in 'open()' call detected. Use Path methods.")
        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-PYT-014", check="CDE-PYT-014-C-02")
def test_no_builtin_open_in_src() -> None:
    """Verifies that no builtin open() calls exist in src/."""
    all_violations: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        visitor = OpenCallVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        all_violations.extend(visitor.violations)

    assert not all_violations, "Builtin open() calls in src/:\n" + "\n".join(all_violations)
