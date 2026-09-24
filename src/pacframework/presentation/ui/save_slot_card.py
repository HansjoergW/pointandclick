"""Save slot card rendering and layout calculations for save/load dialogs."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import arcade

if TYPE_CHECKING:
    from pacframework.core.i18n.localization_manager import LocalizationManager
    from pacframework.core.savegame.models import SaveMetadataModel

logger = logging.getLogger(__name__)


class SaveSlotCardRenderer:
    """Renders individual save slot tiles with previews, badges, and metadata."""

    def __init__(
        self,
        *,
        screen_width: int = 640,
        screen_height: int = 360,
        loc: LocalizationManager | None = None,
    ) -> None:
        """Initialize SaveSlotCardRenderer.

        Args:
            screen_width: Screen viewport width.
            screen_height: Screen viewport height.
            loc: Optional LocalizationManager instance.
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.loc = loc

    def get_tile_rect(self, *, index: int) -> arcade.types.Rect:
        """Calculate screen bounds for slot index (0..9 in a 2x5 grid).

        Args:
            index: 0-based tile index.

        Returns:
            Arcade Rect specifying slot tile layout bounds.
        """
        cols = 5
        rows = 2
        col = index % cols
        row = 1 - (index // cols)  # row 1 top, row 0 bottom

        grid_margin_x = 30
        grid_bottom = 50
        grid_width = self.screen_width - (2 * grid_margin_x)
        grid_height = self.screen_height - 110

        tile_width = (grid_width - (cols - 1) * 10) / cols
        tile_height = (grid_height - (rows - 1) * 10) / rows

        left = grid_margin_x + col * (tile_width + 10)
        bottom = grid_bottom + row * (tile_height + 10)

        return arcade.rect.LBWH(left, bottom, tile_width, tile_height)

    def draw_slot_card(
        self,
        *,
        slot_id: str,
        index: int,
        rect: arcade.types.Rect,
        meta: SaveMetadataModel | None,
        is_selected: bool,
        thumbnail_tex: arcade.Texture | None,
    ) -> None:
        """Render an individual slot card with thumbnail, badge, and metadata.

        Args:
            slot_id: Identifier of the slot (e.g. 'slot_01').
            index: 1-based display index.
            rect: Bounding rectangle.
            meta: SaveMetadataModel or None if empty.
            is_selected: True if selected.
            thumbnail_tex: Preloaded preview texture or None.
        """
        # Background box
        bg_color = (40, 48, 64, 230) if meta else (25, 30, 40, 200)
        arcade.draw_rect_filled(rect, bg_color)

        border_color = (255, 215, 0, 255) if is_selected else (70, 80, 100, 255)
        border_width = 2.0 if is_selected else 1.0
        arcade.draw_rect_outline(rect, border_color, border_width)

        # Slot number badge
        arcade.draw_text(
            f"Slot {index:02d}",
            rect.left + 5,
            rect.bottom + rect.height - 12,
            (200, 200, 200, 255),
            font_size=8,
            bold=True,
        )

        if meta:
            # Thumbnail or placeholder
            thumb_rect = arcade.rect.LBWH(rect.left + 5, rect.bottom + 26, rect.width - 10, rect.height - 42)
            if thumbnail_tex:
                arcade.draw_texture_rect(thumbnail_tex, thumb_rect)
            else:
                arcade.draw_rect_filled(thumb_rect, (15, 20, 28, 255))

            # Metadata text
            date_str = meta.timestamp.strftime("%Y-%m-%d %H:%M")
            arcade.draw_text(
                meta.scene_title or meta.scene_id,
                rect.left + 5,
                rect.bottom + 14,
                (240, 240, 240, 255),
                font_size=7,
                bold=True,
            )
            arcade.draw_text(
                date_str,
                rect.left + 5,
                rect.bottom + 3,
                (160, 170, 190, 255),
                font_size=6,
            )
        else:
            empty_text = self.loc.t(key="ui.save_load.empty_slot", default="[ Empty ]") if self.loc else "[ Empty ]"
            arcade.draw_text(
                empty_text,
                rect.left + (rect.width // 2),
                rect.bottom + (rect.height // 2),
                (100, 110, 130, 255),
                font_size=8,
                anchor_x="center",
                anchor_y="center",
            )


__all__ = [
    "SaveSlotCardRenderer",
]
