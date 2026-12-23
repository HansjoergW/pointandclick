"""Rule CDE-PYT-009: No backwards compatibility shims, untyped context handlers, or defensive attribute access."""

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)

FORBIDDEN_PROPERTY_ALIASES = {
    "screen_width": "Use 'virtual_width' (or resolution.virtual_width) instead of legacy alias 'screen_width'",
    "screen_height": "Use 'virtual_height' (or resolution.virtual_height) instead of legacy alias 'screen_height'",
}

MANDATORY_NON_OPTIONAL_SUBSYSTEMS: set[str] = {
    "event_bus",
    "scene_manager",
    "audio",
    "inventory",
    "config",
    "ink_runner",
    "player",
}


class _ShimsAndHandlersVisitor:
    def __init__(self, *, file_path: Path) -> None:
        self.file_path = file_path
        self.violations: list[Violation] = []
        self.imported_names: set[str] = set()
        self.defined_classes: set[str] = set()
        self._current_class_name: str | None = None

    def visit(self, *, node: ast.AST) -> None:
        if isinstance(node, ast.ImportFrom):
            self._visit_import_from(node=node)
        elif isinstance(node, ast.Assign):
            self._visit_assign(node=node)
        elif isinstance(node, ast.ClassDef):
            self._visit_class_def(node=node)
        elif isinstance(node, ast.FunctionDef):
            self._visit_function_def(node=node)
        elif isinstance(node, ast.Call):
            self._visit_call(node=node)
        else:
            self._visit_children(node=node)

    def _visit_children(self, *, node: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            self.visit(node=child)

    def _visit_import_from(self, *, node: ast.ImportFrom) -> None:
        for alias in node.names:
            self.imported_names.add(alias.asname or alias.name)
        self._visit_children(node=node)

    def _visit_assign(self, *, node: ast.Assign) -> None:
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
                    self.violations.append(
                        Violation(
                            rule_id="CDE-PYT-009",
                            file_path=self.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=(
                                f"[CDE-PYT-009-C-01] Module-level class alias "
                                f"'{target.id} = {node.value.id}' is forbidden."
                            ),
                            suggestion="Delete backwards-compatibility alias and update call sites.",
                        )
                    )
        self._visit_children(node=node)

    def _is_any_annotation(self, *, node: ast.AST) -> bool:
        if isinstance(node, ast.Name) and node.id == "Any":
            return True
        return bool(isinstance(node, ast.Attribute) and node.attr == "Any")

    def _is_optional_annotation(self, *, node: ast.AST) -> bool:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            left_none = isinstance(node.left, ast.Constant) and node.left.value is None
            right_none = isinstance(node.right, ast.Constant) and node.right.value is None
            if left_none or right_none:
                return True
        if isinstance(node, ast.Subscript):
            if isinstance(node.value, ast.Name) and node.value.id in ("Optional", "Union"):
                return True
            if isinstance(node.value, ast.Attribute) and node.value.attr in ("Optional", "Union"):
                return True
        return False

    def _visit_class_def(self, *, node: ast.ClassDef) -> None:
        self.defined_classes.add(node.name)
        prev = self._current_class_name
        self._current_class_name = node.name

        docstring = ast.get_docstring(node)
        if docstring and (
            "backwards compatibility" in docstring.lower() or "backward compatibility" in docstring.lower()
        ):
            self.violations.append(
                Violation(
                    rule_id="CDE-PYT-009",
                    file_path=self.file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[CDE-PYT-009-C-01] Class '{node.name}' explicitly mentions "
                        "backwards compatibility in docstring."
                    ),
                    suggestion="Remove backwards-compatibility shim.",
                )
            )
        self._visit_children(node=node)
        self._current_class_name = prev

    def _visit_function_def(self, *, node: ast.FunctionDef) -> None:
        if node.name in FORBIDDEN_PROPERTY_ALIASES:
            self.violations.append(
                Violation(
                    rule_id="CDE-PYT-009",
                    file_path=self.file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[CDE-PYT-009-C-01] Method/property '{node.name}' is forbidden: "
                        f"{FORBIDDEN_PROPERTY_ALIASES[node.name]}"
                    ),
                    suggestion="Use canonical property name instead.",
                )
            )

        docstring = ast.get_docstring(node)
        if docstring and (
            "backwards compatibility" in docstring.lower() or "backward compatibility" in docstring.lower()
        ):
            self.violations.append(
                Violation(
                    rule_id="CDE-PYT-009",
                    file_path=self.file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[CDE-PYT-009-C-01] Function '{node.name}' explicitly mentions "
                        "backwards compatibility in docstring."
                    ),
                    suggestion="Remove backwards-compatibility shim.",
                )
            )

        # Context protocol check
        if self._current_class_name and self._current_class_name.endswith("Context"):
            if node.returns and self._is_any_annotation(node=node.returns):
                self.violations.append(
                    Violation(
                        rule_id="CDE-PYT-009",
                        file_path=self.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=(
                            f"[CDE-PYT-009-C-03] Context protocol property "
                            f"'{self._current_class_name}.{node.name}' returns untyped Any."
                        ),
                        suggestion="Return a concrete type or specialized protocol instead of Any.",
                    )
                )
            if (
                node.name in MANDATORY_NON_OPTIONAL_SUBSYSTEMS
                and node.returns
                and self._is_optional_annotation(node=node.returns)
            ):
                self.violations.append(
                    Violation(
                        rule_id="CDE-PYT-009",
                        file_path=self.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=(
                            f"[CDE-PYT-009-C-03] Mandatory subsystem property "
                            f"'{self._current_class_name}.{node.name}' must not be Optional/None."
                        ),
                        suggestion="Make mandatory subsystem property non-optional on Context protocol.",
                    )
                )

        # Context parameter check
        for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
            if arg.arg == "context" and arg.annotation and self._is_any_annotation(node=arg.annotation):
                self.violations.append(
                    Violation(
                        rule_id="CDE-PYT-009",
                        file_path=self.file_path,
                        line=arg.lineno,
                        column=arg.col_offset,
                        message=f"[CDE-PYT-009-C-03] Function '{node.name}' parameter 'context' is typed as Any.",
                        suggestion="Type context parameter with a concrete Context Protocol.",
                    )
                )

        self._visit_children(node=node)

    def _visit_call(self, *, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id in ("hasattr", "getattr"):
            func_name = node.func.id
            self.violations.append(
                Violation(
                    rule_id="CDE-PYT-009",
                    file_path=self.file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=f"[CDE-PYT-009-C-02] Defensive '{func_name}' call is forbidden under CDE-PYT-009-C-02.",
                    suggestion="Use canonical attribute access and strict object contracts.",
                )
            )
        self._visit_children(node=node)


class LegacyShimsAndUntypedHandlersRule(ASTFileRule):
    """Enforces no backwards-compatibility shims, untyped context handlers, or defensive attribute access."""

    metadata = RuleMetadata(
        id="CDE-PYT-009",
        title="No Backwards Compatibility Shims or Legacy Aliases",
        description=(
            "Verify no backwards compatibility shims, untyped context handlers, or hasattr/getattr calls exist."
        ),
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-009-C-01",
                description="Zero backwards compatibility shims or legacy aliases.",
                check_type="Static",
                reference="LegacyShimsAndUntypedHandlersRule",
            ),
            CheckItem(
                id="CDE-PYT-009-C-02",
                description="Zero defensive hasattr/getattr calls in production code.",
                check_type="Static",
                reference="LegacyShimsAndUntypedHandlersRule",
            ),
            CheckItem(
                id="CDE-PYT-009-C-03",
                description="Zero untyped Any or false optionality on context handlers/protocols.",
                check_type="Static",
                reference="LegacyShimsAndUntypedHandlersRule",
            ),
        ],
        rationale="Cleanly deprecate and remove legacy shims without retaining defensive fallback code.",
        bad_example="OldName = NewName\nhasattr(item, 'x')",
        good_example="Use canonical naming and protocol contracts directly.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return ("src/pacframework/" in norm or "src/pacdesigner/" in norm) and not norm.endswith("__init__.py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        visitor = _ShimsAndHandlersVisitor(file_path=context.file_path)
        visitor.visit(node=context.tree)
        return visitor.violations
