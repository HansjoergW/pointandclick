"""Unit tests for PACGameplayView."""

from pathlib import Path

import arcade
import pytest

from pacframework.core.config import PACGameConfig
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.views.pac_gameplay_view import PACGameplayView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "resources"


@pytest.fixture
def default_config() -> PACGameConfig:
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets_dir=assets_path,
        scenes_dir=assets_path / "data" / "scenes",
        items_file=assets_path / "data" / "items.json",
        player_spritesheet=assets_path / "sprites" / "player" / "player_sheet.png",
        ink_story_file=assets_path / "story" / "main_story.json",
        screen_width=640,
        screen_height=360,
        screen_title="Test Adventure",
        starting_scene="scene_primary",
        initial_items=["key_secondary"],
    )


def test_mouse_motion_hover_bars(default_config: PACGameConfig):
    """Verify hover zones for menu bar and inventory bar dynamically computed."""
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(default_config)
    win.show_view(view)
    view.setup("scene_primary")

    # Hover top -> MenuUI shows
    view.on_mouse_motion(320, 350, 0, 0)
    assert view.menu_ui.enabled is True

    # Move mouse down -> MenuUI hides
    view.on_mouse_motion(320, 200, 0, 0)
    assert view.menu_ui.enabled is False

    # Hover bottom -> InventoryUI shows
    view.on_mouse_motion(130, 10, 0, 0)
    assert view.inventory_ui.enabled is True
    assert view.inventory_ui.hovered_item_id == "key_secondary"

    # Move mouse up -> InventoryUI hides
    view.on_mouse_motion(320, 100, 0, 0)
    assert view.inventory_ui.enabled is False
    win.close()


def test_gameplay_view_draw_and_clicks(default_config: PACGameConfig):
    """Verify draw calls, click routing and key events."""
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(default_config)
    win.show_view(view)
    view.setup("scene_primary")

    # 1. on_draw with different UI overlays active
    view.inventory_ui.enabled = True
    view.menu_ui.enabled = True
    view.dialog_ui.show_dialog("Test dialog")
    view.on_draw()

    # 2. on_mouse_press during active dialog
    view.on_mouse_press(320, 180, 1, 0)

    # 3. on_mouse_press with menu_ui enabled at top
    view.dialog_ui.active = False
    view.menu_ui.enabled = True
    view.on_mouse_press(30, 350, 1, 0)

    # 4. on_mouse_press with inventory_ui enabled at bottom
    view.inventory_ui.enabled = True
    view.on_mouse_press(30, 10, 1, 0)

    # 5. on_mouse_press in scene area
    view.menu_ui.enabled = False
    view.inventory_ui.enabled = False
    view.on_mouse_press(320, 180, 1, 0)

    # 6. on_key_press delegation
    view.dialog_ui.show_dialog("Dialog active")
    view.on_key_press(arcade.key.SPACE, 0)

    view.dialog_ui.active = False
    view.on_key_press(arcade.key.F3, 0)
    win.close()


def test_pac_gameplay_view_with_custom_ui_container(default_config: PACGameConfig):
    """Verify PACGameplayView accepts bundled UIContainer injection."""
    dialog_ui = DefaultDialogUI(box_height=80, margin=8, screen_width=640)
    inventory_ui = DefaultInventoryUI(None, 40, 100, 640, 360)
    menu_ui = DefaultMenuUI(bar_height=30, screen_width=640, screen_height=360)
    ui_container = UIContainer(dialog_ui=dialog_ui, inventory_ui=inventory_ui, menu_ui=menu_ui)

    view = PACGameplayView(default_config, ui=ui_container)
    assert view.dialog_ui is dialog_ui
    assert view.inventory_ui is inventory_ui
    assert view.menu_ui is menu_ui


def test_evaluate_condition_variable(default_config: PACGameConfig):
    """Verify variable evaluation against Ink story and inventory state."""
    view = PACGameplayView(default_config)
    view.setup("scene_primary")

    # Inventory check fallback: has_key_secondary
    assert view.evaluate_condition_variable("has_key_secondary") is True
    assert view.evaluate_condition_variable("has_non_existent_item") is False
