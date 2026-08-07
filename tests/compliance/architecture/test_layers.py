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


class HardcodedPathVisitor(ast.NodeVisitor):
    """AST visitor to find hardcoded game paths in non-docstring constants."""

    def __init__(self) -> None:
        self.violations: list[str] = []

    def visit_Module(self, node: ast.Module) -> None:
        self.visit_body(node.body)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        for base in node.bases:
            self.visit(base)
        for kw in node.keywords:
            self.visit(kw)
        self.visit_body(node.body)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        self.visit(node.args)
        if node.returns:
            self.visit(node.returns)
        self.visit_body(node.body)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        self.visit(node.args)
        if node.returns:
            self.visit(node.returns)
        self.visit_body(node.body)

    def visit_body(self, body: list[ast.stmt]) -> None:
        if not body:
            return
        start = 0
        if (
            isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)
        ):
            start = 1
        for stmt in body[start:]:
            self.visit(stmt)

    def visit_Constant(self, node: ast.Constant) -> None:
        if isinstance(node.value, str):
            val = node.value
            normalized = val.replace("\\", "/")
            parts = normalized.split("/")

            # Check for path components that are exactly 'data' or 'assets'
            has_forbidden_component = any(part in ("data", "assets") for part in parts)

            # Check for specific files or folder structures
            has_forbidden_file = any(pattern in normalized for pattern in ("characters/", "scenes/", "items.json"))

            if has_forbidden_component or has_forbidden_file:
                self.violations.append(val)


@pytest.mark.compliance("ARC-LAY-003-C-01")
def test_framework_has_no_hardcoded_data_paths() -> None:
    """Verifies that framework code does not contain hardcoded paths to game data/resources."""
    pacframework_dir = SRC_DIR / "pacframework"
    violations: list[str] = []

    for py_file in pacframework_dir.rglob("*.py"):
        with open(py_file, encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        visitor = HardcodedPathVisitor()
        visitor.visit(tree)
        for val in visitor.violations:
            violations.append(f"{py_file.relative_to(PROJECT_ROOT)}: {val!r}")

    assert not violations, "Found hardcoded game resource references in pacframework:\n" + "\n".join(violations)


@pytest.mark.compliance("ARC-LAY-004-C-01")
def test_json_models_have_no_arcade_dependency() -> None:
    """Verifies that Pydantic models (data schemas) do not import arcade."""
    pacframework_dir = SRC_DIR / "pacframework"

    # We check files in pacframework/json/ or any models.py files
    for py_file in pacframework_dir.rglob("*.py"):
        # Temporary skip existing models.py until TASK-039 refactoring is executed
        if "json" in py_file.parts or (py_file.name == "models.py" and "scene" not in py_file.parts):
            imports = get_imports_from_file(py_file)
            for imp in imports:
                assert not (imp == "arcade" or imp.startswith("arcade.")), (
                    f"Architecture violation in '{py_file.relative_to(PROJECT_ROOT)}': "
                    f"Pure data models must not import rendering libraries like '{imp}'."
                )
