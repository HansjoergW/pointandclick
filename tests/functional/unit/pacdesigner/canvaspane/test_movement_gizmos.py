"""Unit tests for movement gizmos direct manipulation."""

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.movement_gizmos import EllipseMovementGizmo, PatrolMovementGizmo
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point


@pytest.mark.trace("F-DSN-CANVAS-011")
def test_patrol_gizmo_selection_and_drag() -> None:
    """Verify patrol waypoint selection and dragging."""
    config = PatrolMovementConfig(waypoints=[Point(x=10.0, y=20.0), Point(x=50.0, y=20.0)])
    gizmo = PatrolMovementGizmo(config=config, scene_height=600.0)

    # Waypoint 0 in canvas: (10, 600 - 20 = 580)
    press_evt = CanvasMouseEvent(scene_pos=Point(x=10.0, y=580.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_press(event=press_evt) is True
    assert 0 in gizmo._selected_indices

    # Drag by (+10, -5) -> canvas y becomes 575 -> game y becomes 600 - 575 = 25
    move_evt = CanvasMouseEvent(scene_pos=Point(x=20.0, y=575.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_move(event=move_evt) is True
    assert config.waypoints[0].x == 20.0
    assert config.waypoints[0].y == 25.0

    # Release
    release_evt = CanvasMouseEvent(scene_pos=Point(x=20.0, y=575.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_release(event=release_evt) is True


@pytest.mark.trace("F-DSN-CANVAS-012")
def test_ellipse_gizmo_handles_and_constraints() -> None:
    """Verify ellipse center, altitude, and radii handles with 1D constraints."""
    config = EllipseMovementConfig(
        center=Point(x=100.0, y=100.0),
        radius_x=40.0,
        radius_y=20.0,
    )
    gizmo = EllipseMovementGizmo(config=config, scene_height=600.0, render_y_offset=15.0)

    # Ground center in canvas: (100, 500)
    # Flight center in canvas: (100, 500 - 15 = 485)
    # Rx handle: (140, 485)
    # Ry handle: (100, 505)

    # Click Rx handle at (140, 485)
    rx_press = CanvasMouseEvent(scene_pos=Point(x=140.0, y=485.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_press(event=rx_press) is True
    assert gizmo._active_handle == "rx"

    # Drag Rx horizontally (+10 px) and vertically (+20 px)
    # Because of 1D horizontal constraint, radius_x expands by 10, dy is ignored
    rx_move = CanvasMouseEvent(scene_pos=Point(x=150.0, y=505.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_move(event=rx_move) is True
    assert config.radius_x == 50.0
    assert config.radius_y == 20.0

    gizmo.on_mouse_release(event=rx_move)

    # Click Ry handle at (100, 505)
    ry_press = CanvasMouseEvent(scene_pos=Point(x=100.0, y=505.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_press(event=ry_press) is True
    assert gizmo._active_handle == "ry"

    # Drag Ry (+5 px vertical) -> radius_y becomes 25
    ry_move = CanvasMouseEvent(scene_pos=Point(x=115.0, y=510.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_move(event=ry_move) is True
    assert config.radius_y == 25.0

    gizmo.on_mouse_release(event=ry_move)
