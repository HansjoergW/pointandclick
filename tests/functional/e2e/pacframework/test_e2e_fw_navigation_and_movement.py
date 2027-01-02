"""End-to-End tests for UC-FW-006: Walkbox Clamping, Obstacle Detour Pathfinding & Autonomous Movement."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import patch_scene_in_sandbox


def _inject_obstacle_and_loop_patrol(scene_data: dict[str, Any]) -> None:
    """Inject a blocking obstacle inside the walkbox and a loop-mode patrol NPC."""
    scenery = scene_data.setdefault("scenery", {})
    drawings = scenery.setdefault("drawings", [])
    drawings.extend(
        [
            {
                "id": "blocking_crate",
                "type": "static_img_object",
                "image": "objects/static_box.png",
                "anchor_offset_y": 0,
                "blocks_movement": True,
                "position": [320, 42],
                "width": 40,
                "height": 48,
            },
            {
                "id": "loop_patrol_entity",
                "type": "animated_sprite",
                "image": "sprites/animated/patrol_sprite.json",
                "width": 51,
                "height": 51,
                "speed": 35.0,
                "anchor_offset_y": 0,
                "draw_shadow": False,
                "movement": {
                    "type": "patrol",
                    "waypoints": [[100, 60], [160, 60], [130, 75]],
                    "mode": "loop",
                },
            },
        ]
    )


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-006")
def test_walkbox_clamping_obstacle_detour_and_path_replacement(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-006: Walkbox/obstacle clamping, A* detour routing, mid-walk replacement, and 4-way cardinal facing."""
    assets_dir, make_driver = gameplay_driver_factory
    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_inject_obstacle_and_loop_patrol)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Click out-of-bounds (300, 280) and verify walkbox boundary clamping")
    driver.click_world(x=300.0, y=280.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert driver.player_position.y <= 115.5

    driver.step("Step 2: Click inside blocking_crate footprint (320, 42) and verify target clamps outside obstacle")
    driver.click_world(x=320.0, y=42.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert abs(driver.player_position.y - 42.0) > 2.0 or not (300.0 <= driver.player_position.x <= 340.0)

    driver.step("Step 3: Walk from east (370, 42) to west (270, 42) across blocking_crate and verify A* detour")
    driver.click_world(x=370.0, y=42.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    driver.click_world(x=270.0, y=42.0)
    driver.advance_frames(count=2)
    assert driver.get_player_facing() in {"west", "north", "south"}
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert abs(driver.player_position.x - 270.0) <= 5.0

    driver.step(
        "Step 4: Verify mid-walk path replacement and 4-way cardinal Direction updates (west, east, north, south)"
    )
    driver.click_world(x=100.0, y=55.0)
    driver.advance_frames(count=3)
    assert driver.is_player_moving is True
    assert driver.get_player_facing() == "west"
    driver.click_world(x=450.0, y=55.0)
    driver.advance_frames(count=2)
    assert driver.get_player_facing() == "east"
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=8.0)
    assert abs(driver.player_position.x - 450.0) <= 5.0

    driver.click_world(x=450.0, y=78.0)
    driver.advance_frames(count=1)
    assert driver.get_player_facing() == "north"
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=3.0)

    driver.click_world(x=450.0, y=35.0)
    driver.advance_frames(count=1)
    assert driver.get_player_facing() == "south"
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=3.0)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-006")
def test_autonomous_controllers_and_scene_entrance(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-006: Patrol (pingpong + loop), ellipse, stationary playback, and EntranceModel scene spawn."""
    assets_dir, make_driver = gameplay_driver_factory
    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_inject_obstacle_and_loop_patrol)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Advance 45 frames and verify pingpong patrol, loop patrol, ellipse, and stationary entities")
    patrol_before = driver.get_entity_position(entity_id="patrol_entity")
    loop_before = driver.get_entity_position(entity_id="loop_patrol_entity")
    ellipse_before = driver.get_entity_position(entity_id="ellipse_entity")
    stationary_before = driver.get_entity_position(entity_id="stationary_entity_1")

    driver.advance_frames(count=45)

    assert driver.get_entity_position(entity_id="patrol_entity") != patrol_before
    assert driver.get_entity_position(entity_id="loop_patrol_entity") != loop_before
    assert driver.get_entity_position(entity_id="ellipse_entity") != ellipse_before
    assert driver.get_entity_position(entity_id="stationary_entity_1") == stationary_before

    driver.step("Step 2: Click exit_to_secondary hotspot and verify EntranceModel spawn in scene_secondary")
    driver.click_hotspot(hotspot_id="exit_to_secondary")
    driver.advance_until(predicate=lambda d: d.current_scene_id == "scene_secondary", timeout_s=8.0)
    assert driver.current_scene_id == "scene_secondary"
    assert abs(driver.player_position.x - 520.0) <= 5.0
    assert abs(driver.player_position.y - 75.0) <= 5.0


def _inject_multi_walkbox_bridge(scene_data: dict[str, Any]) -> None:
    """Replace scene_primary walkboxes with a main street + conditional bridge + far island."""
    player = scene_data.setdefault("player", {})
    player["start_point"] = [100, 50]
    player["walkboxes"] = [
        {"id": "west_bank", "polygon": [[40, 30], [200, 30], [200, 80], [40, 80]]},
        {
            "id": "drawbridge",
            "polygon": [[200, 40], [320, 40], [320, 70], [200, 70]],
            "enabled_if": "door_unlocked",
        },
        {"id": "east_bank", "polygon": [[320, 30], [500, 30], [500, 80], [320, 80]]},
    ]


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-006")
def test_multi_walkbox_overlap_connectivity_and_conditional_toggling(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-006: Multi-walkbox island clamping when bridge disabled and seamless routing when enabled_if activates."""
    assets_dir, make_driver = gameplay_driver_factory
    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_inject_multi_walkbox_bridge)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: With bridge disabled, clicking east_bank clamps player to west_bank edge (x <= 200)")
    driver.click_world(x=420.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert driver.player_position.x <= 202.0

    driver.step("Step 2: Enable bridge via Ink flag and verify player routes across bridge to east_bank")
    driver.set_story_variable(var_name="door_unlocked", value=True)
    driver.click_world(x=420.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=8.0)
    assert abs(driver.player_position.x - 420.0) <= 5.0
