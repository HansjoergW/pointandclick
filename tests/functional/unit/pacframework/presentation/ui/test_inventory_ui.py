from pathlib import Path

import arcade

from pacframework.core.inventory import InventoryManager
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
ITEMS_FILE = TEST_RESOURCES_DIR / "data" / "items.json"


class TestInventoryUI:
    """Tests for the DefaultInventoryUI bar overlay."""

    def test_item_selection(self):
        inv = InventoryManager(ITEMS_FILE)
        inv.add_item("key_primary")
        inv_ui = DefaultInventoryUI(inv)

        assert inv_ui.get_selected_item() is None
        inv_ui.select_item("key_primary")
        assert inv_ui.get_selected_item() == "key_primary"

        inv_ui.select_item(None)
        assert inv_ui.get_selected_item() is None

    def test_click_selection_and_toggle(self):
        inv = InventoryManager(ITEMS_FILE)
        inv.add_item("key_primary")
        inv_ui = DefaultInventoryUI(inv)
        inv_ui.enabled = True

        # Click inside slot 1 (start_x=90, width=110 -> x=130, y=20)
        inv_ui.on_mouse_press(130, y=20, button=1, modifiers=0)
        assert inv_ui.get_selected_item() == "key_primary"

        # Toggle deselect on clicking same slot
        inv_ui.on_mouse_press(130, y=20, button=1, modifiers=0)
        assert inv_ui.get_selected_item() is None

    def test_right_click_deselect(self):
        inv = InventoryManager(ITEMS_FILE)
        inv.add_item("key_primary")
        inv_ui = DefaultInventoryUI(inv)
        inv_ui.enabled = True
        inv_ui.select_item("key_primary")

        # Right click anywhere deselects
        inv_ui.on_mouse_press(130, y=20, button=arcade.MOUSE_BUTTON_RIGHT, modifiers=0)
        assert inv_ui.get_selected_item() is None

    def test_draw_headless(self):
        inv = InventoryManager(ITEMS_FILE)
        inv.add_item("key_primary")
        inv_ui = DefaultInventoryUI(inv)
        inv_ui.enabled = True
        inv_ui.draw(screen_width=640, screen_height=360)
        inv_ui.select_item("key_primary")
        inv_ui.draw(screen_width=640, screen_height=360)

    def test_hover_and_tooltip(self):
        inv = InventoryManager(ITEMS_FILE)
        inv.add_item("key_primary")
        inv_ui = DefaultInventoryUI(inv)
        inv_ui.enabled = True

        assert inv_ui.hovered_item_id is None

        # Hover over the first slot (x=130, y=20)
        inv_ui.on_mouse_motion(130, y=20, dx=0, dy=0)
        assert inv_ui.hovered_item_id == "key_primary"
        assert inv_ui.mouse_x == 130
        assert inv_ui.mouse_y == 20

        # Hover outside slots (x=20, y=20)
        inv_ui.on_mouse_motion(20, y=20, dx=0, dy=0)
        assert inv_ui.hovered_item_id is None

        # Hover over slot again
        inv_ui.on_mouse_motion(130, y=20, dx=0, dy=0)
        assert inv_ui.hovered_item_id == "key_primary"

        # Move mouse high (y=50) -> tooltip should clear when drawing
        inv_ui.on_mouse_motion(130, y=50, dx=0, dy=0)
        inv_ui.draw(screen_width=640, screen_height=360)
        assert inv_ui.hovered_item_id is None

    def test_draw_with_active_tooltip_and_clamps(self):
        win = arcade.Window(640, 360, visible=False)
        inv = InventoryManager(ITEMS_FILE)
        inv.add_item("key_primary")
        inv_ui = DefaultInventoryUI(inv)
        inv_ui.enabled = True

        # Left edge clamp
        inv_ui.hovered_item_id = "key_primary"
        inv_ui.mouse_x = 10
        inv_ui.mouse_y = 20
        inv_ui.draw(screen_width=640, screen_height=360)

        # Right edge clamp
        inv_ui.hovered_item_id = "key_primary"
        inv_ui.mouse_x = 635
        inv_ui.mouse_y = 20
        inv_ui.draw(screen_width=640, screen_height=360)

        # on_draw delegate
        inv_ui.on_draw()

        # Disabled draw
        inv_ui.enabled = False
        inv_ui.draw(screen_width=640, screen_height=360)
        win.close()
