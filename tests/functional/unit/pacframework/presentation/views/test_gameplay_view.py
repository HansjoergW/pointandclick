"""Unit tests for PACGameplayView."""

from pathlib import Path

import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine import GameplayConfig, ResolutionConfig, WindowConfig
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events import (
    DialogType,
    OpenDialogRequestedEvent,
    SceneChangeRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.pause_dialog import PauseModalUI
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
from pacframework.presentation.views.gameplay_view import PACGameplayView


@pytest.fixture
def default_config() -> PACGameConfig:
    assets_path = SUPPORT_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_sprite=assets_path / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360, title="Test Adventure"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=["key_secondary"]),
    )


def test_mouse_motion_hover_bars(default_config: PACGameConfig):
    """Verify hover zones for menu bar and inventory bar dynamically computed."""
    win = arcade.Window(width=640, height=360, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        assert isinstance(view, PACGameplayView)
        win.show_view(new_view=view)
        view.setup(starting_scene="scene_primary")

        menu_ui = view.ui_manager.get_element_by_type(element_type=DefaultMenuUI)
        inventory_ui = view.ui_manager.get_element_by_type(element_type=DefaultInventoryUI)
        assert menu_ui is not None
        assert inventory_ui is not None

        # Hover top -> MenuUI shows
        view.on_mouse_motion(320, 350, 0, 0)
        assert menu_ui.enabled is True

        # Move mouse down -> MenuUI hides
        view.on_mouse_motion(320, 200, 0, 0)
        assert menu_ui.enabled is False

        # Hover bottom -> InventoryUI shows
        view.on_mouse_motion(130, 10, 0, 0)
        assert inventory_ui.enabled is True
        assert inventory_ui.hovered_item_id == "key_secondary"

        # Move mouse up -> InventoryUI hides
        view.on_mouse_motion(320, 100, 0, 0)
        assert inventory_ui.enabled is False
    finally:
        win.close()


def test_gameplay_view_draw_and_clicks(default_config: PACGameConfig):
    """Verify draw calls, click routing and key events."""
    win = arcade.Window(width=640, height=360, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view)
        view.setup(starting_scene="scene_primary")

        menu_ui = view.ui_manager.get_element_by_type(element_type=DefaultMenuUI)
        inventory_ui = view.ui_manager.get_element_by_type(element_type=DefaultInventoryUI)
        dialog_ui = view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
        assert menu_ui is not None
        assert inventory_ui is not None
        assert dialog_ui is not None

        # 1. on_draw with different UI overlays active
        inventory_ui.enabled = True
        menu_ui.enabled = True
        dialog_ui.show_dialog(text="Test dialog")
        view.on_draw()

        # 2. on_mouse_press during active dialog
        view.on_mouse_press(320, 180, 1, 0)

        # 3. on_mouse_press with menu_ui enabled at top
        dialog_ui.active = False
        menu_ui.enabled = True
        view.on_mouse_press(30, 350, 1, 0)

        # 4. on_mouse_press with inventory_ui enabled at bottom
        inventory_ui.enabled = True
        view.on_mouse_press(30, 10, 1, 0)

        # 5. on_mouse_press in scene area
        menu_ui.enabled = False
        inventory_ui.enabled = False
        view.on_mouse_press(320, 180, 1, 0)

        # 6. on_key_press delegation
        dialog_ui.show_dialog(text="Test dialog")
        view.on_key_press(arcade.key.SPACE, 0)

        dialog_ui.active = False
        view.on_key_press(arcade.key.F3, 0)
    finally:
        win.close()


def test_pac_gameplay_view_with_custom_ui_container(default_config: PACGameConfig):
    """Verify PACGameplayView accepts bundled UIContainer injection."""
    dialog_ui = DefaultDialogUI(box_height=80, margin=8, screen_width=640)
    inventory_ui = DefaultInventoryUI(inventory=None, bar_height=40, slot_width=100, screen_size=(640, 360))
    menu_ui = DefaultMenuUI(bar_height=30, screen_width=640, screen_height=360)
    ui_container = UIContainer(dialog_ui=dialog_ui, inventory_ui=inventory_ui, menu_ui=menu_ui)

    view = GameEnvironmentBuilder.create(config=default_config).with_ui(ui=ui_container).build()
    assert view.ui_manager.get_element_by_type(element_type=DefaultDialogUI) is dialog_ui
    assert view.ui_manager.get_element_by_type(element_type=DefaultInventoryUI) is inventory_ui
    assert view.ui_manager.get_element_by_type(element_type=DefaultMenuUI) is menu_ui


def test_evaluate_condition_variable(default_config: PACGameConfig):
    """Verify variable evaluation against Ink story and inventory state."""
    view = GameEnvironmentBuilder.build_default(config=default_config)
    view.setup(starting_scene="scene_primary")

    # Inventory check fallback: has_key_secondary
    assert view.context.evaluate_condition_variable(var_name="has_key_secondary") is True
    assert view.context.evaluate_condition_variable(var_name="has_non_existent_item") is False


@pytest.mark.constraint("F-FW-SAVEGAME-003-C-003", hash="edc15")
def test_pac_gameplay_view_save_and_load_roundtrip(default_config: PACGameConfig, tmp_path: Path):
    """Verify PACGameplayView save_game, load_game, and modal dialog integration."""
    from pacframework.core.savegame import SaveGameManager

    save_mgr = SaveGameManager(save_dir=tmp_path / "view_saves")
    win = arcade.Window(width=640, height=360, visible=False)
    try:
        view = GameEnvironmentBuilder.create(config=default_config).with_save_manager(save_manager=save_mgr).build()
        win.show_view(new_view=view)
        view.setup(starting_scene="scene_primary")

        # Modify state: move player, add item, update time
        view.player.set_position(position=Point(x=350.0, y=120.0))
        view.player.facing_direction = "up"
        view.on_update(delta_time=15.0)

        # Save via F5 shortcut
        view.on_key_press(arcade.key.F5, 0)
        assert save_mgr.slot_exists(slot_id="quicksave")

        # Change scene & player position via EventBus
        view.event_bus.publish(
            event=SceneChangeRequestedEvent(target_scene="scene_secondary", player_pos=Point(x=50.0, y=50.0))
        )
        assert view.scene_manager.current_scene_id == "scene_secondary"

        # Restore via F9 shortcut
        view.on_key_press(arcade.key.F9, 0)
        assert view.scene_manager.current_scene_id == "scene_primary"
        assert view.player.position.x == 350.0
        assert view.player.position.y == 120.0
        assert view.player.facing_direction == "up"

        # Modal dialog open/close via event bus
        save_load_dialog = view.ui_manager.get_element_by_type(element_type=SaveLoadModalUI)
        assert save_load_dialog is not None
        view.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.SAVE))
        assert save_load_dialog.enabled is True
        view.on_key_press(arcade.key.ESCAPE, 0)
        assert save_load_dialog.enabled is False
    finally:
        win.close()


