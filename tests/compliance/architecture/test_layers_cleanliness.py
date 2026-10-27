"""Compliance tests for framework root cleanliness and game isolation (ARC-LAY-001, ARC-LAY-002, ARC-LAY-003)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src"


def get_imports_from_file(file_path: Path) -> list[str]:
    """Statically parse a Python file and return all imported module names."""
    imports: list[str] = []
    with Path(file_path).open(encoding="utf-8") as f:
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


@pytest.mark.compliance("ARC-LAY-001-C-02")
def test_framework_root_cleanliness() -> None:
    """Verifies that framework root contains only engine code, schemas, and tests with no demo game assets."""
    # 1. Verify src/ contains ONLY pacframework and pacdesigner
    src_subdirs = [p.name for p in SRC_DIR.iterdir() if p.is_dir() and p.name != "__pycache__"]
    assert set(src_subdirs).issubset({"pacframework", "pacdesigner"}), (
        f"Framework root src/ must only contain 'pacframework' and 'pacdesigner', found: {src_subdirs}"
    )

    # 2. Verify data/ contains ONLY schemas/
    data_dir = PROJECT_ROOT / "data"
    if data_dir.exists():
        data_entries = [p.name for p in data_dir.iterdir() if p.name != "__pycache__"]
        assert set(data_entries).issubset({"schemas", ".gitkeep"}), (
            f"Framework root data/ must only contain 'schemas', found: {data_entries}"
        )

    # 3. Verify root has no dialogue/ or assets/ directories (migrated to demo_game/)
    assert not (PROJECT_ROOT / "dialogue").exists(), "Found root 'dialogue/' directory; must reside in demo_game/"
    assert not (PROJECT_ROOT / "assets").exists(), "Found root 'assets/' directory; must reside in demo_game/"


@pytest.mark.compliance("ARC-LAY-002-C-01")
def test_framework_does_not_import_game() -> None:
    """Verifies that framework code does not import from or reference demo_game or game layer."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        imports = get_imports_from_file(py_file)
        for imp in imports:
            is_game_import = imp in ("game", "demo_game") or imp.startswith(("game.", "demo_game."))
            assert not is_game_import, (
                f"Architecture violation: '{py_file.relative_to(PROJECT_ROOT)}' imports from game layer ('{imp}')"
            )

        with Path(py_file).open(encoding="utf-8") as f:
            content = f.read()
            rel_path = py_file.relative_to(PROJECT_ROOT)
            assert "demo_game" not in content, (
                f"Architecture violation: '{rel_path}' contains literal reference to 'demo_game'"
            )


@pytest.mark.compliance("ARC-LAY-002-C-02")
def test_framework_tests_do_not_reference_demo_game() -> None:
    """Verifies that root tests/ do not import or reference demo_game resources."""
    tests_dir = PROJECT_ROOT / "tests"

    for py_file in tests_dir.rglob("*.py"):
        # Allow compliance meta-tests that specifically check architecture cleanliness or test coverage across projects,
        # and allow repository tooling tests (tests/tools/) which orchestrate both framework and demo_game checks.
        if (
            py_file.name
            in (
                "test_layers_cleanliness.py",
                "test_layers_dependencies.py",
                "test_tasks.py",
                "test_guideline_coverage.py",
                "test_designer_layer_isolation.py",
                "test_designer_architecture_compliance.py",
            )
            or "tests/tools" in py_file.as_posix()
        ):
            continue

        with Path(py_file).open(encoding="utf-8") as f:
            content = f.read()
            rel_path = py_file.relative_to(PROJECT_ROOT)
            assert "demo_game" not in content, (
                f"Architecture violation: Framework test '{rel_path}' contains literal reference to 'demo_game'. "
                "Framework tests must only use synthetic test resources in tests/resources/."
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
        # Engine config defaults, CLI tooling, and testing harness validators define standard conventions
        if (
            ("core" in py_file.parts and "engine" in py_file.parts)
            or ("cli" in py_file.parts)
            or ("testing" in py_file.parts)
        ):
            continue

        with Path(py_file).open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        visitor = HardcodedPathVisitor()
        visitor.visit(tree)
        for val in visitor.violations:
            violations.append(f"{py_file.relative_to(PROJECT_ROOT)}: {val!r}")

    assert not violations, "Found hardcoded game resource references in pacframework:\n" + "\n".join(violations)
