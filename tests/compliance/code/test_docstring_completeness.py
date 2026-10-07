"""Compliance test for CDE-PYT-016: Google-Style Docstring Completeness."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


class GoogleDocstringCompletenessVisitor(ast.NodeVisitor):
    """AST visitor to verify Google-style docstring completeness for public functions and methods."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []
        self._scope_depth: int = 0

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if self._scope_depth == 0:
            self._check_function(node)
        self._scope_depth += 1
        self.generic_visit(node)
        self._scope_depth -= 1

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        if self._scope_depth == 0:
            self._check_function(node)
        self._scope_depth += 1
        self.generic_visit(node)
        self._scope_depth -= 1

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if self._should_skip(node=node):
            return

        docstring = ast.get_docstring(node)
        if not docstring:
            self.violations.append(
                f"[CDE-PYT-016] {self.filepath}:{node.lineno} in '{node.name}'\n"
                f"  Problem: Public function/method has no docstring.\n"
                f"  Fix: Add a Google-style docstring explaining its purpose, arguments, and return value."
            )
            return

        self._check_args_documentation(node=node, docstring=docstring)
        self._check_return_documentation(node=node, docstring=docstring)

    def _should_skip(self, *, node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
        # Ignore private / protected functions
        if node.name.startswith("_") and not (node.name.startswith("__") and node.name.endswith("__")):
            return True

        # Ignore dunder methods like __repr__, __eq__, __hash__, __str__, __init__
        if node.name.startswith("__") and node.name.endswith("__"):
            return True

        # Ignore standard Arcade event handlers overridden by Views (e.g. on_draw, on_key_press, on_text)
        if node.name in {
            "on_show_view",
            "on_hide_view",
            "on_draw",
            "on_update",
            "on_mouse_press",
            "on_mouse_release",
            "on_mouse_motion",
            "on_mouse_scroll",
            "on_key_press",
            "on_key_release",
            "on_text",
            "on_resize",
        }:
            return True

        # Check for decorators like @property, @*.setter, @abstractmethod, @model_validator, @field_validator
        decorator_names: set[str] = set()
        for dec in node.decorator_list:
            if isinstance(dec, ast.Name):
                decorator_names.add(dec.id)
            elif isinstance(dec, ast.Attribute):
                decorator_names.add(dec.attr)
            elif isinstance(dec, ast.Call):
                if isinstance(dec.func, ast.Name):
                    decorator_names.add(dec.func.id)
                elif isinstance(dec.func, ast.Attribute):
                    decorator_names.add(dec.func.attr)

        exempt_decorators = {"property", "setter", "getter", "model_validator", "field_validator"}
        return bool(exempt_decorators & decorator_names)

    def _check_args_documentation(self, *, node: ast.FunctionDef | ast.AsyncFunctionDef, docstring: str) -> None:
        non_self_args = [
            arg.arg
            for arg in (node.args.posonlyargs + node.args.args + node.args.kwonlyargs)
            if arg.arg not in {"self", "cls"}
        ]
        if node.args.vararg:
            non_self_args.append(node.args.vararg.arg)
        if node.args.kwarg:
            non_self_args.append(node.args.kwarg.arg)

        if not non_self_args:
            return

        if "Args:" not in docstring:
            args_template = "\n".join(f"        {arg}: <description>" for arg in non_self_args)
            self.violations.append(
                f"[CDE-PYT-016] {self.filepath}:{node.lineno} in '{node.name}'\n"
                f"  Problem: Function accepts args {non_self_args} but docstring lacks 'Args:' section.\n"
                f"  Fix: Add 'Args:' section with 4-space indent under docstring:\n"
                f"    Args:\n"
                f"{args_template}"
            )
            return

        self._validate_documented_args(node=node, docstring=docstring, expected_args=non_self_args)

    def _validate_documented_args(
        self,
        *,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        docstring: str,
        expected_args: list[str],
    ) -> None:
        import re

        args_section = docstring.split("Args:", 1)[1]
        for boundary in ("Returns:", "Raises:", "Yields:", "Examples:", "Note:", "Attributes:"):
            if boundary in args_section:
                args_section = args_section.split(boundary, 1)[0]

        documented_args: set[str] = set()
        for line in args_section.splitlines():
            match = re.match(r"^\s{4,8}(\*?\*?\w+)\s*(?:\([^)]+\))?:", line)
            if match:
                raw_name = match.group(1).lstrip("*")
                documented_args.add(raw_name)

        expected_set = {arg.lstrip("*") for arg in expected_args}
        missing_args = expected_set - documented_args
        extra_args = documented_args - expected_set

        if missing_args:
            missing_template = "\n".join(f"        {arg}: <description>" for arg in sorted(missing_args))
            self.violations.append(
                f"[CDE-PYT-016] {self.filepath}:{node.lineno} in '{node.name}'\n"
                f"  Problem: Signature arguments missing in docstring 'Args:': {sorted(missing_args)}.\n"
                f"  Fix: Document missing args with 4-space indent in 'Args:' block:\n"
                f"{missing_template}"
            )
        if extra_args:
            self.violations.append(
                f"[CDE-PYT-016] {self.filepath}:{node.lineno} in '{node.name}'\n"
                f"  Problem: Docstring 'Args:' contains outdated or non-existent arguments: {sorted(extra_args)}.\n"
                f"  Fix: Remove outdated argument entries {sorted(extra_args)} from the 'Args:' section."
            )

    def _check_return_documentation(self, *, node: ast.FunctionDef | ast.AsyncFunctionDef, docstring: str) -> None:
        has_non_none_return = False
        if node.returns is not None:
            is_none_const = isinstance(node.returns, ast.Constant) and node.returns.value is None
            is_none_name = isinstance(node.returns, ast.Name) and node.returns.id == "None"
            has_non_none_return = not (is_none_const or is_none_name)

        if has_non_none_return and "Returns:" not in docstring:
            self.violations.append(
                f"[CDE-PYT-016] {self.filepath}:{node.lineno} in '{node.name}'\n"
                f"  Problem: Function returns a value but docstring lacks 'Returns:' section.\n"
                f"  Fix: Add 'Returns:' section (e.g. '    Returns:\n        <description of return value>.')"
            )


@pytest.mark.compliance(rule="CDE-PYT-016", check="CDE-PYT-016-C-01")
def test_public_functions_have_complete_google_docstrings() -> None:
    """Verifies that public functions document Args: and Returns: in Google docstring format."""
    all_violations: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        visitor = GoogleDocstringCompletenessVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        all_violations.extend(visitor.violations)

    assert not all_violations, "Public functions missing complete Google docstrings:\n\n" + "\n\n".join(all_violations)
