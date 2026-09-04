"""Inventory UI Bar — Renders player inventory items in a bottom screen overlay.

Provides a bottom bar overlay section displaying collected item slots,
supporting item selection for interaction with scene hotspots.
"""

import logging
from typing import Any

import arcade

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.inventory import InventoryManager

logger = logging.getLogger(__name__)


class DefaultInventoryUI(arcade.Section):
    """Arcade Section rendering player inventory items in a bottom bar overlay."""

    def __init__(
        self,
        *,
        inventory: InventoryManager | None = None,
        bar_height: int = 45,
        slot_width: int = 110,
        screen_size: tuple[int, int] = (640, 360),
        loc: LocalizationManager | None = None,
    ) -> None:
        """Initialize the InventoryUI section overlay.

        Args:
            inventory: InventoryManager instance to display.
            bar_height: Height of the bottom UI bar in pixels.
            slot_width: Width of each item slot in pixels.
            screen_size: (width, height) viewport dimensions.
            loc: Optional LocalizationManager instance.
        """
        screen_width, screen_height = screen_size
        bottom_y = 0
        try:
            super().__init__(
                left=0,
                bottom=bottom_y,
                width=screen_width,
                height=bar_height,
                enabled=False,  # Hidden by default until hovered at bottom
            )
        except Exception:
            # Fallback for headless test environments without active arcade window
            self._left = 0
            self._bottom = bottom_y
            self._width = screen_width
            self._height = bar_height
            self._enabled = False

        self.inventory: InventoryManager = inventory or InventoryManager()
        self.loc: LocalizationManager | None = loc
        self.selected_item_id: str | None = None
        self.hovered_item_id: str | None = None
        self.bar_height: int = bar_height
        self.slot_width: int = slot_width
        self.texture_cache: dict[str, arcade.Texture | None] = {}
        self.mouse_x: float = 0.0
        self.mouse_y: float = 0.0

    def select_item(self, *, item_id: str | None) -> None:
        """Set the currently selected item ID.

        Args:
            item_id: The item ID to select, or None to deselect.
        """
        if item_id is not None and not self.inventory.has_item(item_id=item_id):
            logger.warning("Attempted to select item not in inventory: %s", item_id)
            self.selected_item_id = None
            return

        self.selected_item_id = item_id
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
        bar_bottom = 0
        bar_rect = arcade.rect.LBWH(0, bar_bottom, screen_width, self.bar_height)
        arcade.draw_rect_filled(bar_rect, (20, 24, 34, 230))
        arcade.draw_line(0, self.bar_height, screen_width, self.bar_height, (80, 90, 110, 255), 2)
        inv_title = self.loc.t(key="ui.inventory.title", default="INVENTAR") if self.loc else "INVENTAR"
        inv_label = f"{inv_title.upper()}:"
        arcade.draw_text(
            inv_label,
            15,
            bar_bottom + (self.bar_height // 2),
            (180, 190, 200, 255),
            font_size=10,
            bold=True,
            anchor_y="center",
        )

    def draw_slot(self, *, item_id: str, rect: arcade.types.Rect, is_selected: bool) -> None:
        """Render an individual item slot and its icon or text.

        Args:
            item_id: Unique identifier of the inventory item.
            rect: Rectangular bounds for the slot.
            is_selected: True if this slot is currently active/selected.
        """
        slot_bg = (40, 48, 64, 255) if not is_selected else (60, 70, 95, 255)
        arcade.draw_rect_filled(rect, slot_bg)

        slot_border = (255, 215, 0, 255) if is_selected else (90, 100, 120, 255)
        arcade.draw_rect_outline(rect, slot_border, 2.0 if is_selected else 1.0)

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

        tooltip_x = self.mouse_x
        tooltip_y = self.mouse_y + 20
        box_w = max(80, len(hovered_name) * 7 + 10)
        box_h = 24

        bg_rect = arcade.rect.LBWH(tooltip_x, tooltip_y, box_w, box_h)
        arcade.draw_rect_filled(bg_rect, (15, 18, 26, 230))
        arcade.draw_rect_outline(bg_rect, (200, 180, 100, 255), 1)

        resolved_name = self.loc.t(key=hovered_name, default=hovered_name) if self.loc else hovered_name
        arcade.draw_text(
            resolved_name,
            tooltip_x + (box_w // 2),
            tooltip_y + (box_h // 2),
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

            start_x = 90
            slot_height = self.bar_height - 10
            slot_y = 5

            for idx, item_id in enumerate(self.inventory.items):
                slot_x = start_x + (idx * (self.slot_width + 8))
                if slot_x + self.slot_width > screen_width - 15:
                    break

                rect = arcade.rect.LBWH(slot_x, slot_y, self.slot_width, slot_height)
                self.draw_slot(item_id=item_id, rect=rect, is_selected=(item_id == self.selected_item_id))

            if self.mouse_y > self.bar_height:
                self.hovered_item_id = None

            self.draw_tooltip(screen_width=screen_width, screen_height=screen_height)
        except RuntimeError as e:
            logger.debug("Skipping InventoryUI draw (no window context): %s", e)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Handle mouse movement within bottom inventory bar to track hovered item.

        Args:
            x: Screen X coordinate of mouse.
            y: Screen Y coordinate of mouse.
            dx: Movement delta X.
            dy: Movement delta Y.
        """
        self.mouse_x = x
        self.mouse_y = y

        if y > self.bar_height or y < 0:
            self.hovered_item_id = None
            return

        start_x = 90
        self.hovered_item_id = None
        for idx, item_id in enumerate(self.inventory.items):
            slot_x = start_x + (idx * (self.slot_width + 8))
            if slot_x <= x <= slot_x + self.slot_width:
                self.hovered_item_id = item_id
                break

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse click inside bottom inventory bar.

        Args:
            x: Screen X coordinate of click.
            y: Screen Y coordinate of click.
            button: Mouse button pressed.
            modifiers: Active modifier keys.
        """
        if not self.enabled:
            return

        if button == arcade.MOUSE_BUTTON_RIGHT:
            self.select_item(item_id=None)
            return

        start_x = 90
        clicked_item: str | None = None

        for idx, item_id in enumerate(self.inventory.items):
            slot_x = start_x + (idx * (self.slot_width + 8))
            if slot_x <= x <= slot_x + self.slot_width:
                clicked_item = item_id
                break

        if clicked_item:
            if clicked_item == self.selected_item_id:
                self.select_item(item_id=None)
            else:
                self.select_item(item_id=clicked_item)
        else:
            self.select_item(item_id=None)
