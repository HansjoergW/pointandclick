"""Unit tests for audio handling in PACGameplayView."""

from collections.abc import Generator
from pathlib import Path

import arcade
import pytest

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.audio_config import AudioConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig
from pacframework.core.events import SceneChangeRequestedEvent
from pacframework.core.navigation.geometry import Polygon
from pacframework.core.scene.models import HotspotModel
from pacframework.presentation.views.gameplay_view import PACGameplayView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "support" / "resources"


@pytest.fixture(scope="module")
def shared_window() -> Generator[arcade.Window, None, None]:
    """Provide a single shared arcade.Window for all tests in this module."""
    win = arcade.Window(width=640, height=360, visible=False)
    yield win
    win.close()


@pytest.fixture
def audio_driver() -> HeadlessAudioDriver:
    """Fixture providing a HeadlessAudioDriver."""
    return HeadlessAudioDriver()


@pytest.fixture
def audio_manager(audio_driver: HeadlessAudioDriver) -> AudioManager:
    """Fixture providing an AudioManager backed by HeadlessAudioDriver."""
    return AudioManager(
        driver=audio_driver,
        master_volume=1.0,
        music_volume=0.8,
        ambience_volume=0.6,
        sfx_volume=0.9,
        ui_volume=0.7,
        voice_volume=1.0,
    )


@pytest.fixture
def audio_game_config() -> PACGameConfig:
    """Config with audio paths configured."""
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_spritesheet=assets_path / "sprites" / "player" / "player_sheet.png",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        audio=AudioConfig(
            ui_click_sound="audio/ui/click.wav",
            puzzle_solved_sound="audio/jingles/puzzle_solved.wav",
            action_failed_sound="audio/jingles/cannot_do.wav",
            preload_sounds=["audio/custom_sfx.wav"],
        ),
        window=WindowConfig(width=640, height=360, title="Test Adventure"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(
            starting_scene="scene_primary",
            initial_items=["key_secondary"],
            fallback_use_item_payload="fallback_text",
        ),
    )


def test_gameplay_view_audio_preload_on_setup(
    shared_window: arcade.Window,
    audio_game_config: PACGameConfig,
    audio_manager: AudioManager,
    audio_driver: HeadlessAudioDriver,
) -> None:
    """Verify PACGameplayView preloads configured sounds into audio driver on setup()."""
    view = GameEnvironmentBuilder.create(config=audio_game_config).with_audio(audio=audio_manager).build()
    assert isinstance(view, PACGameplayView)
    shared_window.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    preloaded = [p.name for p in audio_driver.preloaded_sounds]
    assert "click.wav" in preloaded
    assert "puzzle_solved.wav" in preloaded
    assert "cannot_do.wav" in preloaded
    assert "custom_sfx.wav" in preloaded


def test_gameplay_view_scene_transition_stops_music_if_unconfigured(
    shared_window: arcade.Window,
    audio_game_config: PACGameConfig,
    audio_manager: AudioManager,
    audio_driver: HeadlessAudioDriver,
) -> None:
    """Verify scene transition stops/fades out music if the target scene defines no music track."""
    view = GameEnvironmentBuilder.create(config=audio_game_config).with_audio(audio=audio_manager).build()
    shared_window.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    # Start music explicitly
    audio_manager.play_music(file_path="audio/music/mystery.wav", volume=1.0)
    assert audio_manager.current_music is not None

    # Transition to scene_secondary which has no music configured
    from pacframework.core.events import SceneChangeRequestedEvent

    view.event_bus.publish(event=SceneChangeRequestedEvent(target_scene="scene_secondary"))

    # Music should be set to fading out or stopped
    assert audio_manager.current_music is None
    assert len(audio_manager._fading_out_tracks) > 0

    # Advance fade out
    audio_manager.update(dt=1.5)
    assert len(audio_manager._fading_out_tracks) == 0


def test_gameplay_view_fallback_item_plays_failure_sound(
    shared_window: arcade.Window,
    audio_game_config: PACGameConfig,
    audio_manager: AudioManager,
    audio_driver: HeadlessAudioDriver,
) -> None:
    """Verify using an invalid item on a hotspot triggers action_failed_sound on SFX bus."""
    view = GameEnvironmentBuilder.create(config=audio_game_config).with_audio(audio=audio_manager).build()
    shared_window.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    hotspot = HotspotModel(
        id="test_door",
        name="Door",
        polygon=Polygon.model_validate([[0.0, 0.0], [50.0, 0.0], [50.0, 50.0], [0.0, 50.0]]),
        actions={"use_item_valid_key": "door_unlocked"},
    )

    # Use incompatible item key_secondary
    view.interaction_coordinator.handle_hotspot_action(hotspot=hotspot, selected_item_id="key_secondary")

    # Verify failure sound was played
    played_files = [rec["file_path"].name for rec in audio_driver.played_history]
    assert "cannot_do.wav" in played_files


