"""Unit tests for DrawingInspector and InspectorPanel integration."""

from pathlib import Path

import pytest

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.inspector_panel import InspectorPanel
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-001", hash="b5eda")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-002", hash="fcbf6")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-003", hash="b0cfa")
def test_drawing_inspector_refresh_and_mutations(qapp: object, tmp_path: Path) -> None:
    """Verify DrawingInspector form controls initialize correctly and update DocumentContext."""
    scene_yaml = tmp_path / "test_scene.yaml"
    scene_yaml.write_text(
        """
id: test_scene
player:
  start_point: [400, 100]
  walkboxes:
  - id: main
    polygon:
      vertices:
      - [100, 50]
      - [700, 50]
      - [700, 150]
      - [100, 150]
scenery:
  drawings:
  - id: lantern_main
    type: static_img_object
    image: "objects/lantern.png"
    position: [120, 55]
    width: 40
    height: 100
    blocks_movement: true
    anchor_offset_y: 5
    elevation: 12
    obstacle_depth_y: 12.0
hotspots: []
""",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.load_scene(path=scene_yaml)

    inspector = DrawingInspector(drawing_id="lantern_main", context=ctx)
    assert inspector._id_label.text() == "lantern_main"
    assert inspector._type_label.text() == "static_img_object"
    assert inspector._image_edit.text() == "objects/lantern.png"
    assert inspector._anchor_offset_y_spin.value() == 5
    assert inspector._elevation_spin.value() == 12
    assert inspector._blocks_movement_check.isChecked()
    assert inspector._obstacle_depth_spin.value() == 12

    # Test spinbox changes propagate to context via atomic undo command
    inspector._anchor_offset_y_spin.setValue(10)
    inspector._anchor_offset_y_spin.editingFinished.emit()
    drawing = ctx.get_drawing(drawing_id="lantern_main")
    assert drawing is not None
    assert drawing.anchor_offset_y == 10

    inspector._elevation_spin.setValue(25)
    inspector._elevation_spin.editingFinished.emit()
    assert drawing.elevation == 25

    ctx.undo_stack.undo()
    assert drawing.elevation == 12

    inspector._blocks_movement_check.setChecked(False)
    assert not drawing.blocks_movement

    inspector._obstacle_depth_spin.setValue(18)
    inspector._obstacle_depth_spin.editingFinished.emit()
    assert drawing.obstacle_depth_y == 18


@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-004", hash="37f74")
def test_inspector_panel_drawing_switching(qapp: object, tmp_path: Path) -> None:
    """Verify InspectorPanel switches to DrawingInspector when a drawing is selected."""
    scene_yaml = tmp_path / "test_scene_panel.yaml"
    scene_yaml.write_text(
        """
id: test_panel
player:
  start_point: [400, 100]
  walkboxes:
  - id: main
    polygon:
      vertices:
      - [100, 50]
      - [700, 50]
      - [700, 150]
      - [100, 150]
scenery:
  drawings:
  - id: prop_test
    type: static_img_object
    image: "objects/prop.png"
    position: [65, 50]
    width: 30
    height: 30
hotspots: []
""",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.load_scene(path=scene_yaml)

    panel = InspectorPanel(context=ctx)
    # Initially empty
    assert not isinstance(panel._current_widget, DrawingInspector)

    # Select drawing
    ctx.set_selection(item_id="prop_test")
    assert isinstance(panel._current_widget, DrawingInspector)
    assert panel._current_widget._drawing_id == "prop_test"

    # Deselect
    ctx.set_selection(item_id=None)
    assert not isinstance(panel._current_widget, DrawingInspector)


def test_drawing_inspector_recreates_movement_section_on_type_change(qapp: object) -> None:
    """Verify DrawingInspector recreates _movement_subwidget when movement type changes."""
    from pacdesigner.inspector.drawing_inspector import DrawingInspector
    from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection
    from pacdesigner.inspector.movement.stationary_section import StationaryMovementSection
    from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
    from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
    from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
    from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

    ctx = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=40, y=80)),
        movement=StationaryMovementConfig(position=PixelPoint(x=20, y=40)),
    )
    ctx.scene.scenery.drawings = [drawing]

    inspector = DrawingInspector(drawing_id="guard", context=ctx)
    assert isinstance(inspector._movement_subwidget, StationaryMovementSection)

    drawing.movement = PatrolMovementConfig(waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0)])
    inspector.refresh()
    assert isinstance(inspector._movement_subwidget, PatrolMovementSection)


