"""End-to-End tests for UC-FW-009: Built-in HUD, modal input blocking, Save/Load UI, and custom UI hooks."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.bootstrap_driver import (
    BootstrapAppDriver,
    RecordingCustomCursorUI,
    RecordingCustomGUIElement,
    RecordingCustomMainMenuView,
)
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


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_startup_main_menu_play_load_language_and_custom_replacement(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-009 (Scenario C): Startup PACMainMenuView Play/Load/Language cycle and custom View replacement."""
    from pacframework.core.engine import MainMenuConfig
    from pacframework.presentation.views import PACGameplayView, PACMainMenuView

    driver = bootstrap_driver

    driver.step("Step 1: Scaffold game config with multi-language i18n and boot default PACMainMenuView")
    driver.scaffold_game_config(starting_scene="scene_primary")
    driver.scaffold_i18n_languages()
    start_view = driver.boot_start_view(main_menu=MainMenuConfig(title="E2E Adventure Title"))
    assert isinstance(start_view, PACMainMenuView)
    assert start_view.title_text == "E2E Adventure Title"
    assert start_view.loc is not None
    assert start_view.loc.current_language == "en"

    driver.step("Step 2: Click Language button to cycle locale live and verify menu labels update")
    driver.click_main_menu_button(action_id="language")
    assert start_view.loc.current_language == "de"

    driver.step("Step 3: Open Load modal via Load button and return to menu via ESCAPE")
    driver.click_main_menu_button(action_id="load")
    assert start_view.is_load_modal_open is True
    driver.press_main_menu_key(key_name="ESCAPE")
    assert start_view.is_load_modal_open is False

    driver.step("Step 4: Click Play and verify transition to PACGameplayView preserving selected language")
    driver.click_main_menu_button(action_id="play")
    assert isinstance(driver.active_view, PACGameplayView)
    assert driver.active_view.loc is not None
    assert driver.active_view.loc.current_language == "de"

    driver.step("Step 5: Verify custom startup view replacement via GameEnvironmentBuilder.with_main_menu_view")
    custom_view = driver.boot_start_view(
        main_menu_factory=lambda *, context, on_play, on_load_slot, on_quit: RecordingCustomMainMenuView(
            context=context,
            on_play=on_play,
            on_load_slot=on_load_slot,
            on_quit=on_quit,
        )
    )
    assert isinstance(custom_view, RecordingCustomMainMenuView)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_context_aware_hover_cursor_and_tooltip(gameplay_driver: GameplayAppDriver) -> None:
    """UC-FW-009 (Scenario D): Context-aware hover cursor states, tooltips, and modal suppression."""
    driver = gameplay_driver

    driver.step("Step 1: Hover over door_primary exit hotspot and verify cursor state & tooltip")
    driver.hover_hotspot(hotspot_id="door_primary")
    assert driver.is_cursor_in_window is True
    assert driver.cursor_state in ("exit", "use", "talk", "walk", "look")
    assert len(driver.cursor_tooltip_lines) >= 1

    driver.step("Step 2: Hover walkable ground -> walk state, non-walkable space -> default state")
    driver.hover_world(x=100.0, y=50.0)
    assert driver.cursor_state == "walk"
    assert driver.cursor_tooltip_lines == []

    driver.hover_world(x=100.0, y=340.0)
    assert driver.cursor_state == "default"

    driver.step("Step 3: Open PauseModalUI -> hover updates suppressed and reset to default")
    driver.ui.press_key(key_name="P")
    assert driver.ui.is_menu_open is True
    driver.hover_hotspot(hotspot_id="door_primary")
    assert driver.cursor_state == "default"
    assert driver.cursor_tooltip_lines == []
    driver.ui.press_key(key_name="ESCAPE")

    driver.step("Step 4: Leave window -> pointer_in_window becomes False")
    driver.leave_window()
    assert driver.is_cursor_in_window is False


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-009")
def test_custom_cursor_ui_substitution(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-009 (Scenario E): Substitute custom CursorUIProtocol via GameEnvironmentBuilder.with_cursor_ui."""
    driver = bootstrap_driver

    driver.step("Step 1: Scaffold game config and boot runtime with RecordingCustomCursorUI")
    driver.scaffold_game_config(starting_scene="scene_primary")
    custom_cursor = RecordingCustomCursorUI()
    driver.boot_runtime_with_custom_cursor(cursor_ui=custom_cursor)

    driver.step("Step 2: Dispatch screen-space mouse motion and verify custom cursor receives updates")
    driver.move_mouse_screen(x=100.0, y=50.0)
    assert custom_cursor.is_in_window is True
    assert len(custom_cursor.states) >= 1
    assert len(custom_cursor.pointer_positions) >= 1
