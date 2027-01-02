"""Unit tests for HotspotInspector integer coordinate controls and undoable commits."""

from PySide6.QtWidgets import QSpinBox

from pacdesigner.inspector.hotspot_inspector import HotspotInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


def _create_hotspot_context() -> DocumentContext:
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_chest",
            name="Treasure Chest",
            walk_to=PixelPoint(x=120, y=80),
            polygon=PixelPolygon(
                vertices=[
                    PixelPoint(x=100, y=50),
                    PixelPoint(x=160, y=50),
                    PixelPoint(x=160, y=110),
                    PixelPoint(x=100, y=110),
                ]
            ),
            actions={"look": "chest_look"},
        )
    )
    return ctx


def test_hotspot_inspector_uses_integer_spinboxes_for_walk_to(qapp: object) -> None:
    """Verify walk-to X/Y controls are QSpinBox instances populated from PixelPoint."""
    ctx = _create_hotspot_context()
    inspector = HotspotInspector(hotspot_id="hs_chest", context=ctx)

    assert isinstance(inspector._walk_x_spin, QSpinBox)
    assert isinstance(inspector._walk_y_spin, QSpinBox)
    assert inspector._walk_x_spin.value() == 120
    assert inspector._walk_y_spin.value() == 80


def test_hotspot_inspector_walk_to_commit_and_undo(qapp: object) -> None:
    """Verify committing walk-to spinboxes updates PixelPoint and supports Undo/Redo."""
    ctx = _create_hotspot_context()
    inspector = HotspotInspector(hotspot_id="hs_chest", context=ctx)

    inspector._walk_x_spin.setValue(145)
    inspector._walk_y_spin.setValue(95)
    inspector._on_walk_to_committed()

    hs = ctx.get_hotspot(hotspot_id="hs_chest")
    assert hs is not None
    assert hs.walk_to == PixelPoint(x=145, y=95)
    assert ctx.undo_stack.count() == 1

    ctx.undo_stack.undo()
    assert hs.walk_to == PixelPoint(x=120, y=80)

    ctx.undo_stack.redo()
    assert hs.walk_to == PixelPoint(x=145, y=95)


def test_hotspot_inspector_walk_to_live_preview_and_atomic_undo(qapp: object) -> None:
    """Verify HotspotInspector walk-to spinboxes emit live preview on valueChanged and commit atomically."""
    ctx = _create_hotspot_context()
    inspector = HotspotInspector(hotspot_id="hs_chest", context=ctx)
    changed: list[str] = []
    ctx.hotspot_changed.connect(changed.append)

    inspector._walk_x_spin.setValue(180)
    hs = ctx.get_hotspot(hotspot_id="hs_chest")
    assert hs is not None
    assert hs.walk_to == PixelPoint(x=180, y=80)
    assert "hs_chest" in changed
    assert ctx.undo_stack.count() == 0

    inspector._walk_x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert hs.walk_to == PixelPoint(x=120, y=80)
    ctx.undo_stack.redo()
    assert hs.walk_to == PixelPoint(x=180, y=80)


def test_hotspot_inspector_exposes_metadata_and_actions_crud(qapp: object) -> None:
    """Verify HotspotInspector delegates metadata and actions CRUD to HotspotPropertiesWidget."""
    ctx = _create_hotspot_context()
    inspector = HotspotInspector(hotspot_id="hs_chest", context=ctx)
    props = inspector.properties_widget

    props._name_key_edit.setText("scene.chest.name")
    props._name_key_edit.editingFinished.emit()
    props._enabled_chk.setChecked(False)
    props._visible_if_edit.setText("!chest_opened")
    props._visible_if_edit.editingFinished.emit()

    props._new_verb_combo.setEditText("use")
    props._add_action_btn.click()
    props._action_edits["use"].setText("ink:open_chest")
    props._action_edits["use"].editingFinished.emit()

    hs = ctx.get_hotspot(hotspot_id="hs_chest")
    assert hs is not None
    assert hs.name_key == "scene.chest.name"
    assert hs.enabled is False
    assert hs.visible_if == "!chest_opened"
    assert hs.actions["use"] == "ink:open_chest"
