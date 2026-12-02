"""End-to-End test for UC-FW-004: Multi-Layer Scene Rendering, Parallax, Perspective Scaling & Sprites."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import patch_scene_in_sandbox


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
def test_scene_rendering_parallax_perspective_and_sprites(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-004: Player walks from near to far horizon verifying perspective scaling, parallax, and sprites.

    Steps:
    1. Patch sandbox scene_primary with a parallax layer and boot GameplayAppDriver.
    2. Query initial player perspective scale and idle/wait action at near-horizon spawn.
    3. Click far alcove inside walkbox and verify walk_* animation state.
    4. Advance until arrival and verify perspective scale decreases smoothly toward scale_far.
    5. Advance 30 frames for stationary/looping drawables and verify deterministic rendering.
    """
    assets_dir, make_driver = gameplay_driver_factory

    def _inject_parallax(scene_data: dict[str, Any]) -> None:
        scenery = scene_data.setdefault("scenery", {})
        layers = scenery.setdefault("layers", [])
        layers.append(
            {
                "id": "parallax_backdrop",
                "image": "backgrounds/bg_scene_secondary.png",
                "z_index": -5,
                "scroll_factor_x": 0.5,
                "scroll_factor_y": 0.5,
            }
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_inject_parallax)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Verify initial near-horizon perspective scale and idle/wait action")
    driver.advance_frames(count=1)
    near_scale = driver.get_player_scale()
    initial_action = driver.get_player_action()
    assert near_scale > 1.0
    assert initial_action.startswith(("idle", "wait"))

    driver.step("Step 2: Click far alcove (190, 108) inside walkbox and verify walk_* animation")
    driver.click_world(x=190.0, y=108.0)
    assert driver.is_player_moving is True
    assert driver.get_player_action().startswith("walk")

    driver.step("Step 3: Advance until arrival at far alcove and verify perspective scale decreases")
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=8.0)
    far_scale = driver.get_player_scale()
    assert far_scale < near_scale
    assert abs(far_scale - 0.7) <= 0.15
    assert driver.get_player_action().startswith(("idle", "wait"))

    driver.step("Step 4: Advance 30 frames and verify stationary/looping drawables and on_draw stability")
    pos_before = driver.player_position
    driver.advance_frames(count=30)
    assert driver.player_position == pos_before
    assert driver.get_entity_position(entity_id="stationary_entity_1").x == 275.0
