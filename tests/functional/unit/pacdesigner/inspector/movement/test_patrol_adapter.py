"""Unit tests for PatrolWaypointsAdapter."""

from unittest.mock import MagicMock

from pacdesigner.inspector.coordinate_list_widget import CoordinateListAdapterProtocol
from pacdesigner.inspector.movement.patrol_adapter import PatrolWaypointsAdapter
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def _create_context_with_patrol_drawing() -> tuple[DocumentContext, MovingImageDrawingModel]:
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="npc_guard",
        image="guard.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=32, y=32)),
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=10, y=15), PixelPoint(x=50, y=55), PixelPoint(x=90, y=95)],
            mode="loop",
        ),
    )
    context.scene.scenery.drawings = [drawing]
    return context, drawing


def test_patrol_adapter_coordinates_and_min() -> None:
    """Verify PatrolWaypointsAdapter gets coordinates and enforces min_coordinates of 2."""
    context, drawing = _create_context_with_patrol_drawing()
    adapter = PatrolWaypointsAdapter(context=context, drawing_id="npc_guard")

    assert isinstance(adapter, CoordinateListAdapterProtocol)
    assert adapter.min_coordinates() == 2
    assert adapter.get_coordinates() == [(10, 15), (50, 55), (90, 95)]


def test_patrol_adapter_update_and_connect_changed() -> None:
    """Verify in-memory updates and signal connection."""
    context, drawing = _create_context_with_patrol_drawing()
    adapter = PatrolWaypointsAdapter(context=context, drawing_id="npc_guard")

    slot_mock = MagicMock()
    adapter.connect_changed(slot=slot_mock)

    adapter.update_coordinate(index=1, coord=(77, 88))
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.waypoints[1].x == 77
    assert drawing.movement.waypoints[1].y == 88
    slot_mock.assert_called_once()


def test_patrol_adapter_commands_undo_redo() -> None:
    """Verify atomic command creation for move, insert, delete, and reorder with Undo/Redo."""
    context, drawing = _create_context_with_patrol_drawing()
    adapter = PatrolWaypointsAdapter(context=context, drawing_id="npc_guard")

    # Move command
    adapter.create_move_command(index=0, old_coord=(10, 15), new_coord=(25, 30))
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.waypoints[0].x == 25
    context.undo_stack.undo()
    assert drawing.movement.waypoints[0].x == 10

    # Insert command
    adapter.create_insert_command(index=1, coord=(33, 33))
    assert len(drawing.movement.waypoints) == 4
    assert drawing.movement.waypoints[1].x == 33
    context.undo_stack.undo()
    assert len(drawing.movement.waypoints) == 3

    # Delete command
    adapter.create_delete_command(index=1, deleted_coord=(50, 55))
    assert len(drawing.movement.waypoints) == 2
    assert drawing.movement.waypoints[1].x == 90
    context.undo_stack.undo()
    assert len(drawing.movement.waypoints) == 3

    # Reorder command
    adapter.create_reorder_command(from_index=0, to_index=1)
    assert drawing.movement.waypoints[0].x == 50
    assert drawing.movement.waypoints[1].x == 10
    context.undo_stack.undo()
    assert drawing.movement.waypoints[0].x == 10
