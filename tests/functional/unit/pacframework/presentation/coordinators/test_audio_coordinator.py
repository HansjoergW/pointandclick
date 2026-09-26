"""Unit tests for GameplayAudioCoordinator."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.events.scene import SceneChangedEvent
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.virtual_width = 800
    view.virtual_height = 600
    view.audio = MagicMock()
    view.player.position = Point(x=100.0, y=100.0)
    view.camera_controller.get_position.return_value = Point(x=400.0, y=300.0)
    view._resolve_audio_path.side_effect = lambda path_str: Path(f"/assets/{path_str}")
    return view


def test_audio_coordinator_preload_audio(mock_view: MagicMock) -> None:
    coord = GameplayAudioCoordinator(view=mock_view, event_bus=EventBus())
    mock_view.config.audio.preload_sounds = ["snd1.wav"]
    mock_view.config.audio.ui_click_sound = "click.wav"
    mock_view.config.audio.puzzle_solved_sound = None
    mock_view.config.audio.action_failed_sound = None

    coord.preload_audio()
    mock_view.audio.preload_sounds.assert_called_once_with(
        file_paths=[Path("/assets/snd1.wav"), Path("/assets/click.wav")]
    )


def test_audio_coordinator_apply_scene_audio_with_music_and_ambience(mock_view: MagicMock) -> None:
    coord = GameplayAudioCoordinator(view=mock_view, event_bus=EventBus())
    mock_scene = MagicMock()
    mock_scene.audio.music = "theme.ogg"
    mock_scene.audio.ambience = "wind.ogg"
    mock_scene.audio.emitters = []

    coord.apply_scene_audio(scene=mock_scene)
    mock_view.audio.play_music.assert_called_once_with(
        file_path=Path("/assets/theme.ogg"), loop=True, crossfade_sec=1.0
    )
    mock_view.audio.play_ambience.assert_called_once_with(
        file_path=Path("/assets/wind.ogg"), loop=True, fade_in_sec=1.0
    )
    mock_view.audio.clear_emitters.assert_called_once()


def test_audio_coordinator_update_positional_emitters(mock_view: MagicMock) -> None:
    coord = GameplayAudioCoordinator(view=mock_view, event_bus=EventBus())
    mock_view.scene_section._scenery_renderers = []
    mock_view.scene_manager.entities = {"npc": MagicMock(position=Point(x=200.0, y=100.0))}

    coord.update_positional_emitters()
    mock_view.audio.update_emitters.assert_called_once_with(
        listener_position=Point(x=100.0, y=100.0),
        camera_center_x=400.0,
        half_viewport_width=400.0,
        entity_positions={"npc": Point(x=200.0, y=100.0)},
    )


def test_audio_coordinator_handles_scene_changed_event(mock_view: MagicMock) -> None:
    event_bus = EventBus()
    _coord = GameplayAudioCoordinator(view=mock_view, event_bus=event_bus)
    mock_scene = MagicMock()
    mock_scene.audio.music = "reactive_theme.ogg"
    mock_scene.audio.ambience = None
    mock_scene.audio.emitters = []

    event_bus.publish(
        event=SceneChangedEvent(
            old_scene_id="old_room",
            new_scene_id="new_room",
            scene=mock_scene,
        )
    )

    mock_view.audio.play_music.assert_called_once_with(
        file_path=Path("/assets/reactive_theme.ogg"), loop=True, crossfade_sec=1.0
    )
