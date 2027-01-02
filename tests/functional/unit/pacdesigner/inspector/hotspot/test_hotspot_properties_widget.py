"""Unit tests for shared HotspotPropertiesWidget."""

from pathlib import Path

import pytest
from PySide6.QtCore import Qt

from pacdesigner.inspector.hotspot.hotspot_properties_widget import HotspotPropertiesWidget
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EmbeddedHotspotModel, HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.drawings import DrawingBaseModel


def _create_standalone_context(tmp_path: Path | None = None) -> DocumentContext:
    """Create a DocumentContext with one standalone Hotspot and optional project assets."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_door",
            name="Oak Door",
            name_key="scene.door.name",
            walk_to=PixelPoint(x=100, y=50),
            polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=40, y=0), PixelPoint(x=40, y=80)]),
            actions={"look": "ink:look_door"},
            enabled=True,
            visible_if="!door_removed",
        )
    )
    ctx.scene.cutscenes["cs_open"] = []
    if tmp_path is not None:
        (tmp_path / "assets" / "shared" / "data").mkdir(parents=True)
        (tmp_path / "assets" / "shared" / "data" / "items.yaml").write_text(
            "items:\n  - id: brass_key\n    name: Brass Key\n    icon: key.png\n",
            encoding="utf-8",
        )
        ctx.set_project_root(project_root=tmp_path)
    return ctx


def test_hotspot_properties_widget_requires_exclusive_target(qapp: object) -> None:
    """Constructor raises ValueError if neither or both hotspot_id and drawing_id are provided."""
    ctx = DocumentContext()
    with pytest.raises(ValueError, match="Exactly one"):
        HotspotPropertiesWidget(context=ctx)
    with pytest.raises(ValueError, match="Exactly one"):
        HotspotPropertiesWidget(context=ctx, hotspot_id="hs_1", drawing_id="draw_1")


@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-004", hash="46ff9")
def test_hotspot_properties_widget_metadata_edits_and_walk_to_toggle(qapp: object) -> None:
    """Metadata fields (`name`, `name_key`, `walk_to` toggle, `enabled`, `visible_if`) commit with Undo/Redo."""
    ctx = _create_standalone_context()
    widget = HotspotPropertiesWidget(context=ctx, hotspot_id="hs_door")
    hs = ctx.get_hotspot(hotspot_id="hs_door")
    assert hs is not None

    assert widget._name_edit.text() == "Oak Door"
    assert widget._name_key_edit.text() == "scene.door.name"
    assert widget._walk_to_chk.isChecked()
    assert widget._enabled_chk.isChecked()
    assert widget._visible_if_edit.text() == "!door_removed"

    # Edit name_key & visible_if (empty normalizes to None)
    widget._name_key_edit.setText("scene.door.alt")
    widget._name_key_edit.editingFinished.emit()
    assert hs.name_key == "scene.door.alt"

    widget._visible_if_edit.setText("   ")
    widget._visible_if_edit.editingFinished.emit()
    assert hs.visible_if is None

    # Toggle enabled off
    widget._enabled_chk.setChecked(False)
    assert hs.enabled is False

    # Uncheck walk_to -> clears walk_to to None and disables spinboxes
    widget._walk_to_chk.setChecked(False)
    assert hs.walk_to is None
    assert not widget._walk_x_spin.isEnabled()
    assert not widget._walk_y_spin.isEnabled()

    # Undo walk_to clear restores PixelPoint
    ctx.undo_stack.undo()
    widget.refresh()
    assert hs.walk_to == PixelPoint(x=100, y=50)
    assert widget._walk_to_chk.isChecked()
    assert widget._walk_x_spin.isEnabled()

    # Undo enabled, visible_if, name_key
    ctx.undo_stack.undo()
    assert hs.enabled is True
    ctx.undo_stack.undo()
    assert hs.visible_if == "!door_removed"
    ctx.undo_stack.undo()
    assert hs.name_key == "scene.door.name"


@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-005", hash="91210")
def test_hotspot_properties_widget_actions_crud_and_inplace_refresh(qapp: object, tmp_path: Path) -> None:
    """Actions CRUD adds/edits/removes verbs atomically, rejects empty/duplicates, and preserves row widgets."""
    ctx = _create_standalone_context(tmp_path)
    widget = HotspotPropertiesWidget(context=ctx, hotspot_id="hs_door")
    hs = ctx.get_hotspot(hotspot_id="hs_door")
    assert hs is not None

    # Existing row widget identity must be preserved across refreshes
    look_edit_before = widget._action_edits["look"]
    assert look_edit_before.completer() is not None
    assert look_edit_before.completer().caseSensitivity() == Qt.CaseSensitivity.CaseInsensitive

    # Reject empty and duplicate verb keys
    widget._new_verb_combo.setEditText("   ")
    widget._add_action_btn.click()
    assert list(hs.actions.keys()) == ["look"]

    widget._new_verb_combo.setEditText("look")
    widget._add_action_btn.click()
    assert list(hs.actions.keys()) == ["look"]
    assert ctx.undo_stack.count() == 0

    # Add use_item_brass_key verb
    widget._new_verb_combo.setEditText("use_item_brass_key")
    widget._add_action_btn.click()
    assert "use_item_brass_key" in hs.actions
    assert hs.actions["use_item_brass_key"] == ""
    assert widget._action_edits["look"] is look_edit_before

    # Edit payload
    widget._action_edits["use_item_brass_key"].setText("cutscene:cs_open")
    widget._action_edits["use_item_brass_key"].editingFinished.emit()
    assert hs.actions["use_item_brass_key"] == "cutscene:cs_open"

    # Remove action
    widget._on_remove_action_clicked(verb="use_item_brass_key")
    assert "use_item_brass_key" not in hs.actions
    assert "use_item_brass_key" not in widget._action_edits

    # Undo remove -> undo edit -> undo add
    ctx.undo_stack.undo()
    widget.refresh()
    assert hs.actions["use_item_brass_key"] == "cutscene:cs_open"
    ctx.undo_stack.undo()
    assert hs.actions["use_item_brass_key"] == ""
    ctx.undo_stack.undo()
    widget.refresh()
    assert "use_item_brass_key" not in hs.actions


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-008", hash="4c83f")
def test_hotspot_properties_widget_embedded_drawing_hotspot(qapp: object) -> None:
    """Embedded Hotspot mode edits name_key and actions and emits drawing_changed on every mutation."""
    ctx = DocumentContext()
    drawing = DrawingBaseModel(
        id="prop_lantern",
        width=32,
        height=48,
        hotspot=EmbeddedHotspotModel(
            name="Lantern",
            actions={"look": "A glowing lantern."},
        ),
    )
    ctx.scene.scenery.drawings = [drawing]
    widget = HotspotPropertiesWidget(context=ctx, drawing_id="prop_lantern")

    drawing_events: list[str] = []
    ctx.drawing_changed.connect(drawing_events.append)

    widget._name_key_edit.setText("scene.lantern.name")
    widget._name_key_edit.editingFinished.emit()
    assert drawing.hotspot is not None
    assert drawing.hotspot.name_key == "scene.lantern.name"
    assert "prop_lantern" in drawing_events

    widget._new_verb_combo.setEditText("use")
    widget._add_action_btn.click()
    widget._action_edits["use"].setText("ink:toggle_lantern")
    widget._action_edits["use"].editingFinished.emit()
    assert drawing.hotspot.actions["use"] == "ink:toggle_lantern"
    assert len(drawing_events) >= 3
