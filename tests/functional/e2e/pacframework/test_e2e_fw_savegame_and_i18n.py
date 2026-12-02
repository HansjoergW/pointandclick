"""End-to-End tests for UC-FW-011: Savegame Persistence, State Restoration & Runtime i18n."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import add_i18n_to_sandbox


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-011")
def test_savegame_roundtrip_and_full_state_restoration(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-011 Scenario A & Boundary: Save/load state restoration and missing-slot handling.

    Steps:
    1. Walk player to (300, 55) in scene_primary and mutate Ink variable state.
    2. Save game to slot 1 and verify save file is written inside isolated sandbox.
    3. Transition to scene_secondary and mutate Ink state further.
    4. Load slot 1 and verify scene_primary, player position, inventory, and Ink state restore.
    5. Attempt to load an empty slot (slot 9) and confirm graceful failure without state corruption.
    """
    assets_dir, create_driver = gameplay_driver_factory
    add_i18n_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary", initial_items=["key_secondary"])

    # Step 1: Move player to (300, 55) and set Ink state flag
    driver.step("Step 1: Walk player to (300, 55) and update Ink state")
    driver.click_world(x=300.0, y=55.0)
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    saved_pos = driver.player_position
    assert abs(saved_pos.x - 300.0) <= 5.0
    assert abs(saved_pos.y - 55.0) <= 5.0
    driver.platform.set_ink_variable(name="knows_key_location", value=True)
    assert driver.platform.get_ink_variable(name="knows_key_location") is True

    # Step 2: Save to slot 1 inside isolated tmp_path save directory
    driver.step("Step 2: Save game state to slot 1")
    saved_path = driver.platform.save_to_slot(slot=1)
    assert saved_path.is_file()
    assert driver.platform.slot_exists(slot=1) is True

    # Step 3: Transition to scene_secondary and mutate Ink state
    driver.step("Step 3: Transition to scene_secondary and mutate runtime state")
    driver.platform.transition_to_scene(scene_id="scene_secondary")
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    assert driver.current_scene_id == "scene_secondary"
    driver.platform.set_ink_variable(name="knows_key_location", value=False)
    assert driver.platform.get_ink_variable(name="knows_key_location") is False

    # Step 4: Load slot 1 and verify full state restoration
    driver.step("Step 4: Load slot 1 and verify scene, position, inventory, and Ink restoration")
    loaded = driver.platform.load_from_slot(slot=1)
    driver.advance_frames(count=5, dt=1.0 / 30.0)
    assert loaded is True
    assert driver.current_scene_id == "scene_primary"
    restored_pos = driver.player_position
    assert abs(restored_pos.x - saved_pos.x) <= 2.0
    assert abs(restored_pos.y - saved_pos.y) <= 2.0
    assert "key_secondary" in driver.inventory_items
    assert driver.platform.get_ink_variable(name="knows_key_location") is True

    # Step 5: Boundary — loading empty slot 9 fails gracefully without corrupting state
    driver.step("Step 5: Attempt to load empty slot 9 and verify state remains intact")
    assert driver.platform.slot_exists(slot=9) is False
    assert driver.platform.load_from_slot(slot=9) is False
    assert driver.current_scene_id == "scene_primary"
    assert driver.platform.get_ink_variable(name="knows_key_location") is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-011")
def test_runtime_i18n_language_switching_and_fallback(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-011 Scenario B & Boundary: Runtime i18n language switch, listeners, and fallback.

    Steps:
    1. Verify default language is 'en' and resolves English strings.
    2. Register a language-change listener, switch to 'de', and verify German resolution + callback.
    3. Resolve a key missing from 'de' ('ui.only_en') and verify fallback to 'en'.
    4. Switch to an unsupported language ('zz') and verify clean fallback to default 'en' strings.
    """
    assets_dir, create_driver = gameplay_driver_factory
    add_i18n_to_sandbox(assets_dir=assets_dir)
    driver = create_driver(starting_scene="scene_primary")

    # Step 1: Verify default language 'en'
    driver.step("Step 1: Verify default language is 'en' and resolves English greeting")
    assert driver.platform.current_language == "en"
    assert driver.platform.resolve_translation(key="ui.greeting") == "Hello Adventurer"

    # Step 2: Switch language to 'de' and verify listener notification
    driver.step("Step 2: Switch language to 'de' and verify localized string and listener callback")
    notified_languages: list[str] = []
    driver.platform.register_language_listener(listener=notified_languages.append)
    driver.platform.switch_language(lang="de")
    assert driver.platform.current_language == "de"
    assert notified_languages == ["de"]
    assert driver.platform.resolve_translation(key="ui.greeting") == "Hallo Abenteurer"

    # Step 3: Verify fallback to default language 'en' for key absent in 'de'
    driver.step("Step 3: Resolve key missing in 'de' and verify deterministic fallback to 'en'")
    assert driver.platform.resolve_translation(key="ui.only_en") == "English Fallback String"

    # Step 4: Boundary — unsupported language code falls back cleanly to 'en' without crashing
    driver.step("Step 4: Switch to unsupported language 'zz' and confirm clean default fallback")
    driver.platform.switch_language(lang="zz")
    assert driver.platform.resolve_translation(key="ui.greeting") == "Hello Adventurer"
    assert driver.platform.resolve_translation(key="ui.unknown.key") == "ui.unknown.key"
