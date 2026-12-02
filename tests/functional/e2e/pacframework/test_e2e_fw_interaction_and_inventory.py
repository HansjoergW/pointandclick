"""End-to-End tests for UC-FW-007: Hotspot priority, inventory pickup, item-on-hotspot, and commands."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    patch_scene_in_sandbox,
    write_ink_story_in_sandbox,
)

from pacframework.presentation.commands import TogglePauseCommand


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-007")
def test_hotspot_inventory_and_command_dispatch(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-007: Wrong item vs matching pickup, visible_if hiding, and built-in command dispatch."""
    assets_dir, create_driver = gameplay_driver_factory

    story_path = assets_dir / "story" / "main_story.json"
    story_data = json.loads(story_path.read_text(encoding="utf-8"))
    story_text = json.dumps(story_data).replace("ADD_ITEM(gem_ring)", "ADD_ITEM(item_collectible)")
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=json.loads(story_text))

    patch_scene_in_sandbox(
        assets_dir=assets_dir,
        scene_id="scene_primary",
        patcher=lambda data: data["hotspots"].append(
            {
                "id": "disabled_hotspot",
                "name": "Disabled Hotspot",
                "enabled": False,
                "polygon": [[480, 70], [544, 70], [544, 190], [480, 190]],
                "actions": {"look": "Should never trigger."},
            }
        ),
    )

    driver = create_driver(initial_items=["key_secondary"])

    # Scenario A: Wrong Item on Hotspot & Selection Reset
    driver.step("Step 1: Select key_secondary in DefaultInventoryUI")
    driver.ui.select_inventory_item(item_id="key_secondary")
    assert driver.ui.selected_inventory_item == "key_secondary"

    driver.step("Step 2: Click door_primary with wrong item and verify refusal dialogue + selection reset")
    driver.click_hotspot(hotspot_id="door_primary")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    assert driver.is_dialog_active is True
    assert driver.ui.selected_inventory_item is None

    driver.step("Step 3: Dismiss modal refusal dialogue and verify gameplay resumes")
    driver.ui.dismiss_dialog()
    assert driver.is_dialog_active is False

    driver.step("Step 4: Click pickup_hotspot to collect item_collectible and flip visible_if")
    driver.click_hotspot(hotspot_id="pickup_hotspot")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    driver.ui.dismiss_dialog()
    driver.advance_until(predicate=lambda d: not d.ui.is_cutscene_active, timeout_s=5.0)
    assert "item_collectible" in driver.inventory_items

    driver.step("Step 5: Verify hidden pickup_hotspot is skipped when clicking its world coordinates")
    driver.click_world(x=400.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    assert driver.is_dialog_active is False
    assert driver.ui.is_cutscene_active is False

    # Scenario B: Built-In Command Dispatch
    driver.step("Step 6: Dispatch TogglePauseCommand and verify pause modal toggles cleanly")
    driver.ui.dispatch_command(command=TogglePauseCommand())
    assert driver.ui.is_menu_open is True
    assert driver.current_scene_id == "scene_primary"

    driver.ui.press_key(key_name="ESCAPE")
    assert driver.ui.is_menu_open is False
