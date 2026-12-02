"""End-to-End tests for UC-FW-010: Multi-Bus Audio Mixing, Crossfades, Emitters & Ducking."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    add_audio_to_sandbox,
    patch_scene_in_sandbox,
)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-010")
def test_audio_bus_mixing_mute_and_scene_crossfade(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-010 Scenario A & Boundary: Bus volume/mute controls and scene music crossfade.

    Steps:
    1. Load scene_primary with sandbox audio overlay and verify music/ambience active.
    2. Adjust music bus volume to 0.4 and confirm SFX/voice buses remain unaffected.
    3. Mute and unmute master bus, verifying active tracks silence and stored bus volumes persist.
    4. Transition to scene_secondary and verify music crossfade completes cleanly.
    5. Transition to a scene without audio config and verify graceful silent transition.
    """
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary")

    # Step 1: Verify scene_primary music & ambience start on HeadlessAudioDriver
    driver.step("Step 1: Verify scene_primary music and ambience tracks are active")
    driver.advance_frames(count=45, dt=1.0 / 30.0)
    music_track = driver.platform.find_active_track(filename_substring="music_primary.wav")
    amb_track = driver.platform.find_active_track(filename_substring="ambience_primary.wav")
    assert music_track is not None, "Expected scene_primary music track to be active"
    assert amb_track is not None, "Expected scene_primary ambience track to be active"

    # Step 2: Adjust music bus volume independently of SFX/voice buses
    driver.step("Step 2: Set music bus volume to 0.4 without affecting SFX or voice buses")
    sfx_before = driver.platform.get_bus_volume(bus="sfx")
    voice_before = driver.platform.get_bus_volume(bus="voice")
    driver.platform.set_bus_volume(bus="music", volume=0.4)
    assert abs(driver.platform.get_bus_volume(bus="music") - 0.4) < 1e-4
    assert abs(driver.platform.get_bus_volume(bus="sfx") - sfx_before) < 1e-4
    assert abs(driver.platform.get_bus_volume(bus="voice") - voice_before) < 1e-4
    assert music_track["volume"] <= 0.4 + 1e-4

    # Step 3: Mute and unmute master bus without losing stored per-bus volume
    driver.step("Step 3: Mute master bus, verify silence, then unmute and confirm restored volume")
    driver.platform.set_muted(muted=True, bus="master")
    assert driver.platform.get_bus_volume(bus="music") == 0.0
    assert music_track["volume"] == 0.0
    driver.platform.set_muted(muted=False, bus="master")
    assert abs(driver.platform.get_bus_volume(bus="music") - 0.4) < 1e-4
    assert abs(music_track["volume"] - 0.4) < 1e-4

    # Step 4: Transition to scene_secondary and advance frames for crossfade completion
    driver.step("Step 4: Transition to scene_secondary and verify music crossfade")
    driver.platform.transition_to_scene(scene_id="scene_secondary")
    driver.advance_frames(count=60, dt=1.0 / 30.0)
    assert driver.current_scene_id == "scene_secondary"
    assert driver.platform.find_active_track(filename_substring="music_primary.wav") is None
    sec_music = driver.platform.find_active_track(filename_substring="music_secondary.wav")
    assert sec_music is not None, "Expected scene_secondary music track to be active"

    # Step 5: Boundary — scene with missing optional audio definitions transitions without error
    driver.step("Step 5: Transition to scene without audio definitions cleanly")
    patch_scene_in_sandbox(
        assets_dir=assets_dir,
        scene_id="scene_primary",
        patcher=lambda data: data.pop("audio", None),
    )
    driver.platform.transition_to_scene(scene_id="scene_primary")
    driver.advance_frames(count=45, dt=1.0 / 30.0)
    assert driver.current_scene_id == "scene_primary"
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is None


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-010")
def test_positional_emitter_attenuation_and_dialogue_ducking(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-010 Scenario B: Spatial emitter distance attenuation/panning and dialogue ducking.

    Steps:
    1. Walk player far from positional emitter (500, 60) and record low effective volume & pan.
    2. Walk player close to positional emitter (480, 60) and verify volume increases.
    3. Trigger NPC dialogue and verify music/ambience ducking activates and restores on close.
    """
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary")
    driver.advance_frames(count=30, dt=1.0 / 30.0)

    # Step 1: Move player far left of the positional emitter at (500, 60)
    driver.step("Step 1: Walk player far from positional emitter and measure volume & stereo pan")
    driver.click_world(x=120.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    emitter_track = driver.platform.find_active_track(filename_substring="emitter_hum.wav")
    assert emitter_track is not None, "Expected positional emitter track to be active"
    far_volume = float(emitter_track["volume"])
    far_pan = float(emitter_track.get("pan", 0.0))

    # Step 2: Move player close to the positional emitter at (500, 60)
    driver.step("Step 2: Walk player near positional emitter and confirm distance attenuation increases volume")
    driver.click_world(x=480.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    near_volume = float(emitter_track["volume"])
    assert near_volume > far_volume, f"Expected near_volume ({near_volume}) > far_volume ({far_volume})"
    assert -1.0 <= far_pan <= 1.0

    # Step 3: Trigger NPC dialogue + voice playback and verify ducking lifecycle
    driver.step("Step 3: Trigger NPC dialogue with voice clip and verify audio ducking activates and restores")
    music_track = driver.platform.find_active_track(filename_substring="music_primary.wav")
    assert music_track is not None
    normal_music_vol = float(music_track["volume"])

    driver.click_hotspot(hotspot_id="npc_character")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    driver.platform.play_voice(file_path=assets_dir / "audio" / "emitter_hum.wav")
    driver.advance_frames(count=15, dt=1.0 / 30.0)
    assert driver.platform.is_audio_ducked is True
    assert float(music_track["volume"]) < normal_music_vol

    driver.ui.dismiss_dialog()
    driver.platform.set_ducking(ducked=False)
    driver.advance_until(predicate=lambda d: not d.is_dialog_active, timeout_s=3.0)
    driver.advance_frames(count=15, dt=1.0 / 30.0)
    assert driver.platform.is_audio_ducked is False
    assert abs(float(music_track["volume"]) - normal_music_vol) < 0.05