@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-001", hash="0f19c")
@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-003", hash="2ea0c")
def test_drawing_inspector_audio_component_lifecycle_and_focus(qapp: object) -> None:
    """Verify + Add Component attaches/detaches Audio Emitter and selecting <id>:audio focuses it."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [StaticImageDrawingModel(id="fountain", image="fountain.png")]

    inspector = DrawingInspector(drawing_id="fountain", context=ctx)
    assert inspector._audio_section.isHidden() is True
    assert inspector._act_add_audio.isEnabled() is True

    # Attach via + Add Component action
    inspector._act_add_audio.trigger()
    assert ctx.get_drawing_audio_emitter(drawing_id="fountain") is not None
    assert inspector._audio_section.isHidden() is False
    assert inspector._act_add_audio.isEnabled() is False

    # Selecting fountain:audio in InspectorPanel mounts DrawingInspector and scrolls to 'audio' section
    from unittest.mock import patch

    panel = InspectorPanel(context=ctx)
    panel.show()
    try:
        with patch.object(panel._scroll, "ensureWidgetVisible") as mock_scroll:
            ctx.set_selection(item_id="fountain:audio")
            assert isinstance(panel._current_widget, DrawingInspector)
            assert "audio" in panel._current_widget._sections
            assert panel._current_widget._sections["audio"].isHidden() is False
            mock_scroll.assert_called_once_with(panel._current_widget._sections["audio"])
    finally:
        panel.close()

    # Detach via section Remove button and verify undo restores
    inspector._audio_section._remove_btn.click()
    assert ctx.get_drawing_audio_emitter(drawing_id="fountain") is None
    assert inspector._audio_section.isHidden() is True
    assert inspector._act_add_audio.isEnabled() is True

    ctx.undo_stack.undo()
    inspector.refresh()
    assert ctx.get_drawing_audio_emitter(drawing_id="fountain") is not None
    assert inspector._audio_section.isHidden() is False


def test_drawing_inspector_obstacle_spinboxes_defer_commit_to_editing_finished(qapp: object) -> None:
    """Verify obstacle spinboxes disable keyboardTracking, preview live, and commit on editingFinished."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [StaticImageDrawingModel(id="bench", image="bench.png", obstacle_depth_y=12)]
    inspector = DrawingInspector(drawing_id="bench", context=ctx)

    assert inspector._obstacle_depth_spin.keyboardTracking() is False
    assert inspector._obstacle_width_spin.keyboardTracking() is False

    inspector._obstacle_depth_spin.setValue(24)
    drawing = ctx.get_drawing(drawing_id="bench")
    assert drawing is not None
    assert drawing.obstacle_depth_y == 24
    assert ctx.is_dirty is False
    assert ctx.undo_stack.count() == 0
    inspector._obstacle_depth_spin.editingFinished.emit()
    assert drawing.obstacle_depth_y == 24
    assert ctx.is_dirty is True
    assert ctx.undo_stack.count() == 1


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-003", hash="b0cfa")
def test_drawing_inspector_obstacle_live_preview_and_atomic_undo(qapp: object) -> None:
    """Verify obstacle depth/width spinners preview live on valueChanged and commit atomically on editingFinished."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [
        StaticImageDrawingModel(id="bench", image="bench.png", blocks_movement=True, obstacle_depth_y=12)
    ]
    inspector = DrawingInspector(drawing_id="bench", context=ctx)

    changed_events: list[str] = []
    ctx.drawing_changed.connect(changed_events.append)

    # Tier 1: live preview on valueChanged without pushing undo command
    inspector._obstacle_depth_spin.setValue(24)
    drawing = ctx.get_drawing(drawing_id="bench")
    assert drawing is not None
    assert drawing.obstacle_depth_y == 24
    assert "bench" in changed_events
    assert ctx.undo_stack.count() == 0

    # Tier 2: commit pushes a single atomic QUndoCommand with pre-preview baseline
    inspector._obstacle_depth_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    assert drawing.obstacle_depth_y == 24

    ctx.undo_stack.undo()
    assert drawing.obstacle_depth_y == 12
    ctx.undo_stack.redo()
    assert drawing.obstacle_depth_y == 24

    # Same two-tier preview + atomic commit for obstacle_width
    changed_events.clear()
    inspector._obstacle_width_spin.setValue(60)
    assert drawing.obstacle_width == 60
    assert "bench" in changed_events
    assert ctx.undo_stack.count() == 1

    inspector._obstacle_width_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 2
    ctx.undo_stack.undo()
    assert drawing.obstacle_width is None
    ctx.undo_stack.redo()
    assert drawing.obstacle_width == 60

    # blocks_movement toggle commits via atomic undo command
    inspector._blocks_movement_check.setChecked(False)
    assert ctx.undo_stack.count() == 3
    assert drawing.blocks_movement is False
    ctx.undo_stack.undo()
    assert drawing.blocks_movement is True
