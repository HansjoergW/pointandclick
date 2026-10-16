"""Integration test for scene drawing manager, movement gizmos, and inspector."""

from PySide6.QtWidgets import QGraphicsScene

from pacdesigner.canvas.items.gizmos.movement.ellipse_gizmo import EllipseGizmo
from pacdesigner.canvas.items.gizmos.movement.patrol_gizmo import PatrolGizmo
from pacdesigner.canvas.scene_drawing_manager import SceneDrawingManager
from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def test_scene_drawing_manager_creates_and_syncs_gizmos(qtbot) -> None:
    """Verify SceneDrawingManager creates movement gizmos and synchronizes selection."""
    scene = QGraphicsScene()
    context = DocumentContext()

    bat = MovingImageDrawingModel(
        id="bat",
        image="bat.png",
        drawbox=BoundingBox(bottom_left=Point(x=100, y=100), top_right=Point(x=150, y=150)),
        movement=EllipseMovementConfig(
            center=Point(x=200, y=200),
            radius_x=60,
            radius_y=30,
        ),
    )
    guard = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=BoundingBox(bottom_left=Point(x=300, y=100), top_right=Point(x=350, y=150)),
        movement=PatrolMovementConfig(
            waypoints=[Point(x=300, y=100), Point(x=500, y=100)],
        ),
    )
    context.scene.scenery.drawings = [bat, guard]

    manager = SceneDrawingManager(scene=scene, context=context)
    manager.update_drawings(scene_height=800.0)

    assert "bat" in manager.gizmos
    assert isinstance(manager.gizmos["bat"], EllipseGizmo)
    assert "guard" in manager.gizmos
    assert isinstance(manager.gizmos["guard"], PatrolGizmo)

    # Sync selection
    manager.sync_selection(item_id="bat")
    assert manager.gizmos["bat"]._is_selected is True
    assert manager.gizmos["guard"]._is_selected is False


def test_drawing_inspector_integrates_movement_sub_widget(qtbot) -> None:
    """Verify DrawingInspector instantiates and embeds movement section."""
    context = DocumentContext()
    bat = MovingImageDrawingModel(
        id="flying_bat",
        image="bat.png",
        drawbox=BoundingBox(bottom_left=Point(x=50, y=50), top_right=Point(x=100, y=100)),
        movement=EllipseMovementConfig(
            center=Point(x=100, y=100),
            radius_x=40,
            radius_y=20,
        ),
    )
    context.scene.scenery.drawings = [bat]

    inspector = DrawingInspector(drawing_id="flying_bat", context=context)
    assert inspector._movement_section_widget is not None
