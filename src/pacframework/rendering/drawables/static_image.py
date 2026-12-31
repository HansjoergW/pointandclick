"""Static image scenery object drawing model and drawable adapter."""

import logging
from pathlib import Path
from typing import Any, Literal

import arcade
from pydantic import Field, model_validator

from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox
from pacframework.core.registries.drawable import drawable_registry
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.entities import StaticSceneryEntity
from pacframework.rendering.drawables.base import BaseDrawable
from pacframework.rendering.layout import calculate_drawbox_rect
from pacframework.rendering.object_sheet import MANIFEST_EXTENSIONS, load_static_image_texture
from pacframework.rendering.static_image_renderer import StaticImageRenderer

logger = logging.getLogger(__name__)


class StaticImageDrawingModel(DrawingBaseModel):
    """Static image scenery object drawing."""

    draw_type: Literal["static_img_object"] = Field(default="static_img_object", alias="type")
    image: str = Field(description="Relative path to the image resource or Object-Sheet Manifest.")
    object_id: str | None = Field(
        default=None, description="Optional object identifier within an Object-Sheet Manifest."
    )
    is_flipped_x: bool = Field(
        default=False, alias="flip_x", description="Whether to mirror the image horizontally at load time."
    )
    is_flipped_y: bool = Field(
        default=False, alias="flip_y", description="Whether to mirror the image vertically at load time."
    )
    drawbox: PixelBoundingBox | None = Field(
        default=None, description="Bounding box coordinates to draw the image inside."
    )

    @model_validator(mode="after")
    def validate_image_and_object_id(self) -> "StaticImageDrawingModel":
        """Enforce manifest/object_id pairing rules for static image drawings."""
        is_manifest = Path(self.image).suffix.lower() in MANIFEST_EXTENSIONS
        if is_manifest:
            if self.object_id is None or not self.object_id.strip():
                raise ValueError("object_id must be a non-empty string when image is an Object-Sheet Manifest.")
        elif self.object_id is not None:
            raise ValueError("object_id is only allowed when image references an Object-Sheet Manifest (.yaml/.yml).")
        return self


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

        effective_anchor_offset_y = self.model.anchor_offset_y if self.model.anchor_offset_y is not None else 0
        effective_elevation = self.model.elevation if self.model.elevation is not None else 0

        if self.model.drawbox is not None:
            _, _, _, _, pivot_x, pivot_y = calculate_drawbox_rect(
                bottom_left_x=float(self.model.drawbox.bottom_left.x),
                bottom_left_y=float(self.model.drawbox.bottom_left.y),
                top_right_x=float(self.model.drawbox.top_right.x),
                top_right_y=float(self.model.drawbox.top_right.y),
                anchor_offset_y=float(effective_anchor_offset_y),
                elevation=float(effective_elevation),
            )
            pos = Point(x=pivot_x, y=pivot_y)
        else:
            pos = Point(x=0.0, y=0.0)

        self.entity: StaticSceneryEntity = StaticSceneryEntity(
            position=pos,
            anchor_offset_y=float(effective_anchor_offset_y),
            elevation=float(effective_elevation),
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
                assets_path = Path(self.scene_manager.assets_path) if self.scene_manager is not None else None
                scene_bundle_dir = (
                    self.scene_manager.current_scene_bundle_dir if self.scene_manager is not None else None
                )
                self._texture = load_static_image_texture(
                    image=self.model.image,
                    object_id=self.model.object_id,
                    assets_path=assets_path,
                    scene_bundle_dir=scene_bundle_dir,
                    flip_x=self.model.is_flipped_x,
                    flip_y=self.model.is_flipped_y,
                )
            except Exception as e:
                logger.debug("Failed to load texture for %s: %s", self.model.image, e)
                return

        effective_elevation = float(self.model.elevation) if self.model.elevation is not None else 0.0
        StaticImageRenderer.draw_texture(
            texture=self._texture,
            drawbox=self.model.drawbox.to_bounding_box(),
            elevation=effective_elevation,
        )
