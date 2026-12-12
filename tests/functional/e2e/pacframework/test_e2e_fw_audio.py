"""End-to-End tests for UC-FW-010: Multi-Bus Audio Mixing, Crossfades, Emitters & Ducking."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    add_audio_to_sandbox,
    patch_scene_in_sandbox,
    write_ink_story_in_sandbox,
)


def _build_emitter_ink_story() -> dict[str, Any]:
    """Build compiled Ink v21 story with START_EMITTER and STOP_EMITTER tag events."""
    return {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {
                "stop_npc_emitter": [
                    "^Silencing emitter. ",
                    "#",
                    "^EVENT: STOP_EMITTER(npc_hum)",
                    "/#",
                    "\n",
                    "end",
                    None,
                ],
                "start_npc_emitter": [
                    "^Starting emitter. ",
                    "#",
                    "^EVENT: START_EMITTER(npc_hum)",
                    "/#",
                    "\n",
                    "end",
                    None,
                ],
            },
        ],
        "listDefs": {},
    }


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-010")
def test_audio_bus_mixing_mute_and_scene_crossfade(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-010 Scenario A & Boundary: Bus volume/mute controls, crossfade, and legacy bgm shorthand."""
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary")

    driver.step("Step 1: Verify scene_primary music and ambience tracks are active")
    driver.advance_frames(count=45, dt=1.0 / 30.0)
    music_track = driver.platform.find_active_track(filename_substring="music_primary.wav")
    amb_track = driver.platform.find_active_track(filename_substring="ambience_primary.wav")
    assert music_track is not None
    assert amb_track is not None

    driver.step("Step 2: Set music bus volume to 0.4 without affecting SFX or voice buses")
    sfx_before = driver.platform.get_bus_volume(bus="sfx")
    voice_before = driver.platform.get_bus_volume(bus="voice")
    driver.platform.set_bus_volume(bus="music", volume=0.4)
    assert abs(driver.platform.get_bus_volume(bus="music") - 0.4) < 1e-4
    assert abs(driver.platform.get_bus_volume(bus="sfx") - sfx_before) < 1e-4
    assert abs(driver.platform.get_bus_volume(bus="voice") - voice_before) < 1e-4

    driver.step("Step 3: Mute master bus, verify silence, then unmute and confirm restored volume")
    driver.platform.set_muted(muted=True, bus="master")
    assert driver.platform.get_bus_volume(bus="music") == 0.0
    assert music_track["volume"] == 0.0
    driver.platform.set_muted(muted=False, bus="master")
    assert abs(driver.platform.get_bus_volume(bus="music") - 0.4) < 1e-4
    assert abs(music_track["volume"] - 0.4) < 1e-4

    driver.step("Step 4: Transition to scene_secondary (legacy bgm shorthand) and verify crossfade")
    patch_scene_in_sandbox(
        assets_dir=assets_dir,
        scene_id="scene_secondary",
        patcher=lambda data: data.update({"audio": None, "bgm": "audio/music_secondary.wav"}),
    )
    driver.platform.transition_to_scene(scene_id="scene_secondary")
    driver.advance_frames(count=60, dt=1.0 / 30.0)
    assert driver.current_scene_id == "scene_secondary"
    assert driver.platform.find_active_track(filename_substring="music_primary.wav") is None
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is not None

    driver.step("Step 5: Transition to scene without audio definitions cleanly")

    def _clear_audio(data: dict[str, Any]) -> None:
        data.pop("audio", None)
        data.pop("bgm", None)

    patch_scene_in_sandbox(
        assets_dir=assets_dir,
        scene_id="scene_primary",
        patcher=_clear_audio,
    )
    driver.platform.transition_to_scene(scene_id="scene_primary")
    driver.advance_frames(count=45, dt=1.0 / 30.0)
    assert driver.current_scene_id == "scene_primary"
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is None


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-010")
def test_positional_emitter_attenuation_panning_and_auto_ducking(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-010 Scenario B: Spatial emitter attenuation, directional stereo pan sign, and auto ducking restore."""
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    patch_scene_in_sandbox(
        assets_dir=assets_dir,
        scene_id="scene_primary",
        patcher=lambda data: data["audio"]["emitters"][0].update({"position": [320, 60]}),
    )
    driver = create_driver(starting_scene="scene_primary")
    driver.request_camera_zoom(zoom=1.5, duration=0.0)
    driver.advance_frames(count=30, dt=1.0 / 30.0)

    driver.step("Step 1: Walk player far left of emitter (320, 60) and verify positive right-channel pan")
    driver.click_world(x=80.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=8.0)
    driver.advance_frames(count=30, dt=1.0 / 30.0)
    emitter_track = driver.platform.find_active_track(filename_substring="emitter_hum.wav")
    assert emitter_track is not None
    far_volume = float(emitter_track["volume"])
    left_side_pan = float(emitter_track.get("pan", 0.0))
    assert left_side_pan > 0.0

    driver.step("Step 2: Walk player close to (310, 55) then right (580, 55) to verify attenuation & negative pan")
    driver.click_world(x=310.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    driver.advance_frames(count=20, dt=1.0 / 30.0)
    near_volume = float(emitter_track["volume"])
    assert near_volume > far_volume

    driver.click_world(x=580.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    driver.advance_frames(count=30, dt=1.0 / 30.0)
    right_side_pan = float(emitter_track.get("pan", 0.0))
    assert right_side_pan < 0.0
    assert -1.0 <= right_side_pan < 0.0 < left_side_pan <= 1.0

    driver.step(
        "Step 3: Trigger timed voice ducking and verify automatic restoration without manual set_ducking(False)"
    )
    music_track = driver.platform.find_active_track(filename_substring="music_primary.wav")
    assert music_track is not None
    normal_music_vol = float(music_track["volume"])

    driver.platform.trigger_ducking(duration_sec=0.3, multiplier=0.4)
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    assert driver.platform.is_audio_ducked is True
    assert float(music_track["volume"]) < normal_music_vol

    driver.advance_frames(count=30, dt=1.0 / 30.0)
    assert driver.platform.is_audio_ducked is False
    assert abs(float(music_track["volume"]) - normal_music_vol) < 0.05


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-010")
def test_dynamic_entity_emitter_and_ink_emitter_controls(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-010 Scenario C: Dynamic target_entity_id smoothstep emitter with # START_EMITTER / # STOP_EMITTER."""
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=_build_emitter_ink_story())

    def _add_dynamic_emitter(data: dict[str, Any]) -> None:
        data["audio"]["emitters"].append(
            {
                "id": "npc_hum",
                "file": "audio/music_secondary.wav",
                "bus": "ambience",
                "target_entity_id": "npc_character",
                "min_distance": 30,
                "max_distance": 350,
                "volume": 0.85,
                "loop": True,
                "enable_panning": True,
                "attenuation_model": "smoothstep",
            }
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_add_dynamic_emitter)
    driver = create_driver(starting_scene="scene_primary")
    driver.advance_frames(count=10, dt=1.0 / 30.0)

    driver.step("Step 1: Verify dynamic target_entity_id emitter starts active")
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is not None

    driver.step("Step 2: Trigger # EVENT: STOP_EMITTER(npc_hum) via Ink and verify emitter stops")
    driver.ui.trigger_ink_knot(knot_name="stop_npc_emitter")
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is None
    driver.ui.click_dialog()

    driver.step("Step 3: Trigger # EVENT: START_EMITTER(npc_hum) via Ink and verify emitter restarts")
    driver.ui.trigger_ink_knot(knot_name="start_npc_emitter")
    driver.ui.click_dialog()
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is not None
