"""Unit tests for EmbeddedHotspotSection property inspector widget."""

import pytest
from PySide6.QtWidgets import QApplication, QSpinBox

from pacdesigner.inspector.hotspot.embedded_hotspot_section import EmbeddedHotspotSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryModel,
    WalkboxModel,
)


@pytest.fixture
def app():
    """Ensure QApplication instance is initialized."""
    instance = QApplication.instance()
    if instance is None:
        instance = QApplication([])
    return instance


@pytest.fixture
def sample_context():
    """Create a DocumentContext containing a drawing with an embedded hotspot."""
    drawing = DrawingBaseModel(
        id="old_man",
        width=50,
        height=70,
        hotspot=EmbeddedHotspotModel(
            name="Old Man",
            walk_to=PixelPoint(x=80, y=50),
            actions={"talk": "dialog_old_man"},
        ),
    )
    plain_drawing = DrawingBaseModel(
        id="plain_tree",
        width=50,
        height=70,
        hotspot=None,
    )
    scene = SceneModel(
        id="test_room",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=50, y=50),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=500, y=0),
                            PixelPoint(x=500, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="", drawings=[drawing, plain_drawing]),
        hotspots=[],
    )
    return DocumentContext(scene=scene)


def test_embedded_hotspot_section_visibility(app, sample_context):
    """Section should be visible when drawing has a hotspot, and hidden when hotspot is None."""
    section_with_hs = EmbeddedHotspotSection(drawing_id="old_man", context=sample_context)
    assert not section_with_hs.isHidden()
    assert section_with_hs._name_edit.text() == "Old Man"
    assert isinstance(section_with_hs._walk_x_spin, QSpinBox)
    assert isinstance(section_with_hs._walk_y_spin, QSpinBox)
    assert section_with_hs._walk_x_spin.value() == 80
    assert section_with_hs._walk_y_spin.value() == 50

    section_no_hs = EmbeddedHotspotSection(drawing_id="plain_tree", context=sample_context)
    assert section_no_hs.isHidden()


def test_embedded_hotspot_section_commits(app, sample_context):
    """Edits to name and walk-to coordinates dispatch cleanly to DocumentContext."""
    section = EmbeddedHotspotSection(drawing_id="old_man", context=sample_context)

    # Edit name
    section._name_edit.setText("Wise Sage")
    section._on_name_committed()
    drawing = sample_context.get_drawing(drawing_id="old_man")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "Wise Sage"

    # Edit walk-to coordinate
    section._walk_x_spin.setValue(95)
    section._walk_y_spin.setValue(60)
    section._on_walk_to_committed()
    drawing = sample_context.get_drawing(drawing_id="old_man")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert drawing.hotspot.walk_to is not None
    assert drawing.hotspot.walk_to.x == 95
    assert drawing.hotspot.walk_to.y == 60


def test_embedded_hotspot_live_preview_and_undo_redo(app, sample_context):
    """Reproduce TASK-343: Embedded hotspot name and walk-to edits must preview live and support undo/redo."""
    section = EmbeddedHotspotSection(drawing_id="old_man", context=sample_context)
    changed_ids: list[str] = []
    sample_context.drawing_changed.connect(changed_ids.append)

    assert sample_context.undo_stack.count() == 0

    # Walk-to live preview via valueChanged updates model + emits signal without pushing undo command
    section._walk_x_spin.setValue(120)
    drawing = sample_context.get_drawing(drawing_id="old_man")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert drawing.hotspot.walk_to is not None
    assert drawing.hotspot.walk_to.x == 120
    assert "old_man" in changed_ids
    assert sample_context.undo_stack.count() == 0

    # Commit via editingFinished pushes single atomic command
    section._walk_x_spin.editingFinished.emit()
    assert sample_context.undo_stack.count() == 1
    assert drawing.hotspot.walk_to.x == 120

    sample_context.undo_stack.undo()
    assert drawing.hotspot.walk_to.x == 80
    sample_context.undo_stack.redo()
    assert drawing.hotspot.walk_to.x == 120

    # Name edit commits via QUndoStack and supports undo/redo
    section._name_edit.setText("Village Elder")
    section._name_edit.editingFinished.emit()
    assert sample_context.undo_stack.count() == 2
    assert drawing.hotspot.name == "Village Elder"

    sample_context.undo_stack.undo()
    assert drawing.hotspot.name == "Old Man"
    sample_context.undo_stack.redo()
    assert drawing.hotspot.name == "Village Elder"

    # Walk-to starting as None restores None on undo after live preview + commit
    drawing.hotspot.walk_to = None
    section.refresh()
    section._walk_x_spin.setValue(42)
    assert drawing.hotspot.walk_to == PixelPoint(x=42, y=0)
    section._walk_x_spin.editingFinished.emit()
    sample_context.undo_stack.undo()
    assert drawing.hotspot.walk_to is None


def test_embedded_hotspot_section_full_metadata_and_actions_crud(app, sample_context):
    """EmbeddedHotspotSection exposes name_key, enabled, visible_if, walk_to toggle, and actions CRUD."""
    section = EmbeddedHotspotSection(drawing_id="old_man", context=sample_context)
    props = section.properties_widget

    props._name_key_edit.setText("npc.old_man.name")
    props._name_key_edit.editingFinished.emit()
    props._enabled_chk.setChecked(False)
    props._visible_if_edit.setText("met_old_man")
    props._visible_if_edit.editingFinished.emit()

    props._new_verb_combo.setEditText("look")
    props._add_action_btn.click()
    props._action_edits["look"].setText("ink:inspect_old_man")
    props._action_edits["look"].editingFinished.emit()

    drawing = sample_context.get_drawing(drawing_id="old_man")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert drawing.hotspot.name_key == "npc.old_man.name"
    assert drawing.hotspot.enabled is False
    assert drawing.hotspot.visible_if == "met_old_man"
    assert drawing.hotspot.actions["look"] == "ink:inspect_old_man"

    # Undo removes added action payload and verb cleanly
    sample_context.undo_stack.undo()
    assert drawing.hotspot.actions["look"] == ""
    sample_context.undo_stack.undo()
    assert "look" not in drawing.hotspot.actions
