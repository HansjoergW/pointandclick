"""Compliance test for CDE-PYT-010: Mandatory Exception Documentation in Docstrings."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


class FunctionDocstringVisitor(ast.NodeVisitor):
    """AST Visitor checking that functions explicitly raising exceptions document them."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        # Check if function body contains any Raise statement
        raised_names: set[str] = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Raise) and child.exc is not None:
                if isinstance(child.exc, ast.Call) and isinstance(child.exc.func, ast.Name):
                    raised_names.add(child.exc.func.id)
                elif isinstance(child.exc, ast.Name):
                    raised_names.add(child.exc.id)

        if not raised_names:
            return

        docstring = ast.get_docstring(node)
        if not docstring:
            self.violations.append(
                f"{self.filepath}:{node.lineno} Function '{node.name}' raises {raised_names} but has no docstring."
            )
            return

        if "Raises:" not in docstring:
            self.violations.append(
                f"{self.filepath}:{node.lineno} Function '{node.name}' raises {raised_names} "
                "but docstring lacks 'Raises:' section."
            )


@pytest.mark.compliance(rule="CDE-PYT-010", check="CDE-PYT-010-C-01")
def test_public_functions_document_raised_exceptions() -> None:
    """Verifies that functions explicitly raising exceptions document them in a Raises: block."""
    all_violations: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        visitor = FunctionDocstringVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        all_violations.extend(visitor.violations)

    assert not all_violations, "Functions missing docstring Raises: documentation:\n" + "\n".join(all_violations)
