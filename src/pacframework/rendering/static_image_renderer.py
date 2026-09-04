"""Renderer utility for static images and scenery objects."""

import contextlib
import logging

import arcade

from pacframework.core.navigation.geometry import BoundingBox

logger = logging.getLogger(__name__)


class StaticImageRenderer:
    """Renders static image textures inside specified bounding boxes using Arcade."""

    @staticmethod
    def draw_texture(*, texture: arcade.Texture | None, drawbox: BoundingBox) -> None:
        """Render a texture within the given bounding box coordinates.

        Args:
            texture: The arcade Texture to draw, or None to skip.
            drawbox: The bounding box defining position and dimensions.
        """
        if not texture:
            return

        width = float(drawbox.top_right.x - drawbox.bottom_left.x)
        height = float(drawbox.top_right.y - drawbox.bottom_left.y)
        cx = float(drawbox.bottom_left.x) + width / 2.0
        cy = float(drawbox.bottom_left.y) + height / 2.0
        rect = arcade.rect.XYWH(cx, cy, width, height)

        with contextlib.suppress(RuntimeError):
            arcade.draw_texture_rect(texture, rect)
