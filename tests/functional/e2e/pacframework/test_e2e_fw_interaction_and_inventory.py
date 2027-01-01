"""End-to-End tests for UC-FW-007: Hotspot priority, inventory pickup, item-on-hotspot, and commands."""

from __future__ import annotations

import json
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

from pacframework.core.events import HotspotInteractedEvent
from pacframework.presentation.commands import (
    ChangeSceneCommand,
    LoadGameCommand,
    OpenSaveDialogCommand,
    SaveGameCommand,
    TogglePauseCommand,
)


def _patch_interaction_scene(data: dict[str, Any]) -> None:
    """Add disabled, overlapping, audio-prefix, and item-resolution hotspots to scene_primary."""
    data["hotspots"].extend(
        [
            {
                "id": "disabled_hotspot",
                "name": "Disabled Hotspot",
                "enabled": False,
                "polygon": [[480, 70], [544, 70], [544, 190], [480, 190]],
                "actions": {"look": "Should never trigger."},
            },
            {
                "id": "overlap_bottom",
                "name": "Overlap Bottom",
                "polygon": [[100, 140], [160, 140], [160, 200], [100, 200]],
                "actions": {"use": "Bottom hotspot triggered."},
            },
            {
                "id": "overlap_top",
                "name": "Overlap Top",
                "polygon": [[100, 140], [160, 140], [160, 200], [100, 200]],
                "actions": {"use": "Top hotspot triggered."},
            },
            {
                "id": "audio_prefix_hotspot",
                "name": "Audio Bell",
                "polygon": [[170, 140], [220, 140], [220, 200], [170, 200]],
                "actions": {"use": "audio:play_sound:audio/emitter_hum.wav"},
            },
            {
                "id": "item_key_matrix_hotspot",
                "name": "Item Matrix Panel",
                "polygon": [[230, 140], [290, 140], [290, 200], [230, 200]],
                "actions": {
                    "use_item_key_primary": "Matched use_item_<id>",
                    "use_key_secondary": "Matched use_<id>",
                    "use_item_item_token": "Matched use_item_<clean_id>",
                },
            },
            {
                "id": "item_clean_fallback_hotspot",
                "name": "Clean Fallback Panel",
                "polygon": [[300, 140], [360, 140], [360, 200], [300, 200]],
                "actions": {"use_item_token": "Matched use_<clean_id>"},
            },
        ]
    )


