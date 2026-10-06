"""Compliance tests for Geometric and Positional Parameter Encapsulation (CDE-PYT-008)."""

import ast
from pathlib import Path

import pytest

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

# Whitelist for framework boundary functions / Pydantic validators / standard overrides
EXCLUDED_FUNCTION_NAMES = {
    # Pydantic validators or dunder methods
    "validate_before",
    # Low-level primitive shape builders or wrappers interfacing directly with third-party libraries (e.g. Arcade)
    "create_ground_obstacle",
    "on_mouse_press",
    "on_mouse_release",
    "on_mouse_motion",
    "on_mouse_scroll",
    "on_resize",
    "dispatch_mouse_press",
    "dispatch_mouse_release",
    "dispatch_mouse_motion",
    "handle_mouse_press",
    "handle_mouse_release",
    "handle_mouse_motion",
    "handle_mouse_scroll",
    "is_point_in_ui",
    # Coordinate system mapping helpers
    "to_qt_coords",
    "to_game_coords",
}


class ParameterEncapsulationChecker(ast.NodeVisitor):
    """AST visitor that checks for loose coordinate or dimension parameter pairs."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if node.name in EXCLUDED_FUNCTION_NAMES or node.name.startswith("_"):
            return

        param_names = {arg.arg for arg in node.args.args + node.args.kwonlyargs}

        for pair, msg in FORBIDDEN_PARAM_PAIRS:
            if pair.issubset(param_names):
                self.errors.append(
                    f"[CDE-PYT-008] {self.file_path}:{node.lineno} in '{node.name}'\n"
                    f"  Problem: Function has unencapsulated parameters {sorted(pair)}.\n"
                    f"  Fix: {msg}. If this signature is an overridden third-party / Arcade handler,\n"
                    f"       add '{node.name}' to EXCLUDED_FUNCTION_NAMES in\n"
                    f"       'tests/compliance/code/test_parameter_encapsulation.py'."
                )


@pytest.mark.compliance(rule="CDE-PYT-008", check="CDE-PYT-008-C-01")
def test_geometric_and_positional_parameter_encapsulation() -> None:
    """Verifies that functions and methods do not use loose coordinate/dimension pairs."""
    all_errors: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            checker = ParameterEncapsulationChecker(file_path=py_file.relative_to(PROJECT_ROOT))
            checker.visit(tree)
            all_errors.extend(checker.errors)
        except SyntaxError as e:
            all_errors.append(f"Syntax error in {py_file}: {e}")

    assert not all_errors, "Found parameter encapsulation violations:\n\n" + "\n\n".join(all_errors[:50])
