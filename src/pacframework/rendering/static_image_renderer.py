"""Renderer utility for static images and scenery objects."""

import contextlib
import logging

import arcade

from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.rendering.layout import calculate_entity_sprite_rect

logger = logging.getLogger(__name__)


class StaticImageRenderer:
    """Renders static image textures anchored at their bottom-center ground pivot using Arcade."""

    @staticmethod
    def draw_texture(
        *,
        texture: arcade.Texture | None,
        position: Point,
        size: Dimension | None = None,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        render_y_offset: float = 0.0,
    ) -> None:
        """Render a texture anchored at bottom-center ``position`` with optional explicit ``size``.

        Args:
            texture: The arcade Texture to draw, or None to skip.
            position: Bottom-center ground anchor Point.
            size: Optional explicit target Dimension in virtual pixels, or None for native texture size.
            anchor_offset_y: Vertical pixels from image bottom to ground-contact baseline.
            elevation: Hover height in unscaled virtual pixels applied vertically to draw_y.
            render_y_offset: Runtime dynamic vertical drift delta in unscaled virtual pixels.
        """
        if not texture:
            return

        native_w = float(texture.width) if texture.width > 0 else float(size.width if size is not None else 1.0)
        native_h = float(texture.height) if texture.height > 0 else float(size.height if size is not None else 1.0)
        scale_x = (float(size.width) / native_w) if (size is not None and native_w > 0) else 1.0
        scale_y = (float(size.height) / native_h) if (size is not None and native_h > 0) else 1.0

        draw_x, draw_y, draw_width, draw_height = calculate_entity_sprite_rect(
            x=float(position.x),
            y=float(position.y),
            frame_width=native_w,
            frame_height=native_h,
            scale_x=scale_x,
            scale_y=scale_y,
            anchor_offset_y=float(anchor_offset_y),
            elevation=float(elevation),
            render_y_offset=float(render_y_offset),
        )
        rect = arcade.rect.LBWH(draw_x, draw_y, draw_width, draw_height)

        with contextlib.suppress(RuntimeError):
            arcade.draw_texture_rect(texture, rect)
