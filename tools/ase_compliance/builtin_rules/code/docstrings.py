"""Rule CDE-PYT-016 and CDE-PYT-010: Google docstring completeness and exception documentation."""

import ast
from pathlib import Path
import re

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class GoogleDocstringCompletenessRule(ASTFileRule):
    """Enforces complete Google-style docstrings with Args: and Returns: for public functions (CDE-PYT-016)."""

    metadata = RuleMetadata(
        id="CDE-PYT-016",
        title="Google-Style Docstring Completeness",
        description="Public functions and methods must have docstrings documenting arguments and return values.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-016-C-01",
                description="Public functions document Args: and Returns: in Google docstring format.",
                check_type="Static",
                reference="GoogleDocstringCompletenessRule",
            )
        ],
        rationale="Comprehensive docstrings provide immediate context and maintainable API documentation.",
        bad_example="def load_scene(path: str):\n    ...",
        good_example="def load_scene(path: str) -> Scene:\n    \"\"\"Load scene from path.\n\n    Args:\n        path: Path string.\n\n    Returns:\n        Loaded scene.\n    \"\"\"",
    )

    EXEMPT_DECORATORS = {"property", "setter", "getter", "model_validator", "field_validator"}
    EXEMPT_HANDLERS = {
        "on_show_view", "on_hide_view", "on_draw", "on_update",
        "on_mouse_press", "on_mouse_release", "on_mouse_motion",
        "on_mouse_scroll", "on_key_press", "on_key_release", "on_text", "on_resize",
    }

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return ("src/pacframework/" in norm or "src/pacdesigner/" in norm) and not norm.endswith("__init__.py")

    def _should_skip(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
        if node.name.startswith("_") and not (node.name.startswith("__") and node.name.endswith("__")):
            return True
        if node.name.startswith("__") and node.name.endswith("__"):
            return True
        if node.name in self.EXEMPT_HANDLERS:
            return True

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

        return bool(self.EXEMPT_DECORATORS & decorator_names)

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if self._should_skip(node):
                continue

            docstring = ast.get_docstring(node)
            if not docstring:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[CDE-PYT-016-C-01] Public function '{node.name}' has no docstring.",
                        suggestion="Add a Google-style docstring explaining its purpose, arguments, and return value.",
                    )
                )
                continue

            # Args check
            non_self_args = [
                arg.arg
                for arg in (node.args.posonlyargs + node.args.args + node.args.kwonlyargs)
                if arg.arg not in {"self", "cls"}
            ]
            if node.args.vararg:
                non_self_args.append(node.args.vararg.arg)
            if node.args.kwarg:
                non_self_args.append(node.args.kwarg.arg)

            if non_self_args:
                if "Args:" not in docstring:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"[CDE-PYT-016-C-01] Function '{node.name}' accepts args {non_self_args} but docstring lacks 'Args:' section.",
                            suggestion="Add 'Args:' section documenting all parameters.",
                        )
                    )
                else:
                    args_section = docstring.split("Args:", 1)[1]
                    for boundary in ("Returns:", "Raises:", "Yields:", "Examples:", "Note:", "Attributes:"):
                        if boundary in args_section:
                            args_section = args_section.split(boundary, 1)[0]
                    documented: set[str] = set()
                    for line in args_section.splitlines():
                        match = re.match(r"^\s{4,8}(\*?\*?\w+)\s*(?:\([^)]+\))?:", line)
                        if match:
                            documented.add(match.group(1).lstrip("*"))
                    expected = {a.lstrip("*") for a in non_self_args}
                    missing = expected - documented
                    if missing:
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"[CDE-PYT-016-C-01] Function '{node.name}' missing args in 'Args:': {sorted(missing)}.",
                                suggestion=f"Document missing args: {sorted(missing)}.",
                            )
                        )

            # Returns check
            has_return = False
            if node.returns is not None:
                is_none_const = isinstance(node.returns, ast.Constant) and node.returns.value is None
                is_none_name = isinstance(node.returns, ast.Name) and node.returns.id == "None"
                has_return = not (is_none_const or is_none_name)
            if has_return and "Returns:" not in docstring:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[CDE-PYT-016-C-01] Function '{node.name}' returns a value but docstring lacks 'Returns:' section.",
                        suggestion="Add 'Returns:' section to docstring.",
                    )
                )

        return violations


class DocstringExceptionDocumentationRule(ASTFileRule):
    """Enforces documenting raised exceptions in Raises: block (CDE-PYT-010)."""

    metadata = RuleMetadata(
        id="CDE-PYT-010",
        title="Mandatory Exception Documentation in Docstrings",
        description="Functions that explicitly raise exceptions must document them in a Raises: block.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-010-C-01",
                description="Functions explicitly raising exceptions document them in a Raises: section.",
                check_type="Static",
                reference="DocstringExceptionDocumentationRule",
            )
        ],
        rationale="Documenting raised exceptions ensures callers can anticipate and handle failure modes safely.",
        bad_example="def get_item():\n    raise ItemNotFoundError()\n",
        good_example="def get_item():\n    \"\"\"Get item.\n\n    Raises:\n        ItemNotFoundError: If missing.\n    \"\"\"",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return ("src/pacframework/" in norm or "src/pacdesigner/" in norm) and not norm.endswith("__init__.py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue

            raised_names: set[str] = set()
            for child in ast.walk(node):
                if isinstance(child, ast.Raise) and child.exc is not None:
                    if isinstance(child.exc, ast.Call) and isinstance(child.exc.func, ast.Name):
                        raised_names.add(child.exc.func.id)
                    elif isinstance(child.exc, ast.Name):
                        raised_names.add(child.exc.id)

            if not raised_names:
                continue

            docstring = ast.get_docstring(node)
            if not docstring or "Raises:" not in docstring:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[CDE-PYT-010-C-01] Function '{node.name}' raises {sorted(raised_names)} but lacks 'Raises:' section.",
                        suggestion="Add 'Raises:' section documenting exceptions.",
                    )
                )

        return violations
