"""Unit tests for CameraController presentation layer tracking and viewport clamping."""

import pytest

from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.presentation.camera_controller import CameraController


def test_camera_controller_initialization_and_clamp() -> None:
    """Verifies camera center initialization and clamping within world bounds."""
    camera = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=1920, height=1080),
        lerp_speed=5.0,
    )

    pos = camera.get_position()
    assert pos.x == 320
    assert pos.y == 180
    assert camera.get_zoom() == 1.0


def test_camera_controller_snap_to() -> None:
    """Verifies immediate repositioning with bounds clamping."""
    camera = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=1920, height=1080),
    )

    camera.snap_to(position=Point(x=1000, y=500))
    pos = camera.get_position()
    assert pos.x == 1000
    assert pos.y == 500

    # Test clamping beyond boundary
    camera.snap_to(position=Point(x=3000, y=2000))
    clamped = camera.get_position()
    assert clamped.x == 1920 - 320
    assert clamped.y == 1080 - 180


def test_camera_controller_target_tracking() -> None:
    """Verifies smooth interpolation towards target."""
    camera = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=1920, height=1080),
        lerp_speed=10.0,
        pixel_snap=False,
    )
    target = Point(x=800, y=400)
    camera.set_target(target=target)

    start_pos = camera.get_position()
    camera.update(dt=0.1)
    new_pos = camera.get_position()

    assert new_pos.x > start_pos.x
    assert new_pos.y > start_pos.y


def test_camera_controller_zoom_controls() -> None:
    """Verifies instant zoom and smooth zoom transitions."""
    camera = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=1920, height=1080),
    )

    camera.set_zoom(zoom=2.0)
    assert camera.get_zoom() == 2.0

    camera.zoom_to(target_zoom=1.5, duration=0.5)
    camera.update(dt=0.5)
    assert round(camera.get_zoom(), 1) == 1.5

    camera.reset_zoom()
    camera.update(dt=1.0)
    assert round(camera.get_zoom(), 1) == 1.0


@pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-003-C-003", hash="c33c2")
def test_camera_controller_view_offset() -> None:
    """Verifies view offset calculation from center to bottom-left."""
    camera = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=1920, height=1080),
    )
    offset = camera.get_view_offset()
    assert offset.x == 0
    assert offset.y == 0
