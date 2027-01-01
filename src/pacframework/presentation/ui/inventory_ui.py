"""Inventory UI Bar — Renders player inventory items in a bottom screen overlay.

Provides a bottom bar overlay section displaying collected item slots,
supporting item selection for interaction with scene hotspots.
"""

import logging
from typing import Any

import arcade

from pacframework.core.events import (
    ClearSelectedItemRequestedEvent,
    ItemCombinedEvent,
    ItemExaminedEvent,
    ItemSelectedEvent,
)
from pacframework.core.events.bus import EventBus
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.inventory.inventory_manager import InventoryManager
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.ui.inventory_layout import InventorySlotLayout
from pacframework.presentation.ui.protocols import InventoryUIProtocol

logger = logging.getLogger(__name__)


class DefaultInventoryUI(InventoryUIProtocol):
    """Presentation UI rendering player inventory items in a bottom bar overlay."""

    def __init__(
        self,
        *,
        inventory: InventoryManager | None = None,
        bar_height: int = 45,
        slot_width: int = 110,
        screen_size: tuple[int, int] = (640, 360),
        loc: LocalizationManager | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        """Initialize the InventoryUI overlay.

        Args:
            inventory: InventoryManager instance to display.
            bar_height: Height of the bottom UI bar in pixels.
            slot_width: Width of each item slot in pixels.
            screen_size: (width, height) viewport dimensions.
            loc: Optional LocalizationManager instance.
            event_bus: Optional EventBus instance for publishing ItemSelectedEvent.
        """
        screen_width, screen_height = screen_size
        self.width = screen_width
        self.height = bar_height
        self._enabled = False

        self.inventory: InventoryManager = inventory or InventoryManager()
        self.loc: LocalizationManager | None = loc
        self.event_bus: EventBus | None = event_bus
        self._selected_item_id: str | None = None
        self._hovered_item_id: str | None = None
        self.layout: InventorySlotLayout = InventorySlotLayout(
            bar_height=bar_height,
            slot_width=slot_width,
            start_x=90,
            slot_gap=8,
        )
        self.texture_cache: dict[str, arcade.Texture | None] = {}
        self.mouse_x: float = 0.0
        self.mouse_y: float = 0.0
        self._priority: int = 100

        if self.event_bus is not None:
            self.event_bus.subscribe(
                event_type=ClearSelectedItemRequestedEvent,
                handler=lambda event: self.clear_selection(),
            )

    @property
    def selected_item_id(self) -> str | None:
        """Currently selected item ID."""
        return self._selected_item_id

    @selected_item_id.setter
    def selected_item_id(self, value: str | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set selected item ID."""
        self._selected_item_id = value

    @property
    def hovered_item_id(self) -> str | None:
        """Currently hovered item ID."""
        return self._hovered_item_id

    @hovered_item_id.setter
    def hovered_item_id(self, value: str | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set hovered item ID."""
        self._hovered_item_id = value

    @property
    def bar_height(self) -> int:
        """Height of inventory bar in pixels."""
        return self.layout.bar_height

    @bar_height.setter
    def bar_height(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set inventory bar height."""
        self.layout.bar_height = value

    @property
    def slot_width(self) -> int:
        """Width of each slot in pixels."""
        return self.layout.slot_width

    @slot_width.setter
    def slot_width(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set slot width."""
        self.layout.slot_width = value

    @property
    def priority(self) -> int:
        """Return layer priority (default 100 for inventory bar)."""
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set layer priority."""
        self._priority = value

    @property
    def enabled(self) -> bool:
        """Whether the inventory UI bar is enabled/visible."""
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set enabled status."""
        self._enabled = value

    @property
    def is_visible(self) -> bool:
        """Whether the inventory UI bar is visible."""
        return self._enabled

    @is_visible.setter
    def is_visible(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set visibility status."""
        self._enabled = value

    @property
    def is_modal(self) -> bool:
        """Whether this UI element is modal (False for inventory bar)."""
        return False

    @property
    def pauses_gameplay(self) -> bool:
        """Whether this UI element pauses gameplay (False for inventory bar)."""
        return False

    def select_item(self, *, item_id: str | None) -> None:
        """Set the currently selected item ID.

        Args:
            item_id: The item ID to select, or None to deselect.
        """
        if item_id is not None and not self.inventory.has_item(item_id=item_id):
            logger.warning("Attempted to select item not in inventory: %s", item_id)
            self.selected_item_id = None
            if self.event_bus is not None:
                self.event_bus.publish(event=ItemSelectedEvent(item_id=None))
            return

        self.selected_item_id = item_id
        if self.event_bus is not None:
            self.event_bus.publish(event=ItemSelectedEvent(item_id=item_id))

        if item_id:
            logger.info("Selected inventory item: %s", item_id)
        else:
            logger.info("Deselected inventory item.")

    def clear_selection(self) -> None:
        """Deselect currently active inventory item."""
        self.select_item(item_id=None)

    def get_selected_item(self) -> str | None:
        """Retrieve the currently selected item ID.

        Returns:
            The selected item ID or None.
        """
        return self.selected_item_id

    def on_draw(self) -> None:
        """Draw the bottom inventory UI bar and item slots."""
        self.draw(screen_width=int(self.width), screen_height=int(self.height))

    def draw_background(self, *, screen_width: int, screen_height: int) -> None:
        """Render inventory background bar and label.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        inv_title = self.loc.t(key="ui.inventory.title", default="INVENTAR") if self.loc else "INVENTAR"
        self.layout.draw_bar_background(screen_width=screen_width, label_text=f"{inv_title.upper()}:")

    def draw_slot(self, *, item_id: str, rect: arcade.types.Rect, is_selected: bool) -> None:
        """Render an individual item slot and its icon or text.

        Args:
            item_id: Unique identifier of the inventory item.
            rect: Rectangular bounds for the slot.
            is_selected: True if this slot is currently active/selected.
        """
        self.layout.draw_slot_box(rect=rect, is_selected=is_selected)

        item_info: dict[str, Any] | None = self.inventory.get_item_info(item_id=item_id)
        item_name = item_info.get("name", item_id) if item_info else item_id
        icon_path = item_info.get("icon") if item_info else None
        icon_texture = self._get_cached_texture(icon_path=icon_path) if icon_path else None

        if icon_texture:
            icon_w, icon_h = 32, 32
            icon_x = rect.left + (rect.width - icon_w) // 2
            icon_y = rect.bottom + (rect.height - icon_h) // 2
            arcade.draw_texture_rect(icon_texture, arcade.rect.LBWH(icon_x, icon_y, icon_w, icon_h))
        else:
            text_color = (255, 225, 120, 255) if is_selected else (230, 230, 230, 255)
            arcade.draw_text(
                item_name,
                rect.left + (rect.width // 2),
                rect.bottom + (rect.height // 2),
                text_color,
                font_size=9,
                bold=is_selected,
                anchor_x="center",
                anchor_y="center",
            )

    def draw_tooltip(self, *, screen_width: int, screen_height: int) -> None:
        """Render tooltip above cursor for hovered item.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        if not self.hovered_item_id or not self.enabled:
            return

        hovered_info = self.inventory.get_item_info(item_id=self.hovered_item_id)
        hovered_name = hovered_info.get("name", self.hovered_item_id) if hovered_info else self.hovered_item_id

        bg_rect = self.layout.calculate_tooltip_rect(
            position=Point(x=self.mouse_x, y=self.mouse_y),
            text_length=len(hovered_name),
        )
        self.layout.draw_tooltip_box(rect=bg_rect)

        resolved_name = self.loc.t(key=hovered_name, default=hovered_name) if self.loc else hovered_name
        arcade.draw_text(
            resolved_name,
            bg_rect.left + (bg_rect.width // 2),
            bg_rect.bottom + (bg_rect.height // 2),
            (255, 255, 255, 255),
            font_size=9,
            anchor_x="center",
            anchor_y="center",
        )

    def _get_cached_texture(self, *, icon_path: str) -> arcade.Texture | None:
        if icon_path not in self.texture_cache:
            try:
                self.texture_cache[icon_path] = arcade.load_texture(icon_path)
            except Exception as e:
                logger.debug("Failed to load icon texture for %s: %s", icon_path, e)
                self.texture_cache[icon_path] = None
        return self.texture_cache.get(icon_path)

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the inventory bar graphics and item slots.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        if not self.enabled:
            return

        try:
            self.draw_background(screen_width=screen_width, screen_height=screen_height)

            for idx, item_id in enumerate(self.inventory.items):
                slot_x = self.layout.get_slot_x(index=idx)
                if slot_x + self.slot_width > screen_width - 15:
                    break

                rect = self.layout.get_slot_rect(index=idx)
                self.draw_slot(item_id=item_id, rect=rect, is_selected=(item_id == self.selected_item_id))

            if self.mouse_y > self.bar_height:
                self.hovered_item_id = None

            self.draw_tooltip(screen_width=screen_width, screen_height=screen_height)
        except RuntimeError as e:
            logger.debug("Skipping InventoryUI draw (no window context): %s", e)

    def update(self, *, delta_time: float) -> None:
        """Update inventory UI state.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        pass

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Handle mouse movement within bottom inventory bar to track hovered item.

        Args:
            x: Screen X coordinate of mouse.
            y: Screen Y coordinate of mouse.
            dx: Movement delta X.
            dy: Movement delta Y.

        Returns:
            True if mouse is inside the inventory bar.
        """
        self.mouse_x = x
        self.mouse_y = y

        if not self.enabled:
            self.hovered_item_id = None
            return False

        self.hovered_item_id = self.layout.hit_test(
            position=Point(x=x, y=y),
            items=self.inventory.items,
        )
        return bool(0 <= y <= self.bar_height)

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse click inside bottom inventory bar.

        Args:
            x: Screen X coordinate of click.
            y: Screen Y coordinate of click.
            button: Mouse button pressed.
            modifiers: Active modifier keys.

        Returns:
            True if click was inside inventory bar bounds and consumed.
        """
        if not self.enabled or y > self.bar_height or y < 0:
            return False

        if button == arcade.MOUSE_BUTTON_RIGHT:
            if self.selected_item_id is not None:
                self.select_item(item_id=None)
                return True
            clicked_item = self.layout.hit_test(
                position=Point(x=x, y=y),
                items=self.inventory.items,
            )
            if clicked_item is not None and self.event_bus is not None:
                self.event_bus.publish(event=ItemExaminedEvent(item_id=clicked_item))
            return True

        clicked_item = self.layout.hit_test(
            position=Point(x=x, y=y),
            items=self.inventory.items,
        )

        if clicked_item:
            if self.selected_item_id is not None:
                if clicked_item == self.selected_item_id:
                    self.select_item(item_id=None)
                elif self.event_bus is not None:
                    self.event_bus.publish(
                        event=ItemCombinedEvent(
                            source_item_id=self.selected_item_id,
                            target_item_id=clicked_item,
                        )
                    )
            else:
                self.select_item(item_id=clicked_item)
        else:
            self.select_item(item_id=None)
        return True

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release event.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            button: Mouse button.
            modifiers: Active modifier keys.

        Returns:
            True if handled inside inventory bar bounds.
        """
        return bool(self.enabled and 0 <= y <= self.bar_height)

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle key press event.

        Args:
            symbol: Pressed keycode.
            modifiers: Active modifier keys.

        Returns:
            True if handled.
        """
        return False


__all__ = [
    "DefaultInventoryUI",
]
