"""Functional tests for PatrolGizmo and waypoint manipulation."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QGraphicsScene

from pacdesigner.canvas.items.gizmos.movement.patrol_gizmo import PatrolGizmo
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point


@pytest.mark.feature("F-DSN-CANVAS-006", hash="4cbe4")
@pytest.mark.constraint("F-DSN-CANVAS-006-C-001", hash="c080c")
def test_patrol_gizmo_builds_handles_and_renders_path(qtbot) -> None:
    """Verify PatrolGizmo builds handles corresponding to waypoints and maps coordinates with inverted-Y."""
    scene = QGraphicsScene()
    config = PatrolMovementConfig(
        waypoints=[
            Point(x=100.0, y=100.0),
            Point(x=200.0, y=150.0),
            Point(x=300.0, y=100.0),
        ],
        mode="loop",
    )
    gizmo = PatrolGizmo(
        drawing_id="guard",
        config=config,
        scene_height=600.0,
    )
    scene.addItem(gizmo.as_graphics_item())

    assert len(gizmo._handles) == 3
    # Check inverted-Y on first handle: 600 - 100 = 500
    assert gizmo._handles[0].pos() == QPointF(100.0, 500.0)
    assert gizmo._handles[1].pos() == QPointF(200.0, 450.0)
    assert gizmo._handles[2].pos() == QPointF(300.0, 500.0)


def test_patrol_handle_drag_updates_config_and_commits(qtbot) -> None:
    """Verify dragging handle updates config point and emits on_waypoint_commit upon mouse release."""
    commit_mock = MagicMock()
    config = PatrolMovementConfig(
        waypoints=[Point(x=50.0, y=50.0), Point(x=150.0, y=50.0)],
        mode="pingpong",
    )
    gizmo = PatrolGizmo(
        drawing_id="npc",
        config=config,
        scene_height=500.0,
        on_waypoint_commit=commit_mock,
    )
    scene = QGraphicsScene()
    scene.addItem(gizmo.as_graphics_item())

    handle = gizmo._handles[0]
    # Simulate move
    handle.setPos(QPointF(60.0, 430.0))  # 500 - 430 = 70.0 game Y
    assert config.waypoints[0].x == 60.0
    assert config.waypoints[0].y == 70.0

    # Simulate commit
    assert handle._on_committed is not None
    handle._on_committed(0, QPointF(50.0, 450.0), QPointF(60.0, 430.0))
    commit_mock.assert_called_once()
    _, kwargs = commit_mock.call_args
    assert kwargs["drawing_id"] == "npc"
    old_wps = kwargs["old_waypoints"]
    new_wps = kwargs["new_waypoints"]
    assert old_wps[0].x == 50.0
    assert old_wps[0].y == 50.0
    assert new_wps[0].x == 60.0
    assert new_wps[0].y == 70.0


def test_patrol_gizmo_translation(qtbot) -> None:
    """Verify translate_trajectory translates all waypoints rigidly."""
    config = PatrolMovementConfig(
        waypoints=[Point(x=10.0, y=20.0), Point(x=30.0, y=40.0)],
        mode="loop",
    )
    gizmo = PatrolGizmo(
        drawing_id="patrol_1",
        config=config,
        scene_height=400.0,
    )
    gizmo.translate_trajectory(delta_x=15.0, delta_y=-5.0)

    assert config.waypoints[0].x == 25.0
    assert config.waypoints[0].y == 15.0
    assert config.waypoints[1].x == 45.0
    assert config.waypoints[1].y == 35.0


def test_patrol_handle_event_acceptance(qtbot) -> None:
    """Verify WaypointHandleItem accepts left-click mouse press and release events."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QGraphicsSceneMouseEvent

    config = PatrolMovementConfig(
        waypoints=[Point(x=50.0, y=50.0), Point(x=150.0, y=50.0)],
        mode="loop",
    )
    gizmo = PatrolGizmo(
        drawing_id="npc",
        config=config,
        scene_height=500.0,
    )
    handle = gizmo._handles[0]
    assert handle.acceptedMouseButtons() == Qt.MouseButton.LeftButton

    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setButton(Qt.MouseButton.LeftButton)
    press_event.ignore()
    handle.mousePressEvent(press_event)
    assert press_event.isAccepted()

    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    release_event.setButton(Qt.MouseButton.LeftButton)
    release_event.ignore()
    handle.mouseReleaseEvent(release_event)
    assert release_event.isAccepted()
