"""Static image scenery object drawing model and renderer."""

import contextlib
import logging
from typing import Literal

import arcade
from pydantic import Field

from pacframework.core.components.drawable import drawable_registry
from pacframework.core.navigation.geometry import BoundingBox
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.base import BaseDrawableRenderer

logger = logging.getLogger(__name__)


class StaticImageDrawingModel(DrawingBaseModel):
    """Static image scenery object drawing."""

    draw_type: Literal["static_img_object"] = Field(default="static_img_object", alias="type")
    image: str = Field(description="Relative path to the image resource.")
    drawbox: BoundingBox = Field(description="Bounding box coordinates to draw the image inside.")
    ground_offset: int = Field(default=0, description="Y-offset added to determine the sort depth.")


@drawable_registry.register("static_img_object", config_model=StaticImageDrawingModel)
class StaticImageSceneryRenderer(BaseDrawableRenderer):
    """Renderer wrapper for StaticImageDrawingModel.

    Implements the Drawable protocol.
    """

    config_model = StaticImageDrawingModel

    def __init__(self, model: StaticImageDrawingModel, **kwargs: object) -> None:
        """Initialize the renderer with its data model."""
        self.model: StaticImageDrawingModel = model
        self._texture: arcade.Texture | None = None

    @classmethod
    def create_component(cls, config: StaticImageDrawingModel, **kwargs: object) -> "StaticImageSceneryRenderer":
        """Factory method to instantiate renderer from config."""
        return cls(model=config)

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
