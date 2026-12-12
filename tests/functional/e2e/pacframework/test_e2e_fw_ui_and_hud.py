"""End-to-End tests for UC-FW-009: Built-in HUD, modal input blocking, Save/Load UI, and custom UI hooks."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver, RecordingCustomGUIElement
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver

from pacframework.presentation.commands import OpenLoadDialogCommand, OpenSaveDialogCommand


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_modal_input_blocking_and_hud_overlays(gameplay_driver: GameplayAppDriver) -> None:
    """UC-FW-009 (Scenario A): PauseModalUI freeze + click resume, and SaveLoadModalUI slot grid save/load."""
    driver = gameplay_driver

    driver.step("Step 1: Start player walking, then press P to open PauseModalUI")
    driver.click_world(x=200.0, y=55.0)
    driver.advance_frames(count=2)
    assert driver.is_player_moving is True

    driver.ui.press_key(key_name="P")
    assert driver.ui.is_menu_open is True

    driver.step("Step 2: Advance frames while PauseModalUI is open and verify player and NPC simulation freeze")
    player_frozen = driver.player_position
    npc_frozen = driver.get_entity_position(entity_id="npc_character")
    driver.advance_frames(count=10, dt=0.05)
    assert driver.player_position.x == pytest.approx(player_frozen.x, abs=0.01)
    assert driver.player_position.y == pytest.approx(player_frozen.y, abs=0.01)
    npc_after_pause = driver.get_entity_position(entity_id="npc_character")
    assert npc_after_pause.x == pytest.approx(npc_frozen.x, abs=0.01)

    driver.step("Step 3: Click PauseModalUI to resume gameplay and verify simulation resumes")
    driver.ui.click_pause_modal()
    assert driver.ui.is_menu_open is False
    driver.advance_frames(count=10, dt=0.05)
    assert abs(driver.player_position.x - player_frozen.x) > 1.0

    driver.step("Step 4: Verify P / ESCAPE toggle stability")
    driver.ui.press_key(key_name="P")
    assert driver.ui.is_menu_open is True
    driver.ui.press_key(key_name="ESCAPE")
    assert driver.ui.is_menu_open is False

    driver.step("Step 5: Open SaveLoadModalUI in SAVE mode and click slot 0 tile")
    driver.ui.dispatch_command(command=OpenSaveDialogCommand())
    assert driver.ui.is_save_load_open is True
    driver.ui.click_save_load_slot(slot_index=0)
    driver.advance_frames(count=2)
    assert driver.ui.is_save_load_open is False

    driver.step("Step 6: Open SaveLoadModalUI in LOAD mode and click slot 0 tile")
    driver.ui.dispatch_command(command=OpenLoadDialogCommand())
    assert driver.ui.is_save_load_open is True
    driver.ui.click_save_load_slot(slot_index=0)
    driver.advance_frames(count=2)
    assert driver.ui.is_save_load_open is False


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_custom_arcade_gui_element_registration(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-009 (Scenario B): Multi-element priority draw/dispatch order and click consumption isolation."""
    driver = bootstrap_driver

    driver.step("Step 1: Scaffold and boot synthetic game runtime")
    driver.scaffold_game_config(starting_scene="scene_primary")
    driver.boot_runtime()

    driver.step("Step 2: Register two custom ArcadeGUIElements at priorities 150 and 250")
    order_log: list[str] = []
    low_el = RecordingCustomGUIElement(priority=150, name="low", consume_clicks=True, order_log=order_log)
    high_el = RecordingCustomGUIElement(priority=250, name="high", consume_clicks=True, order_log=order_log)
    driver.register_custom_ui(element=low_el)
    driver.register_custom_ui(element=high_el)

    driver.step(
        "Step 3: Render frame, advance updates, and click walkable point; verify draw/dispatch order & isolation"
    )
    driver.render_frame()
    driver.advance_frames(count=3)
    driver.click_screen(x=200.0, y=55.0)
    driver.advance_frames(count=2)

    assert low_el.update_calls >= 3
    assert high_el.update_calls >= 3
    assert high_el.mouse_press_calls == 1
    assert low_el.mouse_press_calls == 0
    assert driver.is_player_moving is False
    assert order_log == ["draw:low", "draw:high", "press:high"]
