"""Unit tests for P-CDE-QT6-016 (CanvasStatePreservationRule)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.designer.canvas_state_preservation_rule import CanvasStatePreservationRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_canvas_state_preservation_rule_metadata_and_namespace() -> None:
    """Verify P-CDE-QT6-016 obeys the project-specific P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=CanvasStatePreservationRule, is_builtin=False)

    rule = CanvasStatePreservationRule()
    assert rule.metadata.id == "P-CDE-QT6-016"
    assert rule.metadata.category == "designer"
    assert [c.id for c in rule.metadata.checks] == [
        "P-CDE-QT6-016-C-01",
        "P-CDE-QT6-016-C-02",
    ]


def test_flags_geometry_rebuild_missing_selection_preservation(tmp_path: Path) -> None:
    """Flag _rebuild_geometry that drops VertexSelectableElement selection restoration."""
    rule = CanvasStatePreservationRule()
    bad_file = tmp_path / "src" / "pacdesigner" / "canvaspane" / "bad_builder.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text(
        "class BadProjectionBuilder:\n"
        "    def _rebuild_geometry(self) -> None:\n"
        "        project_geometry_elements(context=self._context, scene_model=self._scene_model)\n",
        encoding="utf-8",
        newline="\n",
    )

    assert rule.applies_to(file_path=bad_file) is True
    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-CDE-QT6-016"
    assert violations[0].line == 2
    assert "P-CDE-QT6-016-C-01" in violations[0].message


def test_accepts_geometry_rebuild_preserving_vertex_selection(tmp_path: Path) -> None:
    """Accept _rebuild_geometry that captures and restores VertexSelectableElement indices."""
    rule = CanvasStatePreservationRule()
    good_file = tmp_path / "src" / "pacdesigner" / "canvaspane" / "good_builder.py"
    good_file.parent.mkdir(parents=True)
    good_file.write_text(
        "class GoodProjectionBuilder:\n"
        "    def _rebuild_geometry(self) -> None:\n"
        "        prev = set(prev_elem.selected_vertex_indices)\n"
        "        _ = isinstance(prev_elem, VertexSelectableElement)\n"
        "        project_geometry_elements(context=self._context, scene_model=self._scene_model)\n"
        "        if prev:\n"
        "            new_elem.restore_selected_vertex_indices(indices=prev)\n",
        encoding="utf-8",
        newline="\n",
    )

    ctx = ASTContext.from_file(path=good_file)
    assert ctx is not None
    assert rule.check_ast(context=ctx) == []


def test_flags_destructive_calls_in_visibility_callback(tmp_path: Path) -> None:
    """Flag visibility toggle callbacks invoking _rebuild_all or remove_element."""
    rule = CanvasStatePreservationRule()
    bad_file = tmp_path / "src" / "pacdesigner" / "canvaspane" / "bad_visibility.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text(
        "class BadVisibilityBuilder:\n"
        "    def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:\n"
        "        self._rebuild_all()\n"
        "\n"
        "    def _update_hotspots_visibility(self, *, visible: bool) -> None:\n"
        "        self._scene_model.remove_element(entity_id='hotspot:door')\n",
        encoding="utf-8",
        newline="\n",
    )

    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 2
    assert violations[0].rule_id == "P-CDE-QT6-016"
    assert violations[0].line == 3
    assert "P-CDE-QT6-016-C-02" in violations[0].message
    assert violations[1].line == 6
    assert "P-CDE-QT6-016-C-02" in violations[1].message


def test_accepts_in_place_visibility_mutation_and_ignores_outside_canvaspane(tmp_path: Path) -> None:
    """Accept in-place visibility updates and skip files outside src/pacdesigner/canvaspane/."""
    rule = CanvasStatePreservationRule()
    good_file = tmp_path / "src" / "pacdesigner" / "canvaspane" / "good_visibility.py"
    good_file.parent.mkdir(parents=True)
    good_file.write_text(
        "class GoodVisibilityBuilder:\n"
        "    def _on_item_visibility_changed(self, *, entity_id: str, visible: bool) -> None:\n"
        "        elem = self._scene_model.get_element(entity_id=entity_id)\n"
        "        if elem is not None:\n"
        "            elem.set_visible_in_guide_pane(visible=visible)\n"
        "        self._rebuild_walkbox_connectivity()\n",
        encoding="utf-8",
        newline="\n",
    )

    ctx = ASTContext.from_file(path=good_file)
    assert ctx is not None
    assert rule.check_ast(context=ctx) == []

    outside_file = tmp_path / "src" / "pacdesigner" / "inspector" / "other.py"
    assert rule.applies_to(file_path=outside_file) is False
