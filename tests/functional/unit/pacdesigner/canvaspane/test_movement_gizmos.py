"""Unit tests for movement gizmos direct manipulation."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.movement_gizmos import EllipseMovementGizmo, PatrolMovementGizmo
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


def _create_mock_context() -> MagicMock:
    ctx = MagicMock()
    ctx.scene.height = 600.0
    ctx.scene.player.start_point = PixelPoint(x=100, y=100)
    ctx.scene.player.entrances = {
        "door_a": EntranceModel(position=PixelPoint(x=50, y=50), direction="left", initial_action=None)
    }
    return ctx


@pytest.mark.feature("F-DSN-CANVAS-006", hash="4cbe4")
@pytest.mark.constraint("F-DSN-CANVAS-006-C-001", hash="c080c")
@pytest.mark.constraint("F-DSN-CANVAS-006-C-002", hash="80271")
@pytest.mark.trace("F-DSN-CANVAS-011")
@pytest.mark.spec("F-DSN-CANVAS-011-C-005", "F-DSN-CANVAS-011-C-006", "F-DSN-CANVAS-011-C-007")
def test_patrol_gizmo_selection_and_drag() -> None:
    """Verify patrol waypoint selection and dragging."""
    config = PatrolMovementConfig(waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=50, y=20)])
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
@pytest.mark.spec("F-DSN-CANVAS-012-C-002")
def test_ellipse_gizmo_handles_and_constraints() -> None:
    """Verify ellipse center, altitude, and radii handles with 1D constraints."""
    config = EllipseMovementConfig(
        center=PixelPoint(x=100, y=100),
        radius_x=40,
        radius_y=20,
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


def test_movement_gizmos_rendering_and_nudge() -> None:
    """Exercise draw_guide, draw_edit_handles, and nudge on movement gizmos."""
    ctx = _create_mock_context()

    # Patrol Gizmo
    patrol_cfg = PatrolMovementConfig(
        waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=50, y=80), PixelPoint(x=100, y=20)], mode="pingpong"
    )
    patrol_gizmo = PatrolMovementGizmo(config=patrol_cfg, scene_height=600.0, drawing_id="patrol_draw", context=ctx)
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    p = QPainter(img)
    patrol_gizmo.draw_guide(painter=p)
    patrol_gizmo.draw_edit_handles(painter=p)
    p.end()

    # Patrol select and nudge
    press_wp = CanvasMouseEvent(scene_pos=Point(x=10.0, y=580.0), button=Qt.MouseButton.LeftButton)
    patrol_gizmo.on_mouse_press(event=press_wp)
    assert patrol_gizmo.nudge(dx=2.0, dy=2.0) is True
    assert ctx.push_command.called

    # Ellipse Gizmo
    ctx.push_command.reset_mock()
    ellipse_cfg = EllipseMovementConfig(center=PixelPoint(x=100, y=100), radius_x=30, radius_y=15)
    ellipse_gizmo = EllipseMovementGizmo(
        config=ellipse_cfg, scene_height=600.0, render_y_offset=20.0, drawing_id="ellipse_draw", context=ctx
    )
    p2 = QPainter(img)
    ellipse_gizmo.draw_guide(painter=p2)
    ellipse_gizmo.draw_edit_handles(painter=p2)
    p2.end()

    # Ellipse nudge
    assert ellipse_gizmo.nudge(dx=5.0, dy=-5.0) is True
    assert ctx.push_command.called


def test_patrol_gizmo_multi_select_and_drag_shift() -> None:
    """Exercise Shift multi-selection, drag, and release on PatrolMovementGizmo."""
    ctx = _create_mock_context()
    cfg = PatrolMovementConfig(waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=50, y=20)])
    gizmo = PatrolMovementGizmo(config=cfg, scene_height=600.0, drawing_id="patrol_test", context=ctx)

    # Click outside to clear
    evt_miss = CanvasMouseEvent(scene_pos=Point(x=300.0, y=300.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_press(event=evt_miss) is False

    # Shift-click waypoint 0
    evt_shift0 = CanvasMouseEvent(
        scene_pos=Point(x=10.0, y=580.0), button=Qt.MouseButton.LeftButton, modifiers=Qt.KeyboardModifier.ShiftModifier
    )
    assert gizmo.on_mouse_press(event=evt_shift0) is True

    # Shift-click waypoint 1
    evt_shift1 = CanvasMouseEvent(
        scene_pos=Point(x=50.0, y=580.0), button=Qt.MouseButton.LeftButton, modifiers=Qt.KeyboardModifier.ShiftModifier
    )
    assert gizmo.on_mouse_press(event=evt_shift1) is True
    assert len(gizmo._selected_indices) == 2

    # Move both
    move_evt = CanvasMouseEvent(scene_pos=Point(x=55.0, y=585.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_mouse_move(event=move_evt) is True

    # Release
    assert gizmo.on_mouse_release(event=move_evt) is True
    assert ctx.push_command.called

    # Shift-click again to deselect waypoint 0
    assert gizmo.on_mouse_press(event=evt_shift0) is True
    assert 0 not in gizmo._selected_indices
