"""Compliance tests for Geometric and Positional Parameter Encapsulation (CDE-PYT-008)."""

import ast
from pathlib import Path

import pytest

from tests.compliance.support.config_loader import ParameterEncapsulationConfig, get_parameter_encapsulation_config

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"

# Parameter names that indicate unencapsulated 2D coordinate pairs or size pairs
FORBIDDEN_PARAM_PAIRS = [
    ({"x", "y"}, "Coordinate pair (x, y) must be encapsulated in a Point object"),
    ({"width", "height"}, "Dimension pair (width, height) must be encapsulated in a Dimension object"),
    ({"target_x", "target_y"}, "Target coordinate pair (target_x, target_y) must be encapsulated in a Point object"),
    ({"start_x", "start_y"}, "Start coordinate pair (start_x, start_y) must be encapsulated in a Point object"),
    ({"center_x", "center_y"}, "Center coordinate pair (center_x, center_y) must be encapsulated in a Point object"),
]


class ParameterEncapsulationChecker(ast.NodeVisitor):
    """AST visitor that checks for loose coordinate or dimension parameter pairs."""

    def __init__(self, file_path: Path, config: ParameterEncapsulationConfig):
        self.file_path = file_path
        self.config = config
        self.errors: list[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if node.name in self.config.excluded_function_names or node.name.startswith("_"):
            return

        param_names = {arg.arg for arg in node.args.args + node.args.kwonlyargs}

        for pair, msg in FORBIDDEN_PARAM_PAIRS:
            if pair.issubset(param_names):
                self.errors.append(
                    f"[CDE-PYT-008] {self.file_path}:{node.lineno} in '{node.name}'\n"
                    f"  Problem: Function has unencapsulated parameters {sorted(pair)}.\n"
                    f"  Fix: {msg}. If this signature is an overridden third-party / Arcade handler,\n"
                    f"       add '{node.name}' to excluded_function_names in pyproject.toml under\n"
                    f"       [tool.compliance.parameter_encapsulation]."
                )


@pytest.mark.compliance(rule="CDE-PYT-008", check="CDE-PYT-008-C-01")
def test_geometric_and_positional_parameter_encapsulation() -> None:
    """Verifies that functions and methods do not use loose coordinate/dimension pairs."""
    all_errors: list[str] = []
    config = get_parameter_encapsulation_config()

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            checker = ParameterEncapsulationChecker(
                file_path=py_file.relative_to(PROJECT_ROOT),
                config=config,
            )
            checker.visit(tree)
            all_errors.extend(checker.errors)
        except SyntaxError as e:
            all_errors.append(f"Syntax error in {py_file}: {e}")

    assert not all_errors, "Found parameter encapsulation violations:\n\n" + "\n\n".join(all_errors[:50])