def _prepare_interaction_sandbox(*, assets_dir: Path) -> None:
    """Configure audio, Ink pickup item, extra hotspots, and dot-notation item in sandbox."""
    add_audio_to_sandbox(assets_dir=assets_dir)
    story_path = assets_dir / "story" / "main_story.json"
    story_data = json.loads(story_path.read_text(encoding="utf-8"))
    story_text = json.dumps(story_data).replace("ADD_ITEM(gem_ring)", "ADD_ITEM(item_collectible)")
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=json.loads(story_text))
    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_interaction_scene)

    items_path = assets_dir / "data" / "items.json"
    items_data = json.loads(items_path.read_text(encoding="utf-8"))
    items_data["items"].append(
        {
            "id": "item.token",
            "name": "Dot Token",
            "description": "Token with dot notation ID.",
            "icon": "objects/static_box.png",
        }
    )
    items_data["combinations"] = [
        {
            "items": ["key_primary", "item.token"],
            "action": "Combined key and token!",
        }
    ]
    items_path.write_text(json.dumps(items_data, indent=2) + "\n", encoding="utf-8")


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-007")
def test_hotspot_priority_audio_prefix_and_pickup_visibility(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-007: Overlapping priority, audio: prefix, wrong item refusal, and visible_if hiding."""
    assets_dir, create_driver = gameplay_driver_factory
    _prepare_interaction_sandbox(assets_dir=assets_dir)

    driver = create_driver(initial_items=["key_primary", "key_secondary", "item.token"])
    interacted_ids: list[str] = []
    driver.platform.subscribe_event(
        event_type=HotspotInteractedEvent,
        handler=lambda *, event: interacted_ids.append(event.hotspot_id),
    )

    driver.step("Step 1: Click overlapping hotspot region and verify later-defined overlap_top wins")
    driver.click_world(x=130.0, y=170.0)
    assert driver.is_dialog_active is True
    assert "Top hotspot triggered." in driver.active_dialog_text
    assert "overlap_top" in interacted_ids
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False

    driver.step("Step 2: Click audio_prefix_hotspot and verify audio: action dispatches sound")
    tracks_before = len(driver.platform.active_audio_tracks)
    driver.click_hotspot(hotspot_id="audio_prefix_hotspot")
    assert len(driver.platform.active_audio_tracks) > tracks_before

    driver.step("Step 3: Select key_secondary via InventoryLayout click and use on door_primary")
    driver.ui.select_inventory_item(item_id="key_secondary")
    assert driver.ui.selected_inventory_item == "key_secondary"
    driver.click_hotspot(hotspot_id="door_primary")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    assert driver.ui.selected_inventory_item is None
    driver.ui.dismiss_dialog()

    driver.step("Step 4: Click target_entity_id pickup_hotspot to collect item_collectible and flip visible_if")
    driver.click_hotspot(hotspot_id="pickup_hotspot")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    driver.ui.dismiss_dialog()
    driver.advance_until(predicate=lambda d: not d.ui.is_cutscene_active, timeout_s=5.0)
    assert "item_collectible" in driver.inventory_items

    driver.step("Step 5: Verify hidden pickup_hotspot is skipped when clicking its world coordinates")
    driver.click_world(x=400.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    assert driver.is_dialog_active is False


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-007")
def test_item_on_hotspot_resolution_and_builtin_commands(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-007: 4-tier item-on-hotspot action key resolution and built-in GameCommand dispatch."""
    assets_dir, create_driver = gameplay_driver_factory
    _prepare_interaction_sandbox(assets_dir=assets_dir)
    driver = create_driver(initial_items=["key_primary", "key_secondary", "item.token"])

    driver.step("Step 1: Verify use_item_<id>, use_<id>, use_item_<clean_id>, and use_<clean_id> resolution")
    for item_id, hotspot_id, expected_text in [
        ("key_primary", "item_key_matrix_hotspot", "Matched use_item_<id>"),
        ("key_secondary", "item_key_matrix_hotspot", "Matched use_<id>"),
        ("item.token", "item_key_matrix_hotspot", "Matched use_item_<clean_id>"),
        ("item.token", "item_clean_fallback_hotspot", "Matched use_<clean_id>"),
    ]:
        driver.ui.select_inventory_item(item_id=item_id)
        driver.click_hotspot(hotspot_id=hotspot_id)
        assert driver.is_dialog_active is True
        assert expected_text in driver.active_dialog_text
        assert driver.ui.selected_inventory_item is None
        driver.ui.click_dialog()

    driver.step("Step 2: Dispatch TogglePauseCommand, OpenSaveDialogCommand, SaveGameCommand, ChangeScene, LoadGame")
    driver.ui.dispatch_command(command=TogglePauseCommand())
    assert driver.ui.is_menu_open is True
    driver.ui.dispatch_command(command=TogglePauseCommand())
    assert driver.ui.is_menu_open is False

    driver.ui.dispatch_command(command=OpenSaveDialogCommand())
    assert driver.ui.is_save_load_open is True
    driver.ui.press_key(key_name="ESCAPE")
    assert driver.ui.is_save_load_open is False

    driver.ui.dispatch_command(command=SaveGameCommand(slot_id="slot_01"))
    driver.ui.dispatch_command(command=ChangeSceneCommand(target_scene="scene_secondary"))
    driver.advance_frames(count=2)
    assert driver.current_scene_id == "scene_secondary"
    driver.ui.dispatch_command(command=LoadGameCommand(slot_id="slot_01"))
    driver.advance_frames(count=2)
    assert driver.current_scene_id == "scene_primary"


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-007")
def test_item_on_item_ui_combining_and_fallback(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-007: Order-independent inventory item-on-item combining and unmatched fallback dialog."""
    assets_dir, create_driver = gameplay_driver_factory
    _prepare_interaction_sandbox(assets_dir=assets_dir)
    driver = create_driver(initial_items=["key_primary", "key_secondary", "item.token"])

    driver.step("Step 1: Select key_primary and click item.token to trigger matched combination")
    driver.ui.select_inventory_item(item_id="key_primary")
    assert driver.ui.selected_inventory_item == "key_primary"
    driver.ui.select_inventory_item(item_id="item.token")
    assert driver.is_dialog_active is True
    assert "Combined key and token!" in driver.active_dialog_text
    assert driver.ui.selected_inventory_item is None
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False

    driver.step("Step 2: Reverse order (item.token -> key_primary) resolves symmetrically")
    driver.ui.select_inventory_item(item_id="item.token")
    driver.ui.select_inventory_item(item_id="key_primary")
    assert driver.is_dialog_active is True
    assert "Combined key and token!" in driver.active_dialog_text
    assert driver.ui.selected_inventory_item is None
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False

    driver.step("Step 3: Combine unmatched pair (key_primary -> key_secondary) and verify fallback feedback")
    driver.ui.select_inventory_item(item_id="key_primary")
    driver.ui.select_inventory_item(item_id="key_secondary")
    assert driver.is_dialog_active is True
    assert driver.ui.selected_inventory_item is None
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-007")
def test_two_button_interaction_mode_and_inventory_examine(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-007: Two-button LMB primary / RMB look (no walk), RMB item examine, and single_click legacy."""
    assets_dir, create_driver = gameplay_driver_factory

    def _patch_two_button_scene(data: dict[str, Any]) -> None:
        data["hotspots"].extend(
            [
                {
                    "id": "two_btn_desk",
                    "name": "Captain Desk",
                    "polygon": [[200, 130], [260, 130], [260, 190], [200, 190]],
                    "walk_to": [230, 60],
                    "actions": {"use": "Desk drawer opened.", "look": "A sturdy oak desk."},
                },
                {
                    "id": "no_look_crate",
                    "name": "Plain Crate",
                    "polygon": [[280, 130], [340, 130], [340, 190], [280, 190]],
                    "actions": {"use": "Crate pushed."},
                },
            ]
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_two_button_scene)
    items_path = assets_dir / "data" / "items.json"
    items_data = json.loads(items_path.read_text(encoding="utf-8"))
    items_data["items"].append(
        {
            "id": "item.magnifier",
            "name": "Magnifier",
            "description": "A brass magnifying glass.",
            "look_action": "A finely crafted brass lens!",
        }
    )
    items_path.write_text(json.dumps(items_data, indent=2) + "\n", encoding="utf-8")

    driver = create_driver(
        initial_items=["key_primary", "item.magnifier"],
        interaction_mode="two_button",
        walk_to_on_look=False,
        fallback_look_payload="Nothing unusual here.",
    )

    driver.step("Step 1: Right-click two_btn_desk in two_button mode -> fires look immediately without walking")
    driver.right_click_hotspot(hotspot_id="two_btn_desk")
    assert driver.is_player_moving is False
    assert driver.is_dialog_active is True
    assert "A sturdy oak desk." in driver.active_dialog_text
    driver.ui.click_dialog()

    driver.step("Step 2: Right-click no_look_crate -> triggers fallback_look_payload")
    driver.right_click_hotspot(hotspot_id="no_look_crate")
    assert driver.is_dialog_active is True
    assert "Nothing unusual here." in driver.active_dialog_text
    driver.ui.click_dialog()

    driver.step("Step 3: Left-click two_btn_desk -> walks and triggers primary verb 'use'")
    driver.click_hotspot(hotspot_id="two_btn_desk")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    assert "Desk drawer opened." in driver.active_dialog_text
    driver.ui.click_dialog()

    driver.step("Step 4: Select item, right-click world to deselect without hotspot action")
    driver.ui.select_inventory_item(item_id="key_primary")
    assert driver.ui.selected_inventory_item == "key_primary"
    driver.right_click_hotspot(hotspot_id="two_btn_desk")
    assert driver.ui.selected_inventory_item is None
    assert driver.is_dialog_active is False

    driver.step("Step 5: Right-click inventory items with no selection -> look_action and description")
    driver.ui.right_click_inventory_item(item_id="item.magnifier")
    assert driver.is_dialog_active is True
    assert "A finely crafted brass lens!" in driver.active_dialog_text
    driver.ui.click_dialog()

    driver.ui.right_click_inventory_item(item_id="key_primary")
    assert driver.is_dialog_active is True
    driver.ui.click_dialog()

    driver.step("Step 6: Verify single_click mode retains legacy RMB deselect-only behavior")
    legacy_driver = create_driver(initial_items=["key_primary"], interaction_mode="single_click")
    legacy_driver.right_click_hotspot(hotspot_id="two_btn_desk")
    assert legacy_driver.is_dialog_active is False
