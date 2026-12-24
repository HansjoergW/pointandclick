"""Project-specific canvas element state preservation and in-place visibility rule (P-CDE-QT6-016)."""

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

DESTRUCTIVE_VISIBILITY_CALLS: frozenset[str] = frozenset(
    {
        "_rebuild_all",
        "_rebuild_geometry",
        "remove_element",
        "add_element",
        "clear",
    }
)
GEOMETRY_PROJECTION_CALLS: frozenset[str] = frozenset({"project_geometry_elements"})
SELECTION_RESTORE_CALLS: frozenset[str] = frozenset({"restore_selected_vertex_indices"})
SELECTION_CAPTURE_SYMBOLS: frozenset[str] = frozenset({"VertexSelectableElement", "selected_vertex_indices"})


def _get_called_name(*, call: ast.Call) -> str | None:
    """Return the unqualified function or method name invoked by an AST Call node."""
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _calls_any_name(*, node: ast.AST, names: frozenset[str]) -> bool:
    """Return True if any AST Call inside node invokes a name in names."""
    return any(isinstance(child, ast.Call) and _get_called_name(call=child) in names for child in ast.walk(node))


def _references_any_symbol(*, node: ast.AST, symbols: frozenset[str]) -> bool:
    """Return True if any Name or Attribute inside node matches symbols."""
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and child.id in symbols:
            return True
        if isinstance(child, ast.Attribute) and child.attr in symbols:
            return True
    return False


class CanvasStatePreservationRule(ASTFileRule):
    """Enforces vertex selection preservation and in-place visibility updates in canvaspane (P-CDE-QT6-016)."""

    metadata = RuleMetadata(
        id="P-CDE-QT6-016",
        title="Canvas Element State Preservation and In-Place Visibility Updates",
        description=(
            "Geometry rebuild methods under src/pacdesigner/canvaspane/ must preserve sub-entity vertex selection "
            "via VertexSelectableElement, and visibility callbacks must mutate visibility in-place."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-QT6-016-C-01",
                description=(
                    "Geometry rebuild methods (_rebuild_geometry or _rebuild_* invoking "
                    "project_geometry_elements) capture VertexSelectableElement / "
                    "selected_vertex_indices and call restore_selected_vertex_indices."
                ),
                check_type="Static",
                reference="CanvasStatePreservationRule",
            ),
            CheckItem(
                id="P-CDE-QT6-016-C-02",
                description=(
                    "Visibility callbacks (_on_*visibility*, _update_*visibility*) under src/pacdesigner/canvaspane/ "
                    "mutate visibility in-place without calling _rebuild_all, _rebuild_geometry, remove_element, "
                    "add_element, or clear."
                ),
                check_type="Static",
                reference="CanvasStatePreservationRule",
            ),
        ],
        rationale=(
            "Rebuilding canvas elements without restoring VertexSelectableElement indices drops active handle "
            "selection after a single nudge, and replacing elements on visibility toggles destroys state."
        ),
        bad_example=(
            "def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:\n"
            "    self._rebuild_all()  # tears down existing elements and selection"
        ),
        good_example=(
            "def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:\n"
            "    elem.set_visible_in_guide_pane(visible=visible)"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/pacdesigner/canvaspane/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "src/pacdesigner/canvaspane/" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect geometry rebuild and visibility callback methods in canvaspane modules."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            self._check_geometry_rebuild(func=node, context=context, violations=violations)
            self._check_visibility_callback(func=node, context=context, violations=violations)
        return violations

    def _check_geometry_rebuild(
        self,
        *,
        func: ast.FunctionDef | ast.AsyncFunctionDef,
        context: ASTContext,
        violations: list[Violation],
    ) -> None:
        """Verify geometry rebuild methods preserve vertex selection via VertexSelectableElement."""
        is_geom_rebuild = func.name == "_rebuild_geometry" or (
            func.name.startswith("_rebuild_") and _calls_any_name(node=func, names=GEOMETRY_PROJECTION_CALLS)
        )
        if not is_geom_rebuild:
            return

        captures_selection = _references_any_symbol(node=func, symbols=SELECTION_CAPTURE_SYMBOLS)
        restores_selection = _calls_any_name(node=func, names=SELECTION_RESTORE_CALLS)
        if not (captures_selection and restores_selection):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=func.lineno,
                    column=func.col_offset,
                    severity=Severity.ERROR,
                    message=(
                        f"[P-CDE-QT6-016-C-01] Geometry rebuild '{func.name}' does not preserve vertex handle "
                        "selection via VertexSelectableElement and restore_selected_vertex_indices()."
                    ),
                    suggestion=(
                        "Capture prev_elem.selected_vertex_indices before rebuilding and call "
                        "new_elem.restore_selected_vertex_indices(indices=...) afterward."
                    ),
                )
            )

    def _check_visibility_callback(
        self,
        *,
        func: ast.FunctionDef | ast.AsyncFunctionDef,
        context: ASTContext,
        violations: list[Violation],
    ) -> None:
        """Verify visibility toggle callbacks mutate visibility in-place without destructive rebuilds."""
        is_vis_callback = (
            func.name.startswith("_on_") or func.name.startswith("_update_")
        ) and "visibility" in func.name
        if not is_vis_callback:
            return

        for child in ast.walk(func):
            if not isinstance(child, ast.Call):
                continue
            called_name = _get_called_name(call=child)
            if called_name in DESTRUCTIVE_VISIBILITY_CALLS:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=child.lineno,
                        column=child.col_offset,
                        severity=Severity.ERROR,
                        message=(
                            f"[P-CDE-QT6-016-C-02] Visibility callback '{func.name}' invokes destructive "
                            f"'{called_name}(...)' instead of mutating visibility in-place."
                        ),
                        suggestion=(
                            "Mutate visibility in-place via set_visible_in_guide_pane / set_visible_in_game_pane "
                            "instead of rebuilding or replacing canvas elements."
                        ),
                    )
                )
