"""Renderer utility for static images and scenery objects."""

import contextlib
import logging

import arcade

from pacframework.core.navigation.geometry import BoundingBox
from pacframework.rendering.layout import calculate_drawbox_rect

logger = logging.getLogger(__name__)


class StaticImageRenderer:
    """Renders static image textures inside specified bounding boxes using Arcade."""

    @staticmethod
    def draw_texture(*, texture: arcade.Texture | None, drawbox: BoundingBox, elevation: float = 0.0) -> None:
        """Render a texture within the given bounding box coordinates.

        Args:
            texture: The arcade Texture to draw, or None to skip.
            drawbox: The bounding box defining position and dimensions.
            elevation: Hover height in unscaled virtual pixels applied vertically to draw_y.
        """
        if not texture:
            return

        draw_x, draw_y, width, height, _, _ = calculate_drawbox_rect(
            bottom_left_x=float(drawbox.bottom_left.x),
            bottom_left_y=float(drawbox.bottom_left.y),
            top_right_x=float(drawbox.top_right.x),
            top_right_y=float(drawbox.top_right.y),
            elevation=float(elevation),
        )
        rect = arcade.rect.LBWH(draw_x, draw_y, width, height)

        with contextlib.suppress(RuntimeError):
            arcade.draw_texture_rect(texture, rect)
