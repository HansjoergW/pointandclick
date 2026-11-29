"""Unit tests for GameplayViewportCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.presentation.coordinators.viewport_coordinator import GameplayViewportCoordinator
from pacframework.presentation.viewport import ViewportRect


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.config.window_width = 800
    view.config.window_height = 600
    view.window = None
    view.camera_controller.get_position.return_value = Point(x=400.0, y=300.0)
    view.camera_controller.get_zoom.return_value = 1.0
    return view


def test_viewport_coordinator_init(mock_view: MagicMock) -> None:
    coord = GameplayViewportCoordinator(
        window=mock_view.window,
        config=mock_view.config,
        camera_controller=mock_view.camera_controller,
        virtual_width=800,
        virtual_height=600,
    )
    assert coord.virtual_width == 800
    assert coord.virtual_height == 600
    assert isinstance(coord.viewport_rect, ViewportRect)
    assert coord.world_camera is None
    assert coord.gui_camera is None


@pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-002-C-003", hash="f421f")
@pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-004-C-003", hash="b36e1")
def test_viewport_coordinator_screen_to_world_and_gui(mock_view: MagicMock) -> None:
    coord = GameplayViewportCoordinator(
        window=mock_view.window,
        config=mock_view.config,
        camera_controller=mock_view.camera_controller,
        virtual_width=800,
        virtual_height=600,
    )
    # Viewport matches window exactly (800x600, scale=1.0)
    # Center (400, 300) should project to world center (400, 300)
    world_x, world_y = coord.screen_to_world(screen_x=400.0, screen_y=300.0)
    gui_x, gui_y = coord.screen_to_gui(screen_x=400.0, screen_y=300.0)

    assert pytest.approx(world_x) == 400.0
    assert pytest.approx(world_y) == 300.0
    assert pytest.approx(gui_x) == 400.0
    assert pytest.approx(gui_y) == 300.0


def test_viewport_coordinator_update_cameras(mock_view: MagicMock) -> None:
    coord = GameplayViewportCoordinator(
        window=mock_view.window,
        config=mock_view.config,
        camera_controller=mock_view.camera_controller,
        virtual_width=800,
        virtual_height=600,
    )
    mock_camera = MagicMock()
    coord.world_camera = mock_camera

    coord.update_cameras(delta_time=0.016)

    mock_view.camera_controller.update.assert_called_once_with(dt=0.016)
    assert mock_camera.position == (400.0, 300.0)
