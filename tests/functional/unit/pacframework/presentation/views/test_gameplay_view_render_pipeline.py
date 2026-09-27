"""Unit tests for GameplayRenderPipeline."""

from unittest.mock import MagicMock

import pytest

from pacframework.presentation.views.gameplay_view_render_pipeline import GameplayRenderPipeline


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.viewport_coordinator.world_camera = MagicMock()
    view.viewport_coordinator.gui_camera = MagicMock()
    view.scene_section = MagicMock()
    view.ui_manager = MagicMock()
    return view


def test_render_pipeline_executes_all_passes(mock_view: MagicMock) -> None:
    pipeline = GameplayRenderPipeline(view=mock_view)
    pipeline.render()

    mock_view.clear.assert_called_once()
    mock_view.viewport_coordinator.world_camera.use.assert_called_once()
    mock_view.scene_section.on_draw.assert_called_once()
    mock_view.viewport_coordinator.gui_camera.use.assert_called_once()
    mock_view.ui_manager.draw.assert_called_once()


def test_render_pipeline_handles_none_cameras(mock_view: MagicMock) -> None:
    mock_view.viewport_coordinator.world_camera = None
    mock_view.viewport_coordinator.gui_camera = None
    pipeline = GameplayRenderPipeline(view=mock_view)

    pipeline.render()

    mock_view.clear.assert_called_once()
    mock_view.scene_section.on_draw.assert_called_once()
    mock_view.ui_manager.draw.assert_called_once()
