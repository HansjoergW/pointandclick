"""Unit tests for DrawingInspector and InspectorPanel integration."""

from pathlib import Path

import pytest

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.inspector_panel import InspectorPanel
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-001", hash="b5eda")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-002", hash="66c9b")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-003", hash="cb39f")
def test_drawing_inspector_refresh_and_mutations(qapp: object, tmp_path: Path) -> None:
    """Verify DrawingInspector form controls initialize correctly and update DocumentContext."""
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
  drawings:
  - id: lantern_main
    type: static_img_object
    image: "objects/lantern.png"
    drawbox:
    - [100, 50]
    - [140, 150]
    blocks_movement: true
    ground_offset: 5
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
    assert inspector._ground_offset_spin.value() == 5
    assert inspector._blocks_movement_check.isChecked()
    assert inspector._obstacle_depth_spin.value() == 12.0

    # Test spinbox changes propagate to context
    inspector._ground_offset_spin.setValue(10)
    drawing = ctx.get_drawing(drawing_id="lantern_main")
    assert drawing is not None
    assert drawing.ground_offset == 10

    inspector._blocks_movement_check.setChecked(False)
    assert not drawing.blocks_movement

    inspector._obstacle_depth_spin.setValue(18.0)
    assert drawing.obstacle_depth_y == 18.0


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
  walkbox:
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
    drawbox:
    - [50, 50]
    - [80, 80]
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
    from pacframework.core.navigation.geometry import BoundingBox, Point
    from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=BoundingBox(bottom_left=Point(x=0.0, y=0.0), top_right=Point(x=40.0, y=80.0)),
        movement=StationaryMovementConfig(position=Point(x=20.0, y=40.0)),
    )
    ctx.scene.scenery.drawings = [drawing]

    inspector = DrawingInspector(drawing_id="guard", context=ctx)
    assert isinstance(inspector._movement_subwidget, StationaryMovementSection)

    drawing.movement = PatrolMovementConfig(waypoints=[Point(x=0.0, y=0.0), Point(x=100.0, y=0.0)])
    inspector.refresh()
    assert isinstance(inspector._movement_subwidget, PatrolMovementSection)
