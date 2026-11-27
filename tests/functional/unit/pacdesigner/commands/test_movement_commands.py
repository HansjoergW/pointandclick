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
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def test_modify_patrol_waypoints_command_redo_and_undo() -> None:
    """Verify ModifyPatrolWaypointsCommand applies and reverts waypoint modifications."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=10, y=10), PixelPoint(x=100, y=10)],
        ),
    )
    context.scene.scenery.drawings = [drawing]
    drawing_changed_mock = MagicMock()
    context.drawing_changed.connect(drawing_changed_mock)

    old_wps = [PixelPoint(x=10, y=10), PixelPoint(x=100, y=10)]
    new_wps = [PixelPoint(x=20, y=20), PixelPoint(x=150, y=30)]

    cmd = ModifyPatrolWaypointsCommand(
        context=context,
        drawing_id="guard",
        old_waypoints=old_wps,
        new_waypoints=new_wps,
    )

    cmd.redo()
    assert drawing.movement is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.waypoints[0].x == 20
    assert drawing.movement.waypoints[0].y == 20
    drawing_changed_mock.assert_called_with("guard")

    cmd.undo()
    assert drawing.movement.waypoints[0].x == 10
    assert drawing.movement.waypoints[0].y == 10


def test_modify_patrol_mode_command_redo_and_undo() -> None:
    """Verify ModifyPatrolModeCommand applies and reverts patrol traversal mode."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="guard",
        image="guard.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=10, y=10), PixelPoint(x=100, y=10)],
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
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
        movement=EllipseMovementConfig(
            center=PixelPoint(x=100, y=100),
            radius_x=50,
            radius_y=25,
            render_y_offset=15,
        ),
    )
    context.scene.scenery.drawings = [drawing]

    cmd = ModifyEllipseGeometryCommand(
        context=context,
        drawing_id="bat",
        old_center=PixelPoint(x=100, y=100),
        new_center=PixelPoint(x=120, y=110),
        old_radius_x=50,
        new_radius_x=80,
        old_radius_y=25,
        new_radius_y=40,
        old_render_y_offset=15,
        new_render_y_offset=30,
    )

    cmd.redo()
    assert drawing.movement is not None
    assert isinstance(drawing.movement, EllipseMovementConfig)
    assert drawing.movement.center.x == 120
    assert drawing.movement.radius_x == 80
    assert drawing.movement.render_y_offset == 30

    cmd.undo()
    assert drawing.movement.center.x == 100
    assert drawing.movement.radius_x == 50
    assert drawing.movement.render_y_offset == 15


def test_translate_trajectory_command_redo_and_undo() -> None:
    """Verify TranslateTrajectoryCommand rigidly translates patrol and ellipse coordinates."""
    context = DocumentContext()
    patrol_drawing = MovingImageDrawingModel(
        id="patrol_entity",
        image="p.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=10, y=10)),
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=30, y=40)],
        ),
    )
    ellipse_drawing = MovingImageDrawingModel(
        id="ellipse_entity",
        image="e.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=10, y=10)),
        movement=EllipseMovementConfig(
            center=PixelPoint(x=50, y=60),
            radius_x=20,
            radius_y=10,
        ),
    )
    context.scene.scenery.drawings = [patrol_drawing, ellipse_drawing]

    # Test patrol translate
    cmd_patrol = TranslateTrajectoryCommand(
        context=context,
        drawing_id="patrol_entity",
        delta_x=15,
        delta_y=25,
    )
    cmd_patrol.redo()
    assert patrol_drawing.movement is not None
    assert isinstance(patrol_drawing.movement, PatrolMovementConfig)
    assert patrol_drawing.movement.waypoints[0].x == 25
    assert patrol_drawing.movement.waypoints[0].y == 45
    cmd_patrol.undo()
    assert patrol_drawing.movement.waypoints[0].x == 10
    assert patrol_drawing.movement.waypoints[0].y == 20

    # Test ellipse translate
    cmd_ellipse = TranslateTrajectoryCommand(
        context=context,
        drawing_id="ellipse_entity",
        delta_x=10,
        delta_y=-5,
    )
    cmd_ellipse.redo()
    assert ellipse_drawing.movement is not None
    assert isinstance(ellipse_drawing.movement, EllipseMovementConfig)
    assert ellipse_drawing.movement.center.x == 60
    assert ellipse_drawing.movement.center.y == 55
    cmd_ellipse.undo()
    assert ellipse_drawing.movement.center.x == 50
    assert ellipse_drawing.movement.center.y == 60
