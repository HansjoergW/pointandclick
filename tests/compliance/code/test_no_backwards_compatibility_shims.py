"""Compliance tests for No Backwards Compatibility Shims or Legacy Aliases (CDE-PYT-009)."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"

# Known prohibited property or method alias names
FORBIDDEN_PROPERTY_ALIASES = {
    "screen_width": "Use 'virtual_width' (or resolution.virtual_width) instead of legacy alias 'screen_width'",
    "screen_height": "Use 'virtual_height' (or resolution.virtual_height) instead of legacy alias 'screen_height'",
}


class NoBackwardsCompatibilityChecker(ast.NodeVisitor):
    """AST visitor that checks for backwards-compatibility aliases, renames, and legacy shims."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []
        self.imported_names: set[str] = set()
        self.defined_classes: set[str] = set()

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for alias in node.names:
            self.imported_names.add(alias.asname or alias.name)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        # Check module-level renames like `Inventory = InventoryManager`, `AudioChannelState = AudioChannelStateModel`
        if isinstance(node.value, ast.Name) and (
            node.value.id in self.imported_names or node.value.id in self.defined_classes
        ):
            for target in node.targets:
                if (
                    isinstance(target, ast.Name)
                    and target.id != "__all__"
                    and target.id[0].isupper()
                    and node.value.id[0].isupper()
                ):
                    self.errors.append(
                        f"{self.file_path}:{node.lineno}: Module-level class alias '{target.id} = {node.value.id}' "
                        f"is forbidden under CDE-PYT-009 (no backwards compatibility shims)."
                    )
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # Check for forbidden legacy alias property names
        if node.name in FORBIDDEN_PROPERTY_ALIASES:
            self.errors.append(
                f"{self.file_path}:{node.lineno}: Method/property '{node.name}' is forbidden: "
                f"{FORBIDDEN_PROPERTY_ALIASES[node.name]} (Rule CDE-PYT-009)."
            )
        # Check docstring or comments for 'backwards compatibility' / 'backward compatibility'
        docstring = ast.get_docstring(node)
        if docstring and (
            "backwards compatibility" in docstring.lower() or "backward compatibility" in docstring.lower()
        ):
            self.errors.append(
                f"{self.file_path}:{node.lineno}: Function '{node.name}' explicitly mentions backwards compatibility "
                f"in docstring. Shims must be removed under CDE-PYT-009."
            )
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.defined_classes.add(node.name)
        docstring = ast.get_docstring(node)
        if docstring and (
            "backwards compatibility" in docstring.lower() or "backward compatibility" in docstring.lower()
        ):
            self.errors.append(
                f"{self.file_path}:{node.lineno}: Class '{node.name}' explicitly mentions backwards compatibility "
                f"in docstring. Shims must be removed under CDE-PYT-009."
            )
        self.generic_visit(node)


@pytest.mark.compliance("CDE-PYT-009-C-01")
def test_no_backwards_compatibility_shims():
    """Rule CDE-PYT-009: Verify no backwards compatibility shims or legacy aliases exist in src/."""
    all_errors: list[str] = []

    for python_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(python_file.read_text(encoding="utf-8"), filename=str(python_file))
        except SyntaxError as e:
            all_errors.append(f"{python_file}: SyntaxError: {e}")
            continue

        checker = NoBackwardsCompatibilityChecker(file_path=python_file)
        checker.visit(tree)
        all_errors.extend(checker.errors)

    assert not all_errors, (
        f"Found {len(all_errors)} backwards compatibility shim violations (Rule CDE-PYT-009):\n"
        + "\n".join(f"  - {err}" for err in all_errors)
    )


# Whitelist for justified dynamic lookups or external library interoperability
ALLOWED_ANY_PROPERTIES: set[tuple[str, str]] = set()

# Subsystems guaranteed non-optional at runtime during gameplay
MANDATORY_NON_OPTIONAL_SUBSYSTEMS: set[str] = {
    "event_bus",
    "scene_manager",
    "audio",
    "inventory",
    "config",
    "ink_runner",
    "player",
}


