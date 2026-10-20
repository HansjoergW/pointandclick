"""Unit tests for SceneDrawingManager and canvas integration."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QGraphicsScene

from pacdesigner.canvas.scene_drawing_manager import SceneDrawingManager
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-CANVAS-005", hash="4d569")
@pytest.mark.constraint("F-DSN-CANVAS-005-C-001", hash="793b8")
def test_scene_drawing_manager_lifecycle(qapp: object, tmp_path: Path) -> None:
    """Verify SceneDrawingManager populates items, updates visibilities, and syncs selection."""
    scene_yaml = tmp_path / "test_scene.yaml"
    scene_yaml.write_text(
        """
id: test_scene
player:
  start_point: [400, 100]
  walkbox:
    vertices:
    - [100, 50]
    - [700, 50]
    - [700, 150]
    - [100, 150]
scenery:
  background_image: ""
  drawings:
  - type: static_img_object
    image: "test_lantern.png"
    drawbox:
    - [100, 50]
    - [140, 150]
    blocks_movement: true
    ground_offset: 0
    obstacle_depth_y: 10.0
hotspots: []
""",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.load_scene(path=scene_yaml)

    # Drawing ID was auto-assigned
    drawing = ctx.scene.scenery.drawings[0]
    assert drawing.id is not None
    assert drawing.id.startswith("static_img_object_")

    graphics_scene = QGraphicsScene()
    manager = SceneDrawingManager(scene=graphics_scene, context=ctx)
    manager.update_drawings(scene_height=720.0)

    assert len(manager.items) == 1
    item = manager.items[drawing.id]
    assert item.drawing_id == drawing.id
    assert item.obstacle_gizmo is not None

    # Visibility toggle
    manager.set_visible(visible=False)
    assert not item.isVisible()
    manager.set_visible(visible=True)
    assert item.isVisible()

    # Selection sync
    manager.sync_selection(item_id=drawing.id)
    assert item.isSelected()
    manager.sync_selection(item_id="other_id")
    assert not item.isSelected()


def test_scene_drawing_manager_drag_commit(qapp: object, tmp_path: Path) -> None:
    """Verify SceneDrawingManager commits position changes to DocumentContext."""
    scene_yaml = tmp_path / "test_scene_drag.yaml"
    scene_yaml.write_text(
        """
id: test_drag
player:
  start_point: [400, 100]
  walkbox:
    vertices:
    - [100, 50]
    - [700, 50]
    - [700, 150]
    - [100, 150]
scenery:
  drawings:
  - id: prop_1
    type: static_img_object
    image: "prop.png"
    drawbox:
    - [200, 100]
    - [250, 180]
    ground_offset: 0
hotspots: []
""",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.load_scene(path=scene_yaml)

    graphics_scene = QGraphicsScene()
    manager = SceneDrawingManager(scene=graphics_scene, context=ctx)
    manager.update_drawings(scene_height=720.0)

    # Simulate commit: dx = +20, dy = +10 (downwards in Qt -> -10 in Game)
    manager._handle_drawing_committed(drawing_id="prop_1", dx=20.0, dy=10.0)

    updated_drawing = ctx.get_drawing(drawing_id="prop_1")
    assert updated_drawing is not None
    assert updated_drawing.drawbox.bottom_left.x == 220.0  # type: ignore[union-attr]
    assert updated_drawing.drawbox.bottom_left.y == 90.0  # type: ignore[union-attr]

    # Verify undo restores initial position
    ctx.undo_stack.undo()
    assert updated_drawing.drawbox.bottom_left.x == 200.0  # type: ignore[union-attr]
    assert updated_drawing.drawbox.bottom_left.y == 100.0  # type: ignore[union-attr]

    # Verify redo reapplies displacement
    ctx.undo_stack.redo()
    assert updated_drawing.drawbox.bottom_left.x == 220.0  # type: ignore[union-attr]
    assert updated_drawing.drawbox.bottom_left.y == 90.0  # type: ignore[union-attr]
