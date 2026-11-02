"""Tests for pacdesigner movement trajectory commands."""

from unittest.mock import MagicMock

from pacdesigner.commands.movement_commands import (
    ModifyEllipseGeometryCommand,
    ModifyPatrolModeCommand,
    ModifyPatrolWaypointsCommand,
    TranslateTrajectoryCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def test_modify_patrol_waypoints_command_redo_and_undo() -> None:
    """Verify ModifyPatrolWaypointsCommand applies and reverts waypoint modifications."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=BoundingBox(bottom_left=Point(x=10.0, y=10.0), top_right=Point(x=50.0, y=50.0)),
        movement=PatrolMovementConfig(
            waypoints=[Point(x=10.0, y=10.0), Point(x=100.0, y=10.0)],
        ),
    )
    context.scene.scenery.drawings = [drawing]
    drawing_changed_mock = MagicMock()
    context.drawing_changed.connect(drawing_changed_mock)

    old_wps = [Point(x=10.0, y=10.0), Point(x=100.0, y=10.0)]
    new_wps = [Point(x=20.0, y=20.0), Point(x=150.0, y=30.0)]

    cmd = ModifyPatrolWaypointsCommand(
        context=context,
        drawing_id="guard",
        old_waypoints=old_wps,
        new_waypoints=new_wps,
    )

    cmd.redo()
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.waypoints[0].x == 20.0
    assert drawing.movement.waypoints[0].y == 20.0
    drawing_changed_mock.assert_called_with("guard")

    cmd.undo()
    assert drawing.movement.waypoints[0].x == 10.0
    assert drawing.movement.waypoints[0].y == 10.0


def test_modify_patrol_mode_command_redo_and_undo() -> None:
    """Verify ModifyPatrolModeCommand applies and reverts patrol traversal mode."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=BoundingBox(bottom_left=Point(x=10.0, y=10.0), top_right=Point(x=50.0, y=50.0)),
        movement=PatrolMovementConfig(
            waypoints=[Point(x=10.0, y=10.0), Point(x=100.0, y=10.0)],
            mode="loop",
        ),
    )
    context.scene.scenery.drawings = [drawing]
    drawing_changed_mock = MagicMock()
    context.drawing_changed.connect(drawing_changed_mock)

    cmd = ModifyPatrolModeCommand(
        context=context,
        drawing_id="guard",
        old_mode="loop",
        new_mode="pingpong",
    )

    cmd.redo()
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.mode == "pingpong"
    drawing_changed_mock.assert_called_with("guard")

    cmd.undo()
    assert drawing.movement.mode == "loop"


def test_modify_ellipse_geometry_command_redo_and_undo() -> None:
    """Verify ModifyEllipseGeometryCommand applies and reverts ellipse geometry."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="bat",
        image="bat.png",
        drawbox=BoundingBox(bottom_left=Point(x=10.0, y=10.0), top_right=Point(x=50.0, y=50.0)),
        movement=EllipseMovementConfig(
            center=Point(x=100.0, y=100.0),
            radius_x=50.0,
            radius_y=25.0,
            render_y_offset=15.0,
        ),
    )
    context.scene.scenery.drawings = [drawing]

    cmd = ModifyEllipseGeometryCommand(
        context=context,
        drawing_id="bat",
        old_center=Point(x=100.0, y=100.0),
        new_center=Point(x=120.0, y=110.0),
        old_radius_x=50.0,
        new_radius_x=80.0,
        old_radius_y=25.0,
        new_radius_y=40.0,
        old_render_y_offset=15.0,
        new_render_y_offset=30.0,
    )

    cmd.redo()
    assert drawing.movement is not None
    assert isinstance(drawing.movement, EllipseMovementConfig)
    assert drawing.movement.center.x == 120.0
    assert drawing.movement.radius_x == 80.0
    assert drawing.movement.render_y_offset == 30.0

    cmd.undo()
    assert drawing.movement.center.x == 100.0
    assert drawing.movement.radius_x == 50.0
    assert drawing.movement.render_y_offset == 15.0


def test_translate_trajectory_command_redo_and_undo() -> None:
    """Verify TranslateTrajectoryCommand rigidly translates patrol and ellipse coordinates."""
    context = DocumentContext()
    patrol_drawing = MovingImageDrawingModel(
        id="patrol_entity",
        image="p.png",
        drawbox=BoundingBox(bottom_left=Point(x=0.0, y=0.0), top_right=Point(x=10.0, y=10.0)),
        movement=PatrolMovementConfig(
            waypoints=[Point(x=10.0, y=20.0), Point(x=30.0, y=40.0)],
        ),
    )
    ellipse_drawing = MovingImageDrawingModel(
        id="ellipse_entity",
        image="e.png",
        drawbox=BoundingBox(bottom_left=Point(x=0.0, y=0.0), top_right=Point(x=10.0, y=10.0)),
        movement=EllipseMovementConfig(
            center=Point(x=50.0, y=60.0),
            radius_x=20.0,
            radius_y=10.0,
        ),
    )
    context.scene.scenery.drawings = [patrol_drawing, ellipse_drawing]

    # Test patrol translate
    cmd_patrol = TranslateTrajectoryCommand(
        context=context,
        drawing_id="patrol_entity",
        delta_x=15.0,
        delta_y=25.0,
    )
    cmd_patrol.redo()
    assert patrol_drawing.movement is not None
    assert isinstance(patrol_drawing.movement, PatrolMovementConfig)
    assert patrol_drawing.movement.waypoints[0].x == 25.0
    assert patrol_drawing.movement.waypoints[0].y == 45.0
    cmd_patrol.undo()
    assert patrol_drawing.movement.waypoints[0].x == 10.0
    assert patrol_drawing.movement.waypoints[0].y == 20.0

    # Test ellipse translate
    cmd_ellipse = TranslateTrajectoryCommand(
        context=context,
        drawing_id="ellipse_entity",
        delta_x=10.0,
        delta_y=-5.0,
    )
    cmd_ellipse.redo()
    assert ellipse_drawing.movement is not None
    assert isinstance(ellipse_drawing.movement, EllipseMovementConfig)
    assert ellipse_drawing.movement.center.x == 60.0
    assert ellipse_drawing.movement.center.y == 55.0
    cmd_ellipse.undo()
    assert ellipse_drawing.movement.center.x == 50.0
    assert ellipse_drawing.movement.center.y == 60.0
