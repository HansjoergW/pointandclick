"""End-to-End test for UC-FW-006: Walkbox Clamping, Obstacle Detour Pathfinding & Autonomous Movement."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import patch_scene_in_sandbox


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-006")
def test_walkbox_clamping_pathfinding_and_movement(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-006: Player clamps out-of-bounds clicks, detours blocking obstacles, and triggers scene entrance.

    Steps:
    1. Patch sandbox scene_primary with a blocks_movement=True obstacle and boot GameplayAppDriver.
    2. Click above walkbox top edge (300, 280) and verify target clamps onto walkbox boundary.
    3. Click opposite side of blocking obstacle (300, 55) and verify A* detour arrival.
    4. Advance 45 frames and verify autonomous patrol_entity and ellipse_entity movement.
    5. Click exit_to_secondary hotspot and verify transition to scene_secondary at EntranceModel (520, 75).
    """
    assets_dir, make_driver = gameplay_driver_factory

    def _inject_obstacle(scene_data: dict[str, Any]) -> None:
        scenery = scene_data.setdefault("scenery", {})
        drawings = scenery.setdefault("drawings", [])
        drawings.append(
            {
                "type": "static_img_object",
                "image": "objects/static_box.png",
                "ground_offset": 0,
                "blocks_movement": True,
                "drawbox": [[380, 40], [420, 70]],
            }
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_inject_obstacle)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Click out-of-bounds (300, 280) and verify walkbox boundary clamping")
    driver.click_world(x=300.0, y=280.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert driver.player_position.y <= 115.5

    driver.step("Step 2: Click (300, 55) across blocking obstacle and verify A* detour arrival")
    driver.click_world(x=300.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert abs(driver.player_position.x - 300.0) <= 5.0
    assert abs(driver.player_position.y - 55.0) <= 5.0

    driver.step("Step 3: Advance 45 frames and verify autonomous patrol and ellipse NPC movement")
    patrol_before = driver.get_entity_position(entity_id="patrol_entity")
    ellipse_before = driver.get_entity_position(entity_id="ellipse_entity")
    driver.advance_frames(count=45)
    patrol_after = driver.get_entity_position(entity_id="patrol_entity")
    ellipse_after = driver.get_entity_position(entity_id="ellipse_entity")
    assert patrol_after != patrol_before
    assert ellipse_after != ellipse_before

    driver.step("Step 4: Click exit_to_secondary hotspot and verify EntranceModel spawn in scene_secondary")
    driver.click_hotspot(hotspot_id="exit_to_secondary")
    driver.advance_until(predicate=lambda d: d.current_scene_id == "scene_secondary", timeout_s=8.0)
    assert driver.current_scene_id == "scene_secondary"
    assert abs(driver.player_position.x - 520.0) <= 5.0
    assert abs(driver.player_position.y - 75.0) <= 5.0
