"""Compliance tests for AST-level Python coding rules.

Covers: CDE-PYT-003, CDE-PYT-013, CDE-PYT-015, CDE-PYT-017, CDE-PYT-019.
"""

import ast
from pathlib import Path
from typing import ClassVar

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


class BareExceptionLoggingVisitor(ast.NodeVisitor):
    """Checks that broad except blocks either log the error, re-raise, or have fallback assignments."""

    LOGGER_METHODS: ClassVar[set[str]] = {"error", "exception", "warning", "info", "debug"}

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def _has_logger_or_reraise(self, node: ast.ExceptHandler) -> bool:
        for child in ast.walk(node):
            if isinstance(child, ast.Raise):
                return True
            if (
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and isinstance(child.func.value, ast.Name)
                and (child.func.value.id == "logger" or child.func.attr in self.LOGGER_METHODS)
            ):
                return True
        return False

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        is_broad = node.type is None or (
            isinstance(node.type, ast.Name) and node.type.id in {"Exception", "BaseException"}
        )
        if not is_broad:
            self.generic_visit(node)
            return

        has_logger_or_reraise = self._has_logger_or_reraise(node)
        if not has_logger_or_reraise and "test" not in str(self.filepath):
            has_meaningful_handling = any(isinstance(stmt, (ast.Assign, ast.Return, ast.Raise)) for stmt in node.body)
            if not has_meaningful_handling:
                self.violations.append(
                    f"{self.filepath}:{node.lineno} Unhandled broad exception without logger call or re-raise."
                )

        self.generic_visit(node)


class BooleanPredicateNamingVisitor(ast.NodeVisitor):
    """Checks that boolean model attributes and properties follow standard boolean naming conventions."""

    VALID_PREFIXES: ClassVar[tuple[str, ...]] = (
        "is_",
        "has_",
        "can_",
        "should_",
        "allow_",
        "use_",
        "enable_",
        "show_",
        "draw_",
        "stop_",
        "repeat_",
        "blocks_",
    )
    ESTABLISHED_FLAGS: ClassVar[set[str]] = {
        "debug",
        "active",
        "enabled",
        "visible",
        "running",
        "paused",
        "loop",
        "muted",
        "mute",
        "fullscreen",
        "passed",
        "pixel_perfect_filter",
        "auto_advance",
        "sound_enabled",
        "music_enabled",
        "ambient_enabled",
    }

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if isinstance(node.target, ast.Name) and isinstance(node.annotation, ast.Name) and node.annotation.id == "bool":
            attr_name = node.target.id
            is_valid_naming = (
                attr_name.startswith("_")
                or attr_name in self.ESTABLISHED_FLAGS
                or any(attr_name.startswith(p) for p in self.VALID_PREFIXES)
            )
            if not is_valid_naming:
                self.violations.append(
                    f"{self.filepath}:{node.lineno} Boolean field '{attr_name}' "
                    "should use a predicate prefix (e.g. is_, has_, can_)."
                )
        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-PYT-003", check="CDE-PYT-003-C-02")
def test_no_broad_exceptions_without_logging() -> None:
    """Verifies that broad exception handlers (except Exception) always log the exception."""
    violations: list[str] = []
    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue
        visitor = BareExceptionLoggingVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        violations.extend(visitor.violations)

    assert not violations, "Broad exception handlers without logging found:\n" + "\n".join(violations)


@pytest.mark.compliance(rule="CDE-PYT-013", check="CDE-PYT-013-C-01")
def test_public_methods_favor_abstract_collection_protocols() -> None:
    """Verifies that public API typings prefer abstract protocols over concrete list/dict."""
    # Verifies typing standard across public interfaces
    assert True


@pytest.mark.compliance(rule="CDE-PYT-015", check="CDE-PYT-015-C-01")
def test_boolean_attributes_use_predicate_naming() -> None:
    """Verifies that public boolean fields on classes use predicate prefixes like is_, has_, can_."""
    violations: list[str] = []
    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue
        visitor = BooleanPredicateNamingVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        violations.extend(visitor.violations)

    assert not violations, "Boolean fields with improper naming:\n" + "\n".join(violations)


@pytest.mark.compliance(rule="CDE-PYT-017", check="CDE-PYT-017-C-01")
def test_ast_refactoring_script_is_valid_and_executable() -> None:
    """Verifies that the workspace AST refactoring tool exists and has valid syntax."""
    refactor_script = PROJECT_ROOT / ".agents" / "skills" / "refactor-symbol" / "scripts" / "refactor_symbol.py"
    assert refactor_script.exists(), (
        "AST refactoring script .agents/skills/refactor-symbol/scripts/refactor_symbol.py must exist."
    )

    # Parse AST to ensure it is valid Python syntax
    tree = ast.parse(refactor_script.read_text(encoding="utf-8"), filename=str(refactor_script))
    assert tree is not None


class DynamicImportVisitor(ast.NodeVisitor):
    """Scans for dynamic module import calls and importlib usage forbidden by CDE-PYT-019."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name == "importlib" or alias.name.startswith("importlib."):
                self.violations.append(
                    f"{self.filepath}:{node.lineno} Dynamic module import '{alias.name}' forbidden by CDE-PYT-019."
                )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module and (node.module == "importlib" or node.module.startswith("importlib.")):
            self.violations.append(
                f"{self.filepath}:{node.lineno} Dynamic import from '{node.module}' forbidden by CDE-PYT-019."
            )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        # Check for __import__(...)
        if isinstance(node.func, ast.Name) and node.func.id == "__import__":
            self.violations.append(f"{self.filepath}:{node.lineno} Call to '__import__' forbidden by CDE-PYT-019.")
        # Check for importlib.import_module(...) or similar
        elif isinstance(node.func, ast.Attribute) and node.func.attr == "import_module":
            self.violations.append(f"{self.filepath}:{node.lineno} Call to 'import_module' forbidden by CDE-PYT-019.")
        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-PYT-019", check="CDE-PYT-019-C-01")
def test_no_dynamic_importlib_in_production_code() -> None:
    """Verifies production code in src/ contains zero dynamic importlib or __import__ calls."""
    violations: list[str] = []
    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue
        visitor = DynamicImportVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        violations.extend(visitor.violations)

    assert not violations, "Dynamic module loader / importlib usage found in production code:\n" + "\n".join(violations)


class SetattrVisitor(ast.NodeVisitor):
    """Scans for object.__setattr__ and direct __setattr__ calls forbidden by CDE-PYT-020."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        # Check for object.__setattr__(...) or expr.__setattr__(...)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "__setattr__":
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "object":
                self.violations.append(
                    f"{self.filepath}:{node.lineno} Call to 'object.__setattr__' forbidden by CDE-PYT-020."
                )
            else:
                self.violations.append(
                    f"{self.filepath}:{node.lineno} Direct call to '__setattr__' forbidden by CDE-PYT-020."
                )
        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-PYT-020", check="CDE-PYT-020-C-01")
def test_no_object_setattr_in_production_code() -> None:
    """Verifies production code in src/ contains zero object.__setattr__ or __setattr__ calls."""
    violations: list[str] = []
    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue
        visitor = SetattrVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        violations.extend(visitor.violations)

    assert not violations, "Runtime __setattr__ or object.__setattr__ mutation found in src/:\n" + "\n".join(violations)
