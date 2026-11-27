"""Static image scenery object drawing model and drawable adapter."""

import logging
from typing import Any, Literal

import arcade
from pydantic import Field

from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox
from pacframework.core.registries.drawable import drawable_registry
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.entities import StaticSceneryEntity
from pacframework.rendering.drawables.base import BaseDrawable
from pacframework.rendering.static_image_renderer import StaticImageRenderer

logger = logging.getLogger(__name__)


class StaticImageDrawingModel(DrawingBaseModel):
    """Static image scenery object drawing."""

    draw_type: Literal["static_img_object"] = Field(default="static_img_object", alias="type")
    image: str = Field(description="Relative path to the image resource.")
    drawbox: PixelBoundingBox | None = Field(
        default=None, description="Bounding box coordinates to draw the image inside."
    )
    ground_offset: int = Field(default=0, description="Y-offset added to determine the sort depth.")


@drawable_registry.register(type_name="static_img_object", config_model=StaticImageDrawingModel)
class StaticImageDrawable(BaseDrawable):
    """Drawable adapter for StaticImageDrawingModel.

    Implements the Drawable protocol and holds a StaticSceneryEntity for scene registration and spatial state.
    """

    config_model = StaticImageDrawingModel

    def __init__(self, *, model: StaticImageDrawingModel, scene_manager: Any = None, **kwargs: object) -> None:
        """Initialize the drawable with its data model and scene entity."""
        self.model: StaticImageDrawingModel = model
        self.scene_manager: Any = scene_manager
        self._texture: arcade.Texture | None = None

        if self.model.drawbox is not None:
            width = float(self.model.drawbox.top_right.x - self.model.drawbox.bottom_left.x)
            pos = Point(
                x=float(self.model.drawbox.bottom_left.x) + width / 2.0,
                y=float(self.model.drawbox.bottom_left.y),
            )
        else:
            pos = Point(x=0.0, y=0.0)

        self.entity: StaticSceneryEntity = StaticSceneryEntity(
            position=pos,
            ground_offset=float(self.model.ground_offset),
        )
        self._ensure_entity()

    def _ensure_entity(self) -> None:
        """Register entity in scene manager if an identifier is specified."""
        if self.model.id and self.scene_manager:
            self.scene_manager.register_entity(entity_id=self.model.id, entity=self.entity)

    def ensure_entity(self) -> None:
        """Register entity in scene manager if an identifier is specified."""
        self._ensure_entity()

    @property
    def position(self) -> Point | None:
        """Return position of the static scenery entity."""
        return self.entity.position

    @classmethod
    def create_component(
        cls, *, config: StaticImageDrawingModel, scene_manager: Any = None, **kwargs: object
    ) -> "StaticImageDrawable":
        """Factory method to instantiate drawable from config.

        Args:
            config: The static image drawing configuration model.
            scene_manager: Optional scene manager instance for registering entities.
            **kwargs: Additional optional keyword arguments.

        Returns:
            The instantiated StaticImageDrawable component.
        """
        return cls(model=config, scene_manager=scene_manager)

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the drawing's bottom anchor point plus ground offset.

        Returns:
            The Y coordinate integer ground pivot.
        """
        return self.entity.get_ground_pivot()

    def draw(self) -> None:
        """Render the static image drawing inside its BoundingBox using StaticImageRenderer."""
        if self.model.drawbox is None:
            return

        if not self._texture:
            try:
                from pathlib import Path

                raw_path = Path(self.model.image)
                candidates = [raw_path]
                if self.scene_manager is not None:
                    assets_path = Path(self.scene_manager.assets_path)
                    candidates.append(assets_path / raw_path)
                    if len(raw_path.parts) > 1:
                        candidates.append(assets_path / Path(*raw_path.parts[1:]))

                resolved = next((c for c in candidates if c.exists()), raw_path)
                self._texture = arcade.load_texture(resolved)
            except Exception as e:
                logger.debug("Failed to load texture for %s: %s", self.model.image, e)
                return

        StaticImageRenderer.draw_texture(texture=self._texture, drawbox=self.model.drawbox.to_bounding_box())