def test_ink_play_jingle_event_with_ducking(
    shared_window: arcade.Window,
    audio_game_config: PACGameConfig,
    audio_manager: AudioManager,
    audio_driver: HeadlessAudioDriver,
) -> None:
    """Verify PLAY_JINGLE event triggers SFX and ducking on BGM."""
    view = GameEnvironmentBuilder.create(config=audio_game_config).with_audio(audio=audio_manager).build()
    shared_window.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    # Start music
    audio_manager.play_music(file_path="audio/music/mystery.wav", volume=1.0)
    h = audio_manager.current_music.player_handle  # type: ignore[union-attr]
    assert pytest.approx(audio_driver.active_handles[h]["volume"]) == 0.8

    # Trigger PLAY_JINGLE event with alias
    view.narrative_coordinator.handle_ink_event(event_name="PLAY_JINGLE", event_arg="puzzle_solved")

    # Verify sound played
    played_files = [rec["file_path"].name for rec in audio_driver.played_history]
    assert "puzzle_solved.wav" in played_files

    # Ducking is active
    assert audio_manager._is_ducked is True
    audio_manager.update(dt=0.5)
    # Music volume ducked
    assert pytest.approx(audio_driver.active_handles[h]["volume"], abs=0.05) == 0.32


def test_scene_emitters_lifecycle_in_gameplay_view(
    shared_window: arcade.Window,
    audio_game_config: PACGameConfig,
    audio_manager: AudioManager,
    audio_driver: HeadlessAudioDriver,
) -> None:
    """Verify scene-level audio emitters are registered, updated, and cleared on scene change."""
    view = GameEnvironmentBuilder.create(config=audio_game_config).with_audio(audio=audio_manager).build()
    shared_window.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    # Manually attach an emitter to scene_primary
    from pacframework.core.audio.models import AudioEmitterModel
    from pacframework.core.navigation.geometry import Point

    emitter_model = AudioEmitterModel(
        id="fountain",
        file="audio/ambience/fountain.wav",
        position=Point(x=200.0, y=100.0),
        min_distance=50.0,
        max_distance=300.0,
        volume=1.0,
    )
    if view.scene_manager.current_scene:
        from pacframework.core.scene.models import SceneAudioConfig

        if not view.scene_manager.current_scene.audio:
            view.scene_manager.current_scene.audio = SceneAudioConfig()
        view.scene_manager.current_scene.audio.emitters = [emitter_model]
        view.audio_coordinator.apply_scene_audio(scene=view.scene_manager.current_scene)

    assert audio_manager.get_emitter(emitter_id="fountain") is not None

    # Update view
    view.player.set_position(position=Point(x=200.0, y=100.0))
    view.on_update(delta_time=0.016)
    emitter = audio_manager.get_emitter(emitter_id="fountain")
    assert emitter is not None
    assert emitter.is_playing is True

    # Trigger change scene to scene_secondary -> fountain emitter should be cleared
    view.event_bus.publish(event=SceneChangeRequestedEvent(target_scene="scene_secondary"))
    assert audio_manager.get_emitter(emitter_id="fountain") is None


def test_ink_start_stop_emitter_events(
    shared_window: arcade.Window,
    audio_game_config: PACGameConfig,
    audio_manager: AudioManager,
) -> None:
    """Verify Ink narrative events START_EMITTER and STOP_EMITTER control playback."""
    from pacframework.core.audio.models import AudioEmitterModel
    from pacframework.core.navigation.geometry import Point

    view = GameEnvironmentBuilder.create(config=audio_game_config).with_audio(audio=audio_manager).build()
    shared_window.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    emitter_model = AudioEmitterModel(
        id="radio",
        file="audio/sfx/radio.wav",
        position=Point(x=100.0, y=100.0),
    )
    emitter = audio_manager.register_emitter(emitter=emitter_model)
    assert emitter.is_playing is False

    # Dispatch START_EMITTER
    view.narrative_coordinator.handle_ink_event(event_name="START_EMITTER", event_arg="radio")
    assert emitter.is_playing is True

    # Dispatch STOP_EMITTER
    view.narrative_coordinator.handle_ink_event(event_name="STOP_EMITTER", event_arg="radio")
    assert emitter.is_playing is False
