"""End-to-End test for UC-FW-001: Walkbox navigation, hotspot interaction, and dialogue."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-001")
def test_walk_interact_and_dialogue(gameplay_driver: GameplayAppDriver) -> None:
    """UC-FW-001: Player walks inside walkbox, clicks NPC hotspot, and opens modal dialogue.

    Steps:
    1. Click walkable position in scene_primary and wait for arrival.
    2. Click npc_character hotspot and wait for modal Ink dialogue to activate.
    """
    driver = gameplay_driver

    driver.step("Step 1: Click walkable coordinate (300, 55) inside scene_primary")
    driver.click_world(x=300.0, y=55.0)
    assert driver.is_player_moving is True

    driver.step("Step 2: Advance simulation until player arrives at (300, 55)")
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    assert abs(driver.player_position.x - 300.0) <= 5.0
    assert abs(driver.player_position.y - 55.0) <= 5.0

    driver.step("Step 3: Click npc_character hotspot to walk to NPC and start dialogue")
    driver.click_hotspot(hotspot_id="npc_character")
    assert driver.is_player_moving is True

    driver.step("Step 4: Advance simulation until modal dialogue activates")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    assert driver.is_dialog_active is True
    assert len(driver.active_dialog_text) > 0
