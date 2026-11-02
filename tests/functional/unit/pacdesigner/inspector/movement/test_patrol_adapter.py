"""Unit tests for PatrolWaypointsAdapter."""

from unittest.mock import MagicMock

from pacdesigner.inspector.coordinate_list_widget import CoordinateListAdapterProtocol
from pacdesigner.inspector.movement.patrol_adapter import PatrolWaypointsAdapter
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def _create_context_with_patrol_drawing() -> tuple[DocumentContext, MovingImageDrawingModel]:
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="npc_guard",
        image="guard.png",
        drawbox=BoundingBox(bottom_left=Point(x=0.0, y=0.0), top_right=Point(x=32.0, y=32.0)),
        movement=PatrolMovementConfig(
            waypoints=[Point(x=10.0, y=15.0), Point(x=50.0, y=55.0), Point(x=90.0, y=95.0)],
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
    assert adapter.get_coordinates() == [(10.0, 15.0), (50.0, 55.0), (90.0, 95.0)]


def test_patrol_adapter_update_and_connect_changed() -> None:
    """Verify in-memory updates and signal connection."""
    context, drawing = _create_context_with_patrol_drawing()
    adapter = PatrolWaypointsAdapter(context=context, drawing_id="npc_guard")

    slot_mock = MagicMock()
    adapter.connect_changed(slot=slot_mock)

    adapter.update_coordinate(index=1, coord=(77.0, 88.0))
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.waypoints[1].x == 77.0
    assert drawing.movement.waypoints[1].y == 88.0
    slot_mock.assert_called_once()


def test_patrol_adapter_commands_undo_redo() -> None:
    """Verify atomic command creation for move, insert, delete, and reorder with Undo/Redo."""
    context, drawing = _create_context_with_patrol_drawing()
    adapter = PatrolWaypointsAdapter(context=context, drawing_id="npc_guard")

    # Move command
    adapter.create_move_command(index=0, old_coord=(10.0, 15.0), new_coord=(25.0, 30.0))
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.waypoints[0].x == 25.0
    context.undo_stack.undo()
    assert drawing.movement.waypoints[0].x == 10.0

    # Insert command
    adapter.create_insert_command(index=1, coord=(33.0, 33.0))
    assert len(drawing.movement.waypoints) == 4
    assert drawing.movement.waypoints[1].x == 33.0
    context.undo_stack.undo()
    assert len(drawing.movement.waypoints) == 3

    # Delete command
    adapter.create_delete_command(index=1, deleted_coord=(50.0, 55.0))
    assert len(drawing.movement.waypoints) == 2
    assert drawing.movement.waypoints[1].x == 90.0
    context.undo_stack.undo()
    assert len(drawing.movement.waypoints) == 3

    # Reorder command
    adapter.create_reorder_command(from_index=0, to_index=1)
    assert drawing.movement.waypoints[0].x == 50.0
    assert drawing.movement.waypoints[1].x == 10.0
    context.undo_stack.undo()
    assert drawing.movement.waypoints[0].x == 10.0
