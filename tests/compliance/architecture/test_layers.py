"""Compliance tests for architectural layering and module dependency rules."""

import ast
from pathlib import Path

import pytest

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"


def get_imports_from_file(file_path: Path) -> list[str]:
    """Statically parse a Python file and return all imported module names."""
    imports: list[str] = []
    with open(file_path, encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read(), filename=str(file_path))
        except SyntaxError:
            return []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)

    return imports


@pytest.mark.compliance("ARC-LAY-002-C-01")
def test_framework_does_not_import_game() -> None:
    """Verifies that framework code does not import from the game application layer."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        imports = get_imports_from_file(py_file)
        for imp in imports:
            assert not (imp == "game" or imp.startswith("game.")), (
                f"Architecture violation: '{py_file.relative_to(PROJECT_ROOT)}' imports from game layer ('{imp}')"
            )


def test_framework_internal_dependencies() -> None:
    """Verifies dependency directions within the framework layers."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        relative_path = py_file.relative_to(pacframework_dir)
        module_parts = relative_path.parts

        if not module_parts:
            continue

        current_module = module_parts[0]
        imports = get_imports_from_file(py_file)

        for imp in imports:
            if imp.startswith("pacframework."):
                imported_module = imp.split(".")[1]
                # Rule: narrative must not depend on scene, navigation, animation, or audio
                if current_module == "narrative":
                    assert imported_module not in ("scene", "navigation", "animation", "audio"), (
                        f"Architecture violation: narrative component '{py_file.name}' is not allowed to import '{imp}'"
                    )
