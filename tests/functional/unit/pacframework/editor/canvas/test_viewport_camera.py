"""Unit tests for pacframework.editor.canvas.viewport_camera."""

import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.editor.canvas.viewport_camera import EditorCamera


def test_viewport_camera_initial_state() -> None:
    """Verifies default properties of EditorCamera."""
    cam = EditorCamera(viewport_width=1280.0, viewport_height=720.0)
    assert cam.pan_x == 0.0
    assert cam.pan_y == 0.0
    assert cam.zoom == 1.0
    assert cam.viewport_width == 1280.0
    assert cam.viewport_height == 720.0


def test_viewport_camera_pan_operations() -> None:
    """Verifies panning by delta and explicit set_pan."""
    cam = EditorCamera()
    cam.pan_by(dx=50.0, dy=-25.0)
    assert cam.pan_x == 50.0
    assert cam.pan_y == -25.0

    cam.set_pan(pan=Point(x=100.0, y=200.0))
    assert cam.pan_x == 100.0
    assert cam.pan_y == 200.0

    cam.reset_view()
    assert cam.pan_x == 0.0
    assert cam.pan_y == 0.0
    assert cam.zoom == 1.0


def test_viewport_camera_screen_to_world_and_back() -> None:
    """Verifies roundtrip coordinate transformation."""
    cam = EditorCamera()
    cam.set_pan(pan=Point(x=100.0, y=50.0))
    # zoom = 2.0
    cam.zoom_at(factor=2.0, screen_x=0.0, screen_y=0.0)
    assert cam.zoom == 2.0

    orig_world_x, orig_world_y = 350.0, 150.0
    screen_x, screen_y = cam.world_to_screen(world_x=orig_world_x, world_y=orig_world_y)
    calc_world_x, calc_world_y = cam.screen_to_world(screen_x=screen_x, screen_y=screen_y)

    assert pytest.approx(orig_world_x) == calc_world_x
    assert pytest.approx(orig_world_y) == calc_world_y


def test_viewport_camera_zoom_constraints() -> None:
    """Verifies that zooming respects min_zoom and max_zoom bounds."""
    cam = EditorCamera(min_zoom=0.5, max_zoom=3.0)
    # Try zooming out below min
    cam.zoom_at(factor=0.1, screen_x=500.0, screen_y=300.0)
    assert cam.zoom == 0.5

    # Try zooming in beyond max
    cam.zoom_at(factor=10.0, screen_x=500.0, screen_y=300.0)
    assert cam.zoom == 3.0
