"""Unit tests for GameplayAudioCoordinator."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.events.scene import SceneChangedEvent
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator


@pytest.fixture
def mock_context(tmp_path: Path) -> MagicMock:
    ctx = MagicMock()
    ctx.config.assets_dir = tmp_path
    ctx.config.virtual_width = 800
    ctx.config.virtual_height = 600
    ctx.config.audio.preload_sounds = ["snd1.wav"]
    ctx.config.audio.ui_click_sound = "click.wav"
    ctx.config.audio.puzzle_solved_sound = None
    ctx.config.audio.action_failed_sound = None
    ctx.config.resolve_asset_path.side_effect = lambda *, path_str: tmp_path / path_str
    ctx.config.resolve_scene_asset_path.side_effect = lambda *, asset_path, scene_bundle_dir=None: (
        tmp_path / str(asset_path)
    )
    ctx.scene_manager.current_scene_bundle_dir = None
    ctx.player.position = Point(x=100.0, y=100.0)
    ctx.scene_manager.entities = {"npc": MagicMock(position=Point(x=200.0, y=100.0))}
    return ctx


@pytest.fixture
def mock_camera_controller() -> MagicMock:
    cam = MagicMock()
    cam.get_position.return_value = Point(x=400.0, y=300.0)
    return cam


@pytest.mark.constraint("F-FW-AUDIO-002-C-003", hash="12ebe")
def test_audio_coordinator_preload_audio(
    mock_context: MagicMock, mock_camera_controller: MagicMock, tmp_path: Path
) -> None:
    coord = GameplayAudioCoordinator(
        context=mock_context,
        event_bus=EventBus(),
        camera_controller=mock_camera_controller,
        drawing_position_provider=lambda: {},
    )

    coord.preload_audio()
    mock_context.audio.preload_sounds.assert_called_once_with(
        file_paths=[tmp_path / "snd1.wav", tmp_path / "click.wav"]
    )


@pytest.mark.feature("F-FW-AUDIO-002", hash="027ba")
@pytest.mark.constraint("F-FW-AUDIO-002-C-001", hash="d7d20")
@pytest.mark.constraint("F-FW-AUDIO-002-C-002", hash="ba8ad")
def test_audio_coordinator_apply_scene_audio_with_music_and_ambience(
    mock_context: MagicMock, mock_camera_controller: MagicMock, tmp_path: Path
) -> None:
    coord = GameplayAudioCoordinator(
        context=mock_context,
        event_bus=EventBus(),
        camera_controller=mock_camera_controller,
        drawing_position_provider=lambda: {},
    )
    mock_scene = MagicMock()
    mock_scene.audio.music = "theme.ogg"
    mock_scene.audio.ambience = "wind.ogg"
    mock_scene.audio.emitters = []

    coord.apply_scene_audio(scene=mock_scene)
    mock_context.audio.play_music.assert_called_once_with(
        file_path=tmp_path / "theme.ogg", loop=True, crossfade_sec=1.0
    )
    mock_context.audio.play_ambience.assert_called_once_with(
        file_path=tmp_path / "wind.ogg", loop=True, fade_in_sec=1.0
    )
    mock_context.audio.clear_emitters.assert_called_once()


def test_audio_coordinator_update_positional_emitters(
    mock_context: MagicMock, mock_camera_controller: MagicMock
) -> None:
    coord = GameplayAudioCoordinator(
        context=mock_context,
        event_bus=EventBus(),
        camera_controller=mock_camera_controller,
        drawing_position_provider=lambda: {"fountain": Point(x=350.0, y=200.0)},
    )

    coord.update_positional_emitters()
    mock_context.audio.update_emitters.assert_called_once_with(
        listener_position=Point(x=100.0, y=100.0),
        camera_center_x=400.0,
        half_viewport_width=400.0,
        entity_positions={
            "npc": Point(x=200.0, y=100.0),
            "fountain": Point(x=350.0, y=200.0),
        },
    )


def test_audio_coordinator_handles_scene_changed_event(
    mock_context: MagicMock, mock_camera_controller: MagicMock, tmp_path: Path
) -> None:
    event_bus = EventBus()
    _coord = GameplayAudioCoordinator(
        context=mock_context,
        event_bus=event_bus,
        camera_controller=mock_camera_controller,
        drawing_position_provider=lambda: {},
    )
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

    mock_context.audio.play_music.assert_called_once_with(
        file_path=tmp_path / "reactive_theme.ogg", loop=True, crossfade_sec=1.0
    )