class UntypedContextHandlerVisitor(ast.NodeVisitor):
    """AST visitor to detect untyped Any on context parameters and context protocols (CDE-PYT-009-C-03)."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []
        self._current_class_name: str | None = None

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        prev = self._current_class_name
        self._current_class_name = node.name
        self.generic_visit(node)
        self._current_class_name = prev

    def _is_any_annotation(self, node: ast.AST) -> bool:
        if isinstance(node, ast.Name) and node.id == "Any":
            return True
        return bool(isinstance(node, ast.Attribute) and node.attr == "Any")

    def _is_optional_annotation(self, node: ast.AST) -> bool:
        # Check T | None (ast.BinOp with BitOr)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            left_none = isinstance(node.left, ast.Constant) and node.left.value is None
            right_none = isinstance(node.right, ast.Constant) and node.right.value is None
            if left_none or right_none:
                return True
        # Check Optional[T] or Union[T, None]
        if isinstance(node, ast.Subscript):
            if isinstance(node.value, ast.Name) and node.value.id in ("Optional", "Union"):
                return True
            if isinstance(node.value, ast.Attribute) and node.value.attr in ("Optional", "Union"):
                return True
        return False

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # 1. Check properties inside *Context classes
        if self._current_class_name and self._current_class_name.endswith("Context"):
            prop_key = (self._current_class_name, node.name)
            if prop_key not in ALLOWED_ANY_PROPERTIES:
                if node.returns and self._is_any_annotation(node.returns):
                    self.errors.append(
                        f"{self.file_path}:{node.lineno}: Context protocol property "
                        f"'{self._current_class_name}.{node.name}' returns untyped Any (CDE-PYT-009-C-03)."
                    )
                if (
                    node.name in MANDATORY_NON_OPTIONAL_SUBSYSTEMS
                    and node.returns
                    and self._is_optional_annotation(node.returns)
                ):
                    self.errors.append(
                        f"{self.file_path}:{node.lineno}: Mandatory subsystem property "
                        f"'{self._current_class_name}.{node.name}' must not be Optional/None (CDE-PYT-009-C-03)."
                    )

        # 2. Check explicit 'context' parameter on functions/handlers (ignoring **kwargs)
        for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
            if arg.arg == "context" and arg.annotation and self._is_any_annotation(arg.annotation):
                self.errors.append(
                    f"{self.file_path}:{arg.lineno}: Function '{node.name}' parameter 'context' is typed as Any. "
                    f"A concrete type or Context Protocol is required (CDE-PYT-009-C-03)."
                )
        self.generic_visit(node)


@pytest.mark.compliance("CDE-PYT-009-C-03")
def test_no_untyped_context_handlers():
    """Rule CDE-PYT-009-C-03: Verify context protocols and handlers do not use untyped Any or false optionality."""
    all_errors: list[str] = []

    # Focus checks on pacframework source tree
    for python_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(python_file.read_text(encoding="utf-8"), filename=str(python_file))
        except SyntaxError as e:
            all_errors.append(f"{python_file}: SyntaxError: {e}")
            continue

        checker = UntypedContextHandlerVisitor(file_path=python_file)
        checker.visit(tree)
        all_errors.extend(checker.errors)

    assert not all_errors, (
        f"Found {len(all_errors)} untyped context handler violations (Rule CDE-PYT-009-C-03):\n"
        + "\n".join(f"  - {err}" for err in all_errors)
    )


class DefensiveAttributeAccessVisitor(ast.NodeVisitor):
    """AST visitor to detect hasattr and getattr calls in production code."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id in ("hasattr", "getattr"):
            func_name = node.func.id
            self.errors.append(
                f"{self.file_path}:{node.lineno}: Defensive '{func_name}' call is forbidden under CDE-PYT-009-C-02. "
                "Use canonical attribute access and strict object contracts instead."
            )
        self.generic_visit(node)


@pytest.mark.compliance("CDE-PYT-009-C-02")
def test_no_defensive_hasattr_getattr():
    """Rule CDE-PYT-009-C-02: Verify that production code in src/ does not use hasattr or getattr calls."""
    all_errors: list[str] = []

    for python_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(python_file.read_text(encoding="utf-8"), filename=str(python_file))
        except SyntaxError as e:
            all_errors.append(f"{python_file}: SyntaxError: {e}")
            continue

        visitor = DefensiveAttributeAccessVisitor(file_path=python_file)
        visitor.visit(tree)
        all_errors.extend(visitor.errors)

    assert not all_errors, (
        f"Found {len(all_errors)} defensive hasattr/getattr violations in src/ (Rule CDE-PYT-009-C-02):\n"
        + "\n".join(f"  - {err}" for err in all_errors)
    )