def test_pac_gameplay_view_audio_events_and_menu_sound(default_config: PACGameConfig):
    """Verify audio event dispatching, hotspot actions, and menu sound triggering."""
    from pacframework.core.audio import HeadlessAudioDriver
    from pacframework.core.audio.audio_manager import AudioManager

    driver = HeadlessAudioDriver()
    audio_mgr = AudioManager(driver=driver)

    default_config.audio.ui_click_sound = "sound/ui_click.wav"
    view = GameEnvironmentBuilder.create(config=default_config).with_audio(audio=audio_mgr).build()
    view.setup(starting_scene="scene_primary")

    menu_ui = view.ui_manager.get_element_by_type(element_type=DefaultMenuUI)
    assert menu_ui is not None

    # 1. Menu action sound triggered
    if menu_ui.on_action_sound:
        menu_ui.on_action_sound()
        assert len(driver.played_history) >= 1

    # 2. Audio events via narrative_coordinator.handle_ink_event
    view.narrative_coordinator.handle_ink_event(event_name="PLAY_SFX", event_arg="sound/sfx1.wav")
    view.narrative_coordinator.handle_ink_event(event_name="PLAY_MUSIC", event_arg="music/bgm.wav")
    view.narrative_coordinator.handle_ink_event(event_name="PLAY_AMBIENCE", event_arg="ambience/wind.wav")
    view.narrative_coordinator.handle_ink_event(event_name="STOP_MUSIC", event_arg="")
    view.narrative_coordinator.handle_ink_event(event_name="STOP_AMBIENCE", event_arg="")

    # 3. Hotspot audio actions
    view.interaction_coordinator.execute_hotspot_action(
        action_payload="audio:play_sound:sound/click.wav", speaker_name=None
    )
    view.interaction_coordinator.execute_hotspot_action(
        action_payload="audio:play_music:music/theme.wav", speaker_name=None
    )
    view.interaction_coordinator.execute_hotspot_action(action_payload="audio:stop_music", speaker_name=None)
    view.interaction_coordinator.execute_hotspot_action(action_payload="audio:play_ui:ui/button.wav", speaker_name=None)

    # 4. Update tick propagates to audio
    view.on_update(delta_time=0.1)


