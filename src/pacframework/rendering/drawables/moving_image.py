"""Moving image scenery object drawing model and drawable adapter."""

import logging
from pathlib import Path
from typing import Any, Literal

import arcade
from pydantic import Field, field_validator, model_validator

from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.registries.drawable import drawable_registry
from pacframework.core.registries.movement import movement_registry
from pacframework.core.scene.drawings import (
    DrawingBaseModel,
    PerspectiveScalingModel,
    resolve_perspective_scaling,
)
from pacframework.core.scene.entities import MovingEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.rendering.drawables.base import BaseDrawable
from pacframework.rendering.object_sheet import MANIFEST_EXTENSIONS, load_static_image_texture
from pacframework.rendering.static_image_renderer import StaticImageRenderer

logger = logging.getLogger(__name__)


class MovingImageDrawingModel(DrawingBaseModel):
    """Moving image scenery object that moves along a configured movement pattern using a static texture."""

    draw_type: Literal["moving_image"] = Field(default="moving_image", alias="type")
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
    speed: float = Field(default=100.0, description="Movement speed in pixels per second.")
    movement: Any = Field(description="Movement configuration pattern.")
    draw_shadow: bool = Field(default=False, description="Whether to render a drop shadow.")
    perspective_scaling: PerspectiveScalingModel | None = Field(
        default=None, description="Optional configuration for dynamic/perspective scaling."
    )
    is_inheriting_perspective: bool = Field(
        default=True,
        description="Whether to inherit scene.scenery.perspective_scaling when entity perspective_scaling is unset.",
    )

    @field_validator("movement", mode="before")
    @classmethod
    def validate_movement(cls, v: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Parse movement dictionary into registered config model."""
        if isinstance(v, dict):
            return movement_registry.parse_config(raw_dict=v, discriminator_key="type")
        return v

    @model_validator(mode="after")
    def validate_image_and_object_id(self) -> "MovingImageDrawingModel":
        """Enforce manifest/object_id pairing rules for moving image drawings."""
        is_manifest = Path(self.image).suffix.lower() in MANIFEST_EXTENSIONS
        if is_manifest:
            if self.object_id is None or not self.object_id.strip():
                raise ValueError("object_id must be a non-empty string when image is an Object-Sheet Manifest.")
        elif self.object_id is not None:
            raise ValueError("object_id is only allowed when image references an Object-Sheet Manifest (.yaml/.yml).")
        return self


@drawable_registry.register(type_name="moving_image", config_model=MovingImageDrawingModel)
class MovingImageDrawable(BaseDrawable):
    """Drawable and updater wrapper for MovingImageDrawingModel.

    Manages an active MovingEntity driven by a MovementController and renders a texture via StaticImageRenderer.
    """

    config_model = MovingImageDrawingModel

    def __init__(self, *, model: MovingImageDrawingModel, scene_manager: SceneManager | None = None) -> None:
        self.model: MovingImageDrawingModel = model
        self.scene_manager: SceneManager | None = scene_manager
        self.entity: MovingEntity | None = None
        self._texture: arcade.Texture | None = None

    @classmethod
    def create_component(
        cls, *, config: MovingImageDrawingModel, scene_manager: Any = None, **kwargs: object
    ) -> "MovingImageDrawable":
        """Factory method to instantiate drawable from config.

        Args:
            config: The moving image drawing configuration model.
            scene_manager: Optional scene manager instance for registering entities.
            **kwargs: Additional optional keyword arguments.

        Returns:
            The instantiated MovingImageDrawable component.
        """
        return cls(model=config, scene_manager=scene_manager)

    def ensure_entity(self) -> None:
        """Register or synchronize entity in scene manager."""
        self._ensure_entity()

    @property
    def position(self) -> Point | None:
        """Return position of the entity."""
        return self.entity.position if self.entity else None

    @staticmethod
    def _resolve_spawn_position(*, movement_model: Any) -> Point:
        """Extract initial spawn point polymorphically from movement configuration."""
        if isinstance(movement_model, BaseMovementConfig):
            return movement_model.get_initial_spawn_position()
        return Point(x=0.0, y=0.0)

    def _ensure_entity(self) -> None:
        if self.entity is not None:
            if self.model.id and self.scene_manager:
                self.scene_manager.register_entity(entity_id=self.model.id, entity=self.entity)
            return

        movement_model = self.model.movement
        if isinstance(movement_model, dict):
            movement_model = movement_registry.parse_config(raw_dict=movement_model)
            self.model.movement = movement_model

        controller = movement_registry.create(config=movement_model)

        start_pos = self._resolve_spawn_position(movement_model=movement_model)

        scene_scaling = (
            self.scene_manager.current_scene.scenery.perspective_scaling
            if self.scene_manager is not None and self.scene_manager.current_scene is not None
            else None
        )
        effective_scaling = resolve_perspective_scaling(
            entity_scaling=self.model.perspective_scaling,
            is_inheriting_scene_scaling=self.model.is_inheriting_perspective,
            scene_scaling=scene_scaling,
        )

        effective_anchor_offset_y = self.model.anchor_offset_y if self.model.anchor_offset_y is not None else 0
        effective_elevation = self.model.elevation if self.model.elevation is not None else 0

        self.entity = MovingEntity(
            position=start_pos,
            speed=self.model.speed,
            scale=1.0,
            base_width=self.model.width,
            base_height=self.model.height,
            anchor_offset_y=float(effective_anchor_offset_y),
            elevation=float(effective_elevation),
            animator=None,
            draw_shadow=self.model.draw_shadow,
            perspective_scaling=effective_scaling,
            movement_controller=controller,
        )
        if self.model.id and self.scene_manager:
            self.scene_manager.register_entity(entity_id=self.model.id, entity=self.entity)

    def update(self, *, delta_time: float) -> None:
        """Advance moving image entity movement.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        self._ensure_entity()
        if self.entity:
            self.entity.update(delta_time=delta_time)

    def get_ground_pivot(self) -> int:
        """Calculate the ground pivot Y-coordinate for z-sorting.

        Returns:
            The Y-coordinate of the ground pivot.
        """
        self._ensure_entity()
        if self.entity:
            return self.entity.get_ground_pivot()
        return 0

    def draw(self) -> None:
        """Render the moving image texture inside its bounding box."""
        self._ensure_entity()
        if not self.entity:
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

        native_w = float(self._texture.width) if self._texture.width > 0 else float(self.model.width or 32)
        native_h = float(self._texture.height) if self._texture.height > 0 else float(self.model.height or 32)
        scale_x, scale_y = self.entity.resolve_effective_scale(native_width=native_w, native_height=native_h)

        StaticImageRenderer.draw_texture(
            texture=self._texture,
            position=Point(x=self.entity.x, y=self.entity.y),
            size=Dimension(width=native_w * scale_x, height=native_h * scale_y),
            anchor_offset_y=float(self.entity.anchor_offset_y),
            elevation=float(self.entity.elevation),
            render_y_offset=float(self.entity.render_y_offset),
        )
