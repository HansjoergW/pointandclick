"""Unit tests for SceneTransitionCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.events.scene import SceneChangedEvent, SceneChangeRequestedEvent
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.viewport_coordinator.virtual_width = 800
    view.viewport_coordinator.virtual_height = 600
    view.config.player_start_position = (100.0, 100.0)
    view.player.position = Point(x=100.0, y=100.0)
    view.camera_controller = MagicMock()
    view.viewport_coordinator.world_camera = MagicMock()
    view.audio_coordinator = MagicMock()
    view.cutscene_runner = MagicMock()
    return view


def test_scene_coordinator_change_scene_with_explicit_pos(mock_view: MagicMock) -> None:
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(view=mock_view, event_bus=mock_bus)
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.scenery.world_bounds = Dimension(width=1600.0, height=600.0)
    mock_scene.initial_cutscene = None
    mock_view.scene_manager.load_scene.return_value = mock_scene
    mock_view.scene_manager.current_scene = None

    target_pos = Point(x=250.0, y=150.0)
    coord.change_scene(target_scene="wide_street", player_pos=target_pos)

    mock_view.scene_manager.load_scene.assert_called_once_with(scene_id="wide_street")
    mock_view.player.set_position.assert_called_with(position=target_pos)
    mock_view.camera_controller.set_bounds.assert_called_once_with(world_size=Dimension(width=1600.0, height=600.0))
    mock_view.camera_controller.set_target.assert_called_once_with(target=mock_view.player)
    mock_view.audio_coordinator.apply_scene_audio.assert_not_called()
    mock_bus.publish.assert_called_once_with(
        event=SceneChangedEvent(
            old_scene_id=None,
            new_scene_id="wide_street",
            scene=mock_scene,
        )
    )


def test_scene_coordinator_triggers_initial_cutscene(mock_view: MagicMock) -> None:
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(view=mock_view, event_bus=mock_bus)
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = "intro"
    mock_scene.cutscenes = {"intro": ["step1", "step2"]}
    mock_view.scene_manager.load_scene.return_value = mock_scene

    coord.change_scene(target_scene="intro_room")
    mock_view.cutscene_runner.start_cutscene.assert_called_once_with(cutscene_id="intro", steps=["step1", "step2"])


def test_scene_coordinator_subscribes_to_scene_change_requested(mock_view: MagicMock) -> None:
    event_bus = EventBus()
    _coord = SceneTransitionCoordinator(view=mock_view, event_bus=event_bus)
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    mock_view.scene_manager.load_scene.return_value = mock_scene
    mock_view.scene_manager.current_scene = None

    event_bus.publish(
        event=SceneChangeRequestedEvent(
            target_scene="courtyard",
            player_pos=Point(x=50.0, y=60.0),
        )
    )
    mock_view.scene_manager.load_scene.assert_called_once_with(scene_id="courtyard")
