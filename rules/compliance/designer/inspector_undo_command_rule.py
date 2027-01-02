"""Project-specific inspector undo command routing rule (P-DES-ARC-006)."""

from __future__ import annotations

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

RAW_MUTATOR_PREFIXES: tuple[str, ...] = (
    "update_",
    "add_",
    "delete_",
    "remove_",
    "move_",
)
CONTEXT_ATTR_NAMES: frozenset[str] = frozenset({"_context", "context"})


def _is_context_receiver(*, node: ast.expr) -> bool:
    """Return True if node represents a DocumentContext receiver (self._context, self.context, context)."""
    if isinstance(node, ast.Name) and node.id in CONTEXT_ATTR_NAMES:
        return True
    return isinstance(node, ast.Attribute) and node.attr in CONTEXT_ATTR_NAMES


def _is_undo_stack_receiver(*, node: ast.expr) -> bool:
    """Return True if node represents an undo_stack attribute receiver."""
    return isinstance(node, ast.Attribute) and node.attr == "undo_stack"


class InspectorUndoCommandRule(ASTFileRule):
    """Enforces undo-managed command routing for all Scene Designer inspector mutations (P-DES-ARC-006)."""

    metadata = RuleMetadata(
        id="P-DES-ARC-006",
        title="Inspector Mutations Must Route Through DocumentContext.push_command",
        description=(
            "Modules under src/pacdesigner/inspector/ must dispatch persistent document mutations through "
            "context.push_command(command=...) rather than calling raw DocumentContext mutators or undo_stack.push."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DES-ARC-006-C-01",
                description=(
                    "Forbids calls to raw DocumentContext mutators (update_*, add_*, delete_*, remove_*, move_*) "
                    "on self._context / context in inspector modules."
                ),
                check_type="Static",
                reference="InspectorUndoCommandRule",
            ),
            CheckItem(
                id="P-DES-ARC-006-C-02",
                description=(
                    "Forbids direct .undo_stack.push(...) calls in inspector modules; use "
                    "context.push_command(command=...) instead."
                ),
                check_type="Static",
                reference="InspectorUndoCommandRule",
            ),
        ],
        rationale=(
            "Calling raw DocumentContext mutators bypasses QUndoStack completely, breaking Ctrl+Z/Ctrl+Y, "
            "while pushing directly to undo_stack skips DocumentContext's centralized command chokepoint."
        ),
        bad_example=(
            "self._context.update_drawing_properties(drawing_id=self._id, drawbox=box)\n"
            "self._context.undo_stack.push(cmd)"
        ),
        good_example=(
            "cmd = UpdateDrawingDrawboxCommand(context=self._context, drawing_id=self._id, new_drawbox=box)\n"
            "self._context.push_command(command=cmd)"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/pacdesigner/inspector/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "src/pacdesigner/inspector/" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect AST calls in inspector modules for raw DocumentContext mutators or direct undo_stack.push."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Call):
                continue
            if not isinstance(node.func, ast.Attribute):
                continue

            method_name = node.func.attr
            receiver = node.func.value

            if _is_context_receiver(node=receiver) and method_name.startswith(RAW_MUTATOR_PREFIXES):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        severity=Severity.ERROR,
                        message=(
                            f"[P-DES-ARC-006-C-01] Inspector calls raw DocumentContext mutator "
                            f"'{method_name}(...)' instead of context.push_command(command=...)."
                        ),
                        suggestion=(
                            "Wrap the mutation in a reversible BaseCommand and dispatch it via "
                            "self._context.push_command(command=cmd)."
                        ),
                    )
                )
            elif method_name == "push" and _is_undo_stack_receiver(node=receiver):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        severity=Severity.ERROR,
                        message=(
                            "[P-DES-ARC-006-C-02] Inspector calls '.undo_stack.push(...)' directly "
                            "instead of context.push_command(command=...)."
                        ),
                        suggestion="Dispatch the command via self._context.push_command(command=cmd).",
                    )
                )
        return violations
