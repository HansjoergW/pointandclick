import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.inventory import InventoryManager
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI

ITEMS_FILE = SUPPORT_RESOURCES_DIR / "data" / "items.json"


class TestInventoryUI:
    """Tests for the DefaultInventoryUI bar overlay."""

    def test_item_selection(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        inv_ui = DefaultInventoryUI(inventory=inv)

        assert inv_ui.get_selected_item() is None
        inv_ui.select_item(item_id="key_primary")
        assert inv_ui.get_selected_item() == "key_primary"

        inv_ui.select_item(item_id=None)
        assert inv_ui.get_selected_item() is None

    @pytest.mark.feature("F-FW-UI-HUD-004", hash="f1dc8")
    @pytest.mark.constraint("F-FW-UI-HUD-004-C-001", hash="f3a4f")
    def test_click_selection_and_toggle(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        inv_ui = DefaultInventoryUI(inventory=inv)
        inv_ui.enabled = True

        # Click inside slot 1 (start_x=90, width=110 -> x=130, y=20)
        inv_ui.on_mouse_press(x=130.0, y=20.0, button=1, modifiers=0)
        assert inv_ui.get_selected_item() == "key_primary"

        # Toggle deselect on clicking same slot
        inv_ui.on_mouse_press(x=130.0, y=20.0, button=1, modifiers=0)
        assert inv_ui.get_selected_item() is None

    def test_right_click_deselect(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        inv_ui = DefaultInventoryUI(inventory=inv)
        inv_ui.enabled = True
        inv_ui.select_item(item_id="key_primary")

        # Right click anywhere deselects
        inv_ui.on_mouse_press(x=130.0, y=20.0, button=arcade.MOUSE_BUTTON_RIGHT, modifiers=0)
        assert inv_ui.get_selected_item() is None

    @pytest.mark.feature("F-FW-INTERACTION-INVENTORY-008", hash="e9005")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-005", hash="b06fb")
    def test_right_click_item_with_no_selection_publishes_item_examined_event(self) -> None:
        """Verify right-clicking an item slot with no active selection publishes ItemExaminedEvent."""
        from pacframework.core.events import EventBus, ItemExaminedEvent

        event_bus = EventBus()
        examined: list[ItemExaminedEvent] = []
        event_bus.subscribe(event_type=ItemExaminedEvent, handler=lambda *, event: examined.append(event))

        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        inv_ui = DefaultInventoryUI(inventory=inv, event_bus=event_bus)
        inv_ui.enabled = True

        # RMB on slot 1 with no item selected -> emits ItemExaminedEvent
        consumed = inv_ui.on_mouse_press(x=130.0, y=20.0, button=arcade.MOUSE_BUTTON_RIGHT, modifiers=0)
        assert consumed is True
        assert examined == [ItemExaminedEvent(item_id="key_primary")]

        # RMB on slot 1 while an item IS selected -> deselects without emitting ItemExaminedEvent
        inv_ui.select_item(item_id="key_primary")
        consumed_deselect = inv_ui.on_mouse_press(x=130.0, y=20.0, button=arcade.MOUSE_BUTTON_RIGHT, modifiers=0)
        assert consumed_deselect is True
        assert inv_ui.get_selected_item() is None
        assert len(examined) == 1

    @pytest.mark.constraint("F-FW-UI-HUD-004-C-004", hash="8e9de")
    def test_click_second_item_publishes_item_combined_event(self) -> None:
        """Verify clicking a second item while one is selected emits ItemCombinedEvent."""
        from pacframework.core.events import EventBus, ItemCombinedEvent

        event_bus = EventBus()
        captured: list[ItemCombinedEvent] = []
        event_bus.subscribe(event_type=ItemCombinedEvent, handler=lambda *, event: captured.append(event))

        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.item_db["item_second"] = {"id": "item_second", "name": "Second Item"}
        inv.add_item(item_id="key_primary")
        inv.add_item(item_id="item_second")

        inv_ui = DefaultInventoryUI(inventory=inv, event_bus=event_bus)
        inv_ui.enabled = True

        # Select slot 1 (start_x=90, width=110 -> x=130)
        inv_ui.on_mouse_press(x=130.0, y=20.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
        assert inv_ui.get_selected_item() == "key_primary"
        assert captured == []

        # Click slot 2 (start_x=90 + 110 + 10 = 210 -> x=250) -> publishes ItemCombinedEvent, does not switch selection
        inv_ui.on_mouse_press(x=250.0, y=20.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
        assert captured == [ItemCombinedEvent(source_item_id="key_primary", target_item_id="item_second")]
        assert inv_ui.get_selected_item() == "key_primary"

        # Click empty bar space (x=20) -> deselects
        inv_ui.on_mouse_press(x=20.0, y=20.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
        assert inv_ui.get_selected_item() is None

    def test_draw_headless(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        inv_ui = DefaultInventoryUI(inventory=inv)
        inv_ui.enabled = True
        inv_ui.draw(screen_width=640, screen_height=360)
        inv_ui.select_item(item_id="key_primary")
        inv_ui.draw(screen_width=640, screen_height=360)

    def test_hover_and_tooltip(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        inv_ui = DefaultInventoryUI(inventory=inv)
        inv_ui.enabled = True

        assert inv_ui.hovered_item_id is None

        # Hover over the first slot (x=130, y=20)
        inv_ui.on_mouse_motion(x=130.0, y=20.0, dx=0.0, dy=0.0)
        assert inv_ui.hovered_item_id == "key_primary"
        assert inv_ui.mouse_x == 130.0
        assert inv_ui.mouse_y == 20.0

        # Hover outside slots (x=20, y=20)
        inv_ui.on_mouse_motion(x=20.0, y=20.0, dx=0.0, dy=0.0)
        assert inv_ui.hovered_item_id is None

        # Hover over slot again
        inv_ui.on_mouse_motion(x=130.0, y=20.0, dx=0.0, dy=0.0)
        assert inv_ui.hovered_item_id == "key_primary"

        # Move mouse high (y=50) -> tooltip should clear when drawing
        inv_ui.on_mouse_motion(x=130.0, y=50.0, dx=0.0, dy=0.0)
        inv_ui.draw(screen_width=640, screen_height=360)
        assert inv_ui.hovered_item_id is None

    def test_draw_with_active_tooltip_and_clamps(self):
        win = arcade.Window(width=640, height=360, visible=False)
        try:
            inv = InventoryManager(items_file=ITEMS_FILE)
            inv.add_item(item_id="key_primary")
            inv_ui = DefaultInventoryUI(inventory=inv)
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
        finally:
            win.close()
