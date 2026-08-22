"""Animated sprite drawing model and renderer."""

import logging
from typing import Any, Literal

from pydantic import Field, field_validator

from pacframework.core.components.drawable import drawable_registry
from pacframework.core.components.movement import movement_registry
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.scene.drawings import (
    DrawingBaseModel,
    PerspectiveScalingModel,
)
from pacframework.core.scene.entities import DynamicSceneryEntity
from pacframework.rendering.drawables.base import BaseDrawableRenderer
from pacframework.rendering.entity_renderer import MovingEntityRenderer

logger = logging.getLogger(__name__)


class AnimatedSpriteDrawingModel(DrawingBaseModel):
    """Animated sprite scenery object that moves or animates using a configured movement pattern."""

    draw_type: Literal["animated_sprite"] = Field(default="animated_sprite", alias="type")
    image: str = Field(description="Relative path to the character spritesheet png or json.")
    scale: float = Field(default=1.5, description="Visual scale factor of the character/sprite.")
    speed: float = Field(default=100.0, description="Movement speed in pixels per second.")
    movement: Any = Field(description="Movement configuration pattern.")
    ground_offset: int = Field(default=-10, description="Visual Y draw offset for character sorting.")
    draw_shadow: bool = Field(default=True, description="Whether to render a drop shadow.")
    render_y_offset: float = Field(default=0.0, description="Visual render offset added to drawing Y coordinate.")
    perspective_scaling: PerspectiveScalingModel | None = Field(
        default=None, description="Optional configuration for dynamic/perspective scaling."
    )

    @field_validator("movement", mode="before")
    @classmethod
    def validate_movement(cls, v: Any) -> Any:
        """Parse movement dictionary into registered config model."""
        if isinstance(v, dict):
            return movement_registry.parse_config(v, discriminator_key="type")
        return v

    @property
    def effective_render_y_offset(self) -> float:
        """Return movement render_y_offset if configured (> 0.0), else character-level render_y_offset."""
        movement_offset = getattr(self.movement, "render_y_offset", 0.0)
        if movement_offset != 0.0:
            return float(movement_offset)
        return float(self.render_y_offset)


@drawable_registry.register("animated_sprite", config_model=AnimatedSpriteDrawingModel)
class AnimatedSpriteRenderer(BaseDrawableRenderer):
    """Renderer and updater wrapper for AnimatedSpriteDrawingModel.

    Implements both Drawable and exposes update.
    """

    config_model = AnimatedSpriteDrawingModel

    def __init__(self, model: AnimatedSpriteDrawingModel, scene_manager: Any = None) -> None:
        self.model: AnimatedSpriteDrawingModel = model
        self.scene_manager: Any = scene_manager
        self.character: DynamicSceneryEntity | None = None
        self._renderer: MovingEntityRenderer | None = None

    @classmethod
    def create_component(
        cls, config: AnimatedSpriteDrawingModel, scene_manager: Any = None, **kwargs: object
    ) -> "AnimatedSpriteRenderer":
        """Factory method to instantiate renderer from config."""
        return cls(model=config, scene_manager=scene_manager)

    def _ensure_character(self) -> None:
        if self.character is not None:
            return

        movement_model = self.model.movement
        if isinstance(movement_model, dict):
            movement_model = movement_registry.parse_config(movement_model)
            self.model.movement = movement_model

        # Use movement registry to instantiate controller dynamically
        controller = movement_registry.create(
            movement_model,
            render_y_offset=self.model.effective_render_y_offset,
        )

        # Determine spawn start position
        waypoints = getattr(movement_model, "waypoints", None)
        center = getattr(movement_model, "center", None)
        radius_x = getattr(movement_model, "radius_x", None)
        position = getattr(movement_model, "position", None)

        if waypoints:
            start_x = float(waypoints[0].x)
            start_y = float(waypoints[0].y)
        elif center is not None and radius_x is not None:
            start_x = float(center.x) + float(radius_x)
            start_y = float(center.y)
        elif position is not None:
            start_x = float(position.x)
            start_y = float(position.y)
        else:
            start_x, start_y = 0.0, 0.0

        animator = None
        try:
            image_path = str(self.model.image)
            if image_path.endswith(".json"):
                from pacframework.rendering.animation.manifest import ManifestSpriteSheet

                animator = ManifestSpriteSheet(self.model.image)
            else:
                from pacframework.rendering.animation.lpc import LPCSpriteSheet

                animator = LPCSpriteSheet(self.model.image)
        except Exception as e:
            logger.debug("Failed to load animator for %s: %s", self.model.image, e)

        patrol_path = movement_model.waypoints if isinstance(movement_model, PatrolMovementConfig) else []
        patrol_mode = movement_model.mode if isinstance(movement_model, PatrolMovementConfig) else "pingpong"

        self.character = DynamicSceneryEntity(
            x=start_x,
            y=start_y,
            patrol_path=patrol_path,
            patrol_mode=patrol_mode,
            speed=self.model.speed,
            scale=self.model.scale,
            ground_offset=self.model.ground_offset,
            animator=animator,
            draw_shadow=self.model.draw_shadow,
            render_y_offset=self.model.effective_render_y_offset,
            perspective_scaling=getattr(self.model, "perspective_scaling", None),
        )
        self.character.movement_controller = controller
        self._renderer = MovingEntityRenderer(self.character)
        if self.model.id and self.scene_manager:
            self.scene_manager.register_entity(self.model.id, self.character)

    def update(self, delta_time: float) -> None:
        """Advance NPC/scenery movement and animation."""
        self._ensure_character()
        if self.character:
            self.character.update(delta_time)

    def get_ground_pivot(self) -> int:
        self._ensure_character()
        if self.character:
            return self.character.get_ground_pivot()
        return 0

    def draw(self) -> None:
        self._ensure_character()
        if self._renderer:
            self._renderer.draw()
