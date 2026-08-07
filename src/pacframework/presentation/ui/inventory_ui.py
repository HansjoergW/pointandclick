"""Inventory UI Bar — Renders player inventory items in a bottom screen overlay.

Provides a bottom bar overlay section displaying collected item slots,
supporting item selection for interaction with scene hotspots.
"""

import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.core.scene.inventory import Inventory

logger = logging.getLogger(__name__)


class InventoryUI(arcade.Section):
    """Arcade Section rendering player inventory items in a bottom bar overlay."""

    def __init__(
        self,
        inventory: Inventory | None = None,
        bar_height: int = 45,
        slot_width: int = 110,
        screen_width: int = 640,
        screen_height: int = 360,
    ) -> None:
        """Initialize the InventoryUI section overlay.

        Args:
            inventory: Inventory instance to display.
            bar_height: Height of the bottom UI bar in pixels.
            slot_width: Width of each item slot in pixels.
            screen_width: Viewport width.
            screen_height: Viewport height.
        """
        bottom_y = 0
        try:
            super().__init__(
                left=0,
                bottom=bottom_y,
                width=screen_width,
                height=bar_height,
                enabled=False,  # Hidden by default until hovered at bottom
            )
        except RuntimeError:
            self._left = 0
            self._bottom = bottom_y
            self._width = screen_width
            self._height = bar_height
            self._enabled = False

        self.inventory: Inventory = inventory or Inventory()
        self.selected_item_id: str | None = None
        self.bar_height: int = bar_height
        self.slot_width: int = slot_width
        self.texture_cache: dict[str, arcade.Texture] = {}
        self.mouse_x: float = 0.0
        self.mouse_y: float = 0.0
        self.hovered_item_id: str | None = None

    def select_item(self, item_id: str | None) -> None:
        """Select an item or clear current selection.

        Args:
            item_id: Item ID to select, or None to deselect.
        """
        if item_id is None or self.inventory.has_item(item_id):
            self.selected_item_id = item_id
            logger.info("Selected inventory item: %s", item_id)

    def clear_selection(self) -> None:
        """Deselect currently active inventory item."""
        self.select_item(None)

    def get_selected_item(self) -> str | None:
        """Get the currently selected item ID.

        Returns:
            The selected item ID or None.
        """
        return self.selected_item_id

    def on_draw(self) -> None:
        """Draw the bottom inventory UI bar and item slots."""
        self.draw(int(self.width), int(self.height))

    def draw(self, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the inventory bar graphics and item slots.

        Args:
            screen_width: Viewport width.
            screen_height: Viewport height.
        """
        if not self.enabled:
            return

        try:
            bar_bottom = 0
            bar_rect = arcade.rect.LBWH(0, bar_bottom, screen_width, self.bar_height)

            # Draw background bar (dark semi-transparent)
            bg_color = (20, 24, 34, 230)
            arcade.draw_rect_filled(bar_rect, bg_color)

            # Draw top border line
            border_color = (80, 90, 110, 255)
            arcade.draw_line(0, self.bar_height, screen_width, self.bar_height, border_color, 2)

            # Draw inventory label at left edge
            label_color = (180, 190, 200, 255)
            arcade.draw_text(
                "INVENTAR:",
                15,
                bar_bottom + (self.bar_height // 2),
                label_color,
                font_size=10,
                bold=True,
                anchor_y="center",
            )

            # Draw Item Slots
            start_x = 90
            slot_height = self.bar_height - 10
            slot_y = bar_bottom + 5

            for idx, item_id in enumerate(self.inventory.items):
                slot_x = start_x + (idx * (self.slot_width + 8))
                if slot_x + self.slot_width > screen_width - 15:
                    break  # Stop drawing if exceeding bar width

                rect = arcade.rect.LBWH(slot_x, slot_y, self.slot_width, slot_height)
                is_selected = item_id == self.selected_item_id

                # Fill color
                slot_bg = (40, 48, 64, 255) if not is_selected else (60, 70, 95, 255)
                arcade.draw_rect_filled(rect, slot_bg)

                # Border color
                slot_border = (255, 215, 0, 255) if is_selected else (90, 100, 120, 255)
                line_width = 2.0 if is_selected else 1.0
                arcade.draw_rect_outline(rect, slot_border, line_width)

                # Fetch item name and icon from database
                item_info: dict[str, Any] | None = self.inventory.get_item_info(item_id)
                item_name = item_info.get("name", item_id) if item_info else item_id
                icon_path = item_info.get("icon") if item_info else None
                icon_texture = None

                if icon_path:
                    if icon_path not in self.texture_cache:
                        p = Path(icon_path)
                        if p.exists():
                            try:
                                self.texture_cache[icon_path] = arcade.load_texture(p)
                            except Exception as e:
                                logger.debug("Could not load texture %s: %s", icon_path, e)
                    icon_texture = self.texture_cache.get(icon_path)

                if icon_texture:
                    icon_w = 32
                    icon_h = 32
                    icon_x = slot_x + (self.slot_width - icon_w) // 2
                    icon_y = slot_y + (slot_height - icon_h) // 2
                    icon_rect = arcade.rect.LBWH(icon_x, icon_y, icon_w, icon_h)
                    arcade.draw_texture_rect(icon_texture, icon_rect)
                else:
                    text_color = (255, 225, 120, 255) if is_selected else (230, 230, 230, 255)
                    arcade.draw_text(
                        item_name,
                        slot_x + (self.slot_width // 2),
                        slot_y + (slot_height // 2),
                        text_color,
                        font_size=9,
                        bold=is_selected,
                        anchor_x="center",
                        anchor_y="center",
                    )

            # If mouse y is not within the section bounds, don't show the tooltip
            if self.mouse_y > self.bar_height:
                self.hovered_item_id = None

            # Draw hover tooltip if an item is hovered
            if self.hovered_item_id and self.enabled:
                hovered_info = self.inventory.get_item_info(self.hovered_item_id)
                hovered_name = hovered_info.get("name", self.hovered_item_id) if hovered_info else self.hovered_item_id

                # Position above the mouse pointer
                tooltip_x = self.mouse_x
                tooltip_y = self.mouse_y + 20

                text_len = len(hovered_name)
                box_w = max(80, text_len * 7 + 10)
                box_h = 20

                # Clamp tooltip position to stay within screen boundaries
                if tooltip_x - box_w // 2 < 0:
                    tooltip_x = box_w // 2
                elif tooltip_x + box_w // 2 > screen_width:
                    tooltip_x = screen_width - box_w // 2

                tooltip_rect = arcade.rect.LBWH(tooltip_x - box_w // 2, tooltip_y, box_w, box_h)

                # Draw tooltip background box (dark gray, semi-transparent)
                arcade.draw_rect_filled(tooltip_rect, (30, 35, 45, 240))
                # Draw tooltip border
                arcade.draw_rect_outline(tooltip_rect, (150, 160, 180, 255), 1.0)

                # Draw tooltip text centered inside the box
                arcade.draw_text(
                    hovered_name,
                    tooltip_x,
                    tooltip_y + (box_h // 2),
                    (255, 255, 255, 255),
                    font_size=8,
                    bold=True,
                    anchor_x="center",
                    anchor_y="center",
                )
        except RuntimeError as e:
            logger.debug("Skipping InventoryUI draw (no window context): %s", e)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Handle mouse movement within bottom inventory bar to track hovered item.

        Args:
            x: Mouse X coordinate.
            y: Mouse Y coordinate.
            dx: Mouse movement delta X.
            dy: Mouse movement delta Y.
        """
        self.mouse_x = x
        self.mouse_y = y

        # If mouse y is not within the section bounds, don't show/track the tooltip
        if y > self.bar_height or y < 0:
            self.hovered_item_id = None
            return

        # Determine if hovering over an item slot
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
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button ID.
            modifiers: Active key modifiers.
        """
        if not self.enabled:
            return

        if button == arcade.MOUSE_BUTTON_RIGHT:
            self.select_item(None)
            return

        # Check slot clicks
        start_x = 90
        clicked_item: str | None = None

        for idx, item_id in enumerate(self.inventory.items):
            slot_x = start_x + (idx * (self.slot_width + 8))
            if slot_x <= x <= slot_x + self.slot_width:
                clicked_item = item_id
                break

        if clicked_item:
            # Toggle selection if clicking already selected item
            if clicked_item == self.selected_item_id:
                self.select_item(None)
            else:
                self.select_item(clicked_item)
        else:
            self.select_item(None)