@pytest.mark.constraint("F-FW-UI-HUD-002-C-002", hash="b4327")
def test_pac_gameplay_view_pause_behavior(default_config: PACGameConfig):
    """Verify pause dialog modal focus, update suppression, and keyboard toggle."""
    view = GameEnvironmentBuilder.build_default(config=default_config)
    view.setup(starting_scene="scene_primary")

    pause_dialog = view.ui_manager.get_element_by_type(element_type=PauseModalUI)
    assert pause_dialog is not None

    initial_playtime = view.playtime_seconds
    view.on_update(delta_time=0.5)
    assert view.playtime_seconds == pytest.approx(initial_playtime + 0.5)

    # 1. Open pause dialog via EventBus
    from pacframework.core.events import (
        DialogType,
        OpenDialogRequestedEvent,
    )

    view.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.PAUSE))
    assert pause_dialog.is_open is True
    assert view.ui_manager.has_active_modal() is True
    assert view.ui_manager.has_gameplay_pausing_modal() is True

    # 2. While paused, on_update returns early and does not advance playtime
    view.on_update(delta_time=1.0)
    assert view.playtime_seconds == pytest.approx(initial_playtime + 0.5)

    # 3. Toggle pause closes it via EventBus
    view.event_bus.publish(event=TogglePauseRequestedEvent())
    assert pause_dialog.is_open is False
    assert view.ui_manager.has_gameplay_pausing_modal() is False

    # 4. Keyboard shortcut P toggles pause
    view.on_key_press(arcade.key.P, 0)
    assert pause_dialog.is_open is True
    assert view.ui_manager.has_gameplay_pausing_modal() is True

    # Pressing SPACE while modal is active resumes
    view.on_key_press(arcade.key.SPACE, 0)
    assert pause_dialog.is_open is False


def test_gameplay_view_cutscene_runner_receives_event(default_config: PACGameConfig) -> None:
    """Verify CutsceneStartRequestedEvent published on view event bus is handled by cutscene_runner."""
    from pacframework.core.events import CutsceneStartRequestedEvent
    from pacframework.core.narrative.cutscenes.models import CutsceneStepModel, CutsceneStepWalkTo
    from pacframework.core.navigation.pixel_geometry import PixelPoint

    win = arcade.Window(width=640, height=360, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view)
        view.setup(starting_scene="scene_primary")

        steps: list[CutsceneStepModel] = [
            CutsceneStepWalkTo(
                action="walk_to",
                entity_id="player",
                position=PixelPoint(x=100, y=100),
            )
        ]
        view.event_bus.publish(
            event=CutsceneStartRequestedEvent(
                cutscene_id="intro_seq",
                steps=steps,
            )
        )
        assert view.cutscene_runner.is_active() is True
        assert view.cutscene_runner.current_cutscene_id == "intro_seq"
    finally:
        win.close()


def test_gameplay_view_game_loaded_restores_state(default_config: PACGameConfig) -> None:
    """Verify GameLoadedEvent published on view event bus restores inventory, facing and playtime."""
    from pacframework.core.events import GameLoadedEvent
    from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
    from pacframework.rendering.animation import Direction

    win = arcade.Window(width=640, height=360, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view)
        view.setup(starting_scene="scene_primary")

        state = SaveGameDataModel(
            metadata=SaveMetadataModel(
                slot_id="slot_load",
                playtime_seconds=777.0,
                scene_title="primary",
                scene_id="scene_primary",
            ),
            scene_id="scene_primary",
            player_position=(100.0, 100.0),
            player_facing="left",
            inventory=["key_primary"],
            ink_state="",
        )
        view.event_bus.publish(event=GameLoadedEvent(slot_id="slot_load", state=state))

        assert view.inventory.items == ["key_primary"]
        assert view.player.current_direction == Direction.WEST
        assert view.playtime_seconds == 777.0
    finally:
        win.close()


