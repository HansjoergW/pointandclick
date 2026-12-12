"""End-to-End tests for UC-FW-011: Savegame Persistence, State Restoration & Runtime i18n."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    add_audio_to_sandbox,
    add_i18n_to_sandbox,
)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-011")
def test_savegame_roundtrip_and_full_state_restoration(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-011 Scenario A & Boundary: SaveMetadataModel, inventory/facing/Ink restore, YAML & JSON, empty slot."""
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    add_i18n_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary", initial_items=["key_secondary"])

    driver.step("Step 1: Walk player west to (300, 55), set Ink flag, and save YAML slot 1")
    driver.click_world(x=300.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    saved_pos = driver.player_position
    saved_facing = driver.get_player_facing()
    driver.platform.set_ink_variable(name="knows_key_location", value=True)

    saved_yaml_path = driver.platform.save_to_slot(slot=1)
    assert saved_yaml_path.suffix in {".yaml", ".yml"}
    meta = driver.platform.get_slot_metadata(slot=1)
    assert meta is not None
    assert meta.slot_id == "slot_01"
    assert meta.scene_id == "scene_primary"
    assert meta.timestamp

    driver.step("Step 2: Save JSON slot 2 to verify dual format persistence")
    saved_json_path = driver.platform.save_to_slot_json(slot=2)
    assert saved_json_path.suffix == ".json"

    driver.step("Step 3: Mutate scene, inventory (remove key_secondary, add key_primary), facing, and Ink flag")
    driver.platform.transition_to_scene(scene_id="scene_secondary")
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    driver.platform.remove_inventory_item(item_id="key_secondary")
    driver.platform.add_inventory_item(item_id="key_primary")
    assert "key_secondary" not in driver.inventory_items
    driver.platform.set_ink_variable(name="knows_key_location", value=False)

    driver.step("Step 4: Load YAML slot 1 and verify scene, position, facing, inventory, and Ink restoration")
    assert driver.platform.load_from_slot(slot=1) is True
    driver.advance_frames(count=10, dt=1.0 / 30.0)
    assert driver.current_scene_id == "scene_primary"
    assert abs(driver.player_position.x - saved_pos.x) <= 2.0
    assert abs(driver.player_position.y - saved_pos.y) <= 2.0
    assert driver.get_player_facing() == saved_facing
    assert driver.inventory_items == ["key_secondary"]
    assert driver.platform.get_ink_variable(name="knows_key_location") is True
    assert driver.platform.find_active_track(filename_substring="music_secondary.wav") is None

    driver.step("Step 5: Dispatch LoadGameRequestedEvent on empty slot 9 and verify graceful failure")
    assert driver.platform.slot_exists(slot=9) is False
    assert driver.platform.load_from_slot(slot=9) is False
    assert driver.current_scene_id == "scene_primary"
    assert driver.platform.get_ink_variable(name="knows_key_location") is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-011")
def test_runtime_i18n_language_switching_and_fallback(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-011 Scenario B & Boundary: UI i18n update, listener dedup/removal, nested leaf, default fallback."""
    assets_dir, create_driver = gameplay_driver_factory
    add_i18n_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary")

    driver.step("Step 1: Verify default language 'en', nested {'text': ...} leaf extraction, and explicit default")
    assert driver.platform.current_language == "en"
    assert driver.platform.resolve_translation(key="ui.greeting") == "Hello Adventurer"
    assert driver.platform.resolve_translation(key="nested.panel.title") == "Nested Leaf EN"
    assert driver.platform.resolve_translation(key="ui.missing.key", default="Explicit Fallback") == "Explicit Fallback"

    driver.step("Step 2: Register listener twice (deduplication), switch to 'de', and verify UI dialog localization")
    notified_languages: list[str] = []
    driver.platform.register_language_listener(listener=notified_languages.append)
    driver.platform.register_language_listener(listener=notified_languages.append)
    driver.platform.switch_language(lang="de")
    assert driver.platform.current_language == "de"
    assert notified_languages == ["de"]
    assert driver.platform.resolve_translation(key="nested.panel.title") == "Verschachteltes Blatt DE"

    driver.platform.remove_language_listener(listener=notified_languages.append)
    driver.platform.switch_language(lang="en")
    assert notified_languages == ["de"]
    driver.platform.switch_language(lang="de")

    driver.step("Step 3: Verify fallback to default language 'en' for key absent in 'de'")
    assert driver.platform.resolve_translation(key="ui.only_en") == "English Fallback String"

    driver.step("Step 4: Switch to unsupported language 'zz' and confirm clean default fallback")
    driver.platform.switch_language(lang="zz")
    assert driver.platform.resolve_translation(key="ui.greeting") == "Hello Adventurer"
    assert driver.platform.resolve_translation(key="ui.unknown.key") == "ui.unknown.key"
