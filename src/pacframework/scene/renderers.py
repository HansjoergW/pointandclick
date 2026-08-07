"""Renderers for scenery models and objects."""

import contextlib
import logging

import arcade

from pacframework.json.models import StaticImageDrawingModel
from pacframework.navigation.geometry import Drawable

logger = logging.getLogger(__name__)


class StaticImageSceneryRenderer(Drawable):
    """Renderer wrapper for StaticImageDrawingModel.

    Implements the Drawable protocol.
    """

    def __init__(self, model: StaticImageDrawingModel) -> None:
        """Initialize the renderer with its data model.

        Args:
            model: The StaticImageDrawingModel containing size, path, etc.
        """
        self.model: StaticImageDrawingModel = model
        self._texture: arcade.Texture | None = None

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the drawing's bottom anchor point plus ground offset."""
        return self.model.drawbox.bottom_left.y + self.model.ground_offset

    def draw(self) -> None:
        """Render the static image drawing inside its BoundingBox using arcade."""
        if not self._texture:
            try:
                self._texture = arcade.load_texture(self.model.image)
            except Exception as e:
                logger.debug("Failed to load texture for %s: %s", self.model.image, e)
                return

        if self._texture:
            width = self.model.drawbox.top_right.x - self.model.drawbox.bottom_left.x
            height = self.model.drawbox.top_right.y - self.model.drawbox.bottom_left.y
            cx = self.model.drawbox.bottom_left.x + width / 2.0
            cy = self.model.drawbox.bottom_left.y + height / 2.0
            rect = arcade.rect.XYWH(cx, cy, width, height)

            with contextlib.suppress(RuntimeError):
                arcade.draw_texture_rect(self._texture, rect)
