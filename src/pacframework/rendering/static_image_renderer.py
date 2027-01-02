"""Renderer utility for static images and scenery objects."""

import contextlib
import logging

import arcade

from pacframework.rendering.layout import calculate_entity_sprite_rect

logger = logging.getLogger(__name__)


class StaticImageRenderer:
    """Renders static image textures anchored at their bottom-center ground pivot using Arcade."""

    @staticmethod
    def draw_texture(
        *,
        texture: arcade.Texture | None,
        x: float,
        y: float,
        width: float | None = None,
        height: float | None = None,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        render_y_offset: float = 0.0,
    ) -> None:
        """Render a texture anchored at bottom-center ``(x, y)`` with optional explicit dimensions.

        Args:
            texture: The arcade Texture to draw, or None to skip.
            x: Bottom-center ground anchor X coordinate.
            y: Bottom-center ground pivot Y coordinate.
            width: Explicit target draw width in virtual pixels, or None for native texture width.
            height: Explicit target draw height in virtual pixels, or None for native texture height.
            anchor_offset_y: Vertical pixels from image bottom to ground-contact baseline.
            elevation: Hover height in unscaled virtual pixels applied vertically to draw_y.
            render_y_offset: Runtime dynamic vertical drift delta in unscaled virtual pixels.
        """
        if not texture:
            return

        native_w = float(texture.width) if texture.width > 0 else float(width or 1.0)
        native_h = float(texture.height) if texture.height > 0 else float(height or 1.0)
        scale_x = (float(width) / native_w) if (width is not None and native_w > 0) else 1.0
        scale_y = (float(height) / native_h) if (height is not None and native_h > 0) else 1.0

        draw_x, draw_y, draw_width, draw_height = calculate_entity_sprite_rect(
            x=float(x),
            y=float(y),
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