def test_gameplay_view_on_draw_executes_all_passes() -> None:
    """Verify on_draw executes clear, world camera pass, and GUI camera pass."""
    from unittest.mock import MagicMock

    view = PACGameplayView.__new__(PACGameplayView)
    view.clear = MagicMock()
    view.viewport_coordinator = MagicMock()
    view.scene_section = MagicMock()
    view.ui_manager = MagicMock()

    PACGameplayView.on_draw(view)

    view.clear.assert_called_once()
    view.viewport_coordinator.world_camera.use.assert_called_once()
    view.scene_section.on_draw.assert_called_once()
    view.viewport_coordinator.gui_camera.use.assert_called_once()
    view.ui_manager.draw.assert_called_once()


def test_gameplay_view_on_draw_handles_none_cameras() -> None:
    """Verify on_draw gracefully handles uninitialized cameras."""
    from unittest.mock import MagicMock

    view = PACGameplayView.__new__(PACGameplayView)
    view.clear = MagicMock()
    view.viewport_coordinator = MagicMock(world_camera=None, gui_camera=None)
    view.scene_section = MagicMock()
    view.ui_manager = MagicMock()

    PACGameplayView.on_draw(view)

    view.clear.assert_called_once()
    view.scene_section.on_draw.assert_called_once()
    view.ui_manager.draw.assert_called_once()


def test_gameplay_view_on_update_clamps_simulation_delta_time(default_config: PACGameConfig) -> None:
    """Reproduces player teleportation on large frame-hitch delta_time (TASK-315)."""
    from unittest.mock import MagicMock

    view = GameEnvironmentBuilder.build_default(config=default_config)
    view.setup(starting_scene="scene_primary")

    spy_player_update = MagicMock()
    view.player.update = spy_player_update  # type: ignore[method-assign]

    view.on_update(delta_time=2.5)

    spy_player_update.assert_called_once()
    passed_dt = spy_player_update.call_args.kwargs["delta_time"]
    assert passed_dt <= 0.1, f"Expected clamped simulation delta_time <= 0.1, got {passed_dt}"


@pytest.mark.feature("F-FW-UI-HUD-008", hash="bb29e")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-001", hash="007bf")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-002", hash="8104c")
def test_gameplay_view_hover_cursor_state_suppression_and_os_cursor_visibility(
    default_config: PACGameConfig,
) -> None:
    """Verify hover cursor state resolution, modal/cutscene suppression, and OS cursor hide/restore."""
    from unittest.mock import MagicMock

    from pacframework.presentation.ui.cursor_ui import DefaultCursorUI

    view = GameEnvironmentBuilder.build_default(config=default_config)
    view.setup(starting_scene="scene_primary")
    mock_window = MagicMock()
    view.window = mock_window  # type: ignore[assignment]
    assert isinstance(view.cursor_ui, DefaultCursorUI)

    # 1. Hover over door hotspot (polygon [480..544, 70..190]) -> exit (change_scene:) or primary verb
    view.on_mouse_motion(500.0, 100.0, 1.0, 1.0)
    assert view.cursor_ui.is_pointer_in_window is True
    assert view.cursor_ui.cursor_state in ("exit", "use", "talk", "walk", "look")
    assert view.cursor_ui.hover_context is not None
    assert view.cursor_ui.hover_context.hotspot_name is not None
    mock_window.set_mouse_visible.assert_called_with(False)

    # 2. Hover over walkable space -> walk
    view.on_mouse_motion(100.0, 50.0, 1.0, 1.0)
    assert view.cursor_ui.cursor_state == "walk"
    assert view.cursor_ui.hover_context is None

    # 3. Hover over non-walkable space -> default
    view.on_mouse_motion(100.0, 340.0, 1.0, 1.0)
    assert view.cursor_ui.cursor_state == "default"

    # 4. Selected item overrides cursor state to "item"
    view.scene_section.selected_item_id = "key_primary"
    view.on_mouse_motion(500.0, 100.0, 1.0, 1.0)
    assert view.cursor_ui.cursor_state == "item"
    assert view.cursor_ui.hover_context is not None
    assert view.cursor_ui.hover_context.selected_item_name is not None
    view.scene_section.selected_item_id = None

    # 5. Active modal suppresses hover updates and resets to default
    view.narrative_coordinator.dialog_ui.show_dialog(text="Hello!", speaker="NPC")
    view.on_mouse_motion(500.0, 100.0, 1.0, 1.0)
    assert view.cursor_ui.cursor_state == "default"
    assert view.cursor_ui.hover_context is None
    view.narrative_coordinator.dialog_ui.advance()

    # 6. Leaving window restores OS cursor visibility
    view.on_mouse_leave(0.0, 0.0)
    assert view.cursor_ui.is_pointer_in_window is False
    mock_window.set_mouse_visible.assert_called_with(True)
