"""Inventory slot layout engine and coordinate hit-testing."""

from __future__ import annotations

from collections.abc import Sequence

import arcade

from pacframework.core.navigation.geometry import Point


class InventorySlotLayout:
    """Calculates slot geometries and hit-testing for inventory bars."""

    def __init__(
        self,
        *,
        bar_height: int = 45,
        slot_width: int = 110,
        start_x: int = 90,
        slot_gap: int = 8,
    ) -> None:
        """Initialize InventorySlotLayout.

        Args:
            bar_height: Height of the inventory bar.
            slot_width: Width of an individual slot.
            start_x: Left horizontal offset where slots start.
            slot_gap: Horizontal spacing between slots.
        """
        self.bar_height = bar_height
        self.slot_width = slot_width
        self.start_x = start_x
        self.slot_gap = slot_gap

    def get_slot_x(self, *, index: int) -> int:
        """Get the left X coordinate of a slot by its sequential index.

        Args:
            index: Zero-based item index.

        Returns:
            Left X position in screen coordinates.
        """
        return self.start_x + (index * (self.slot_width + self.slot_gap))

    def get_slot_rect(self, *, index: int) -> arcade.types.Rect:
        """Calculate the bounding rectangle for a given slot index.

        Args:
            index: Zero-based slot index.

        Returns:
            arcade.types.Rect for the slot.
        """
        slot_x = self.get_slot_x(index=index)
        slot_height = self.bar_height - 10
        slot_y = 5
        return arcade.rect.LBWH(slot_x, slot_y, self.slot_width, slot_height)

    def hit_test(self, *, position: Point, items: Sequence[str]) -> str | None:
        """Find the item ID under coordinates position, if any.

        Args:
            position: Screen coordinate point.
            items: Current sequence of item IDs.

        Returns:
            The item ID located under the coordinates, or None.
        """
        if position.y > self.bar_height or position.y < 0:
            return None

        for idx, item_id in enumerate(items):
            slot_x = self.get_slot_x(index=idx)
            if slot_x <= position.x <= slot_x + self.slot_width:
                return item_id
        return None

    def calculate_tooltip_rect(
        self,
        *,
        position: Point,
        text_length: int,
    ) -> arcade.types.Rect:
        """Calculate bounding rectangle for hovered item tooltip.

        Args:
            position: Screen coordinate point of the cursor.
            text_length: Character length of the tooltip label.

        Returns:
            arcade.types.Rect for the tooltip background.
        """
        box_w = max(80, text_length * 7 + 10)
        box_h = 24
        return arcade.rect.LBWH(position.x, position.y + 20, box_w, box_h)

    def draw_slot_box(
        self,
        *,
        rect: arcade.types.Rect,
        is_selected: bool,
    ) -> None:
        """Render background and outline for an individual slot.

        Args:
            rect: Rectangular bounds for the slot.
            is_selected: True if slot is selected.
        """
        slot_bg = (40, 48, 64, 255) if not is_selected else (60, 70, 95, 255)
        arcade.draw_rect_filled(rect, slot_bg)
        slot_border = (255, 215, 0, 255) if is_selected else (90, 100, 120, 255)
        arcade.draw_rect_outline(rect, slot_border, 2.0 if is_selected else 1.0)

    def draw_tooltip_box(
        self,
        *,
        rect: arcade.types.Rect,
    ) -> None:
        """Render background box for an item tooltip.

        Args:
            rect: Rectangular bounds of tooltip.
        """
        arcade.draw_rect_filled(rect, (15, 18, 26, 230))
        arcade.draw_rect_outline(rect, (200, 180, 100, 255), 1)

    def draw_bar_background(
        self,
        *,
        screen_width: int,
        label_text: str = "INVENTAR:",
    ) -> None:
        """Render inventory background bar and label.

        Args:
            screen_width: Width of the render screen.
            label_text: Label text displayed on the left.
        """
        bar_rect = arcade.rect.LBWH(0, 0, screen_width, self.bar_height)
        arcade.draw_rect_filled(bar_rect, (20, 24, 34, 230))
        arcade.draw_line(0, self.bar_height, screen_width, self.bar_height, (80, 90, 110, 255), 2)
        arcade.draw_text(
            label_text,
            15,
            self.bar_height // 2,
            (180, 190, 200, 255),
            font_size=10,
            bold=True,
            anchor_y="center",
        )


__all__ = [
    "InventorySlotLayout",
]
