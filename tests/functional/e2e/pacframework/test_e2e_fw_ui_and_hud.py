"""End-to-End tests for UC-FW-009: Built-in HUD, modal input blocking, and custom UI hooks."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver, RecordingCustomGUIElement
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_modal_input_blocking_and_hud_overlays(gameplay_driver: GameplayAppDriver) -> None:
    """UC-FW-009 (Scenario A): Pause modal blocks scene clicks and resumes cleanly on close."""
    driver = gameplay_driver

    driver.step("Step 1: Press P to open PauseModalUI")
    driver.ui.press_key(key_name="P")
    assert driver.ui.is_menu_open is True

    driver.step("Step 2: Click walkable world coordinate and verify modal blocks movement")
    driver.click_world(x=300.0, y=55.0)
    driver.advance_frames(count=2)
    assert driver.is_player_moving is False

    driver.step("Step 3: Press ESCAPE to close modal and verify repeatedly toggling never sticks")
    driver.ui.press_key(key_name="ESCAPE")
    assert driver.ui.is_menu_open is False

    driver.ui.press_key(key_name="P")
    assert driver.ui.is_menu_open is True
    driver.ui.press_key(key_name="ESCAPE")
    assert driver.ui.is_menu_open is False

    driver.step("Step 4: Click walkable world coordinate and verify player movement resumes")
    driver.click_world(x=300.0, y=55.0)
    assert driver.is_player_moving is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_custom_arcade_gui_element_registration(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-009 (Scenario B): Game Developer registers custom ArcadeGUIElement in PriorityUIManager."""
    driver = bootstrap_driver

    driver.step("Step 1: Scaffold and boot synthetic game runtime")
    driver.scaffold_game_config(starting_scene="scene_primary")
    driver.boot_runtime()

    driver.step("Step 2: Register custom ArcadeGUIElement at high priority (250)")
    custom_el = RecordingCustomGUIElement(priority=250)
    driver.register_custom_ui(element=custom_el)

    driver.step("Step 3: Advance frames and dispatch click to verify update and priority input")
    driver.advance_frames(count=3)
    driver.click_screen(x=100.0, y=100.0)

    assert custom_el.update_calls >= 3
    assert custom_el.mouse_press_calls == 1
