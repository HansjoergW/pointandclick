"""Animated sprite scenery object drawing model and drawable adapter."""

import logging
from typing import Any, Literal

from pydantic import Field, field_validator

from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.geometry import Point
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
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer

logger = logging.getLogger(__name__)


class AnimatedSpriteDrawingModel(DrawingBaseModel):
    """Animated sprite scenery object that moves or animates using a configured movement pattern."""

    draw_type: Literal["animated_sprite"] = Field(default="animated_sprite", alias="type")
    image: str = Field(description="Relative path to the character spritesheet png or json.")
    scale: float = Field(default=1.5, description="Visual scale factor of the character/sprite.")
    speed: float = Field(default=100.0, description="Movement speed in pixels per second.")
    movement: Any = Field(description="Movement configuration pattern.")
    ground_offset: int = Field(default=-10, description="Visual Y draw offset for character sorting.")
    draw_shadow: bool = Field(default=False, description="Whether to render a drop shadow.")
    render_y_offset: int = Field(default=0, description="Visual render offset added to drawing Y coordinate in pixels.")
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

    @property
    def effective_render_y_offset(self) -> float:
        """Return movement render_y_offset if configured (> 0.0), else character-level render_y_offset."""
        movement_offset = self.movement.render_y_offset if isinstance(self.movement, BaseMovementConfig) else 0.0
        # Check if offset is non-zero within floating-point tolerance (epsilon = 1e-6)
        if abs(movement_offset) > 1e-6:
            return float(movement_offset)
        return float(self.render_y_offset)


@drawable_registry.register(type_name="animated_sprite", config_model=AnimatedSpriteDrawingModel)
class AnimatedSpriteDrawable(BaseDrawable):
    """Drawable and updater wrapper for AnimatedSpriteDrawingModel.

    Implements the Drawable protocol and manages an active MovingEntity with its MovementController.
    """

    config_model = AnimatedSpriteDrawingModel

    def __init__(self, *, model: AnimatedSpriteDrawingModel, scene_manager: SceneManager | None = None) -> None:
        self.model: AnimatedSpriteDrawingModel = model
        self.scene_manager: SceneManager | None = scene_manager
        self.entity: MovingEntity | None = None

    @classmethod
    def create_component(
        cls, *, config: AnimatedSpriteDrawingModel, scene_manager: Any = None, **kwargs: object
    ) -> "AnimatedSpriteDrawable":
        """Factory method to instantiate drawable from config.

        Args:
            config: The animated sprite drawing configuration model.
            scene_manager: Optional scene manager instance for registering entities.
            **kwargs: Additional optional keyword arguments.

        Returns:
            The instantiated AnimatedSpriteDrawable component.
        """
        return cls(model=config, scene_manager=scene_manager)

    def _load_animator(self) -> Any | None:
        """Resolve and instantiate the animator (manifest or LPC spritesheet)."""
        try:
            from pathlib import Path

            raw_path = Path(str(self.model.image))
            base_candidates: list[Path] = []
            assets_path: Path | None = None
            is_shared_prefixed = bool(raw_path.parts) and raw_path.parts[0] == "shared"
            if self.scene_manager is not None:
                bundle_dir = self.scene_manager.current_scene_bundle_dir
                if not raw_path.is_absolute() and not is_shared_prefixed and bundle_dir is not None:
                    base_candidates.append(bundle_dir / raw_path)
            base_candidates.append(raw_path)
            if self.scene_manager is not None:
                assets_path = self.scene_manager.assets_path
                base_candidates.append(assets_path / raw_path)
                if len(raw_path.parts) > 1:
                    base_candidates.append(assets_path / Path(*raw_path.parts[1:]))

            # Build full candidates checking manifest extensions first
            manifest_candidates = []
            for b in base_candidates:
                if b.suffix.lower() in (".yaml", ".yml", ".json"):
                    manifest_candidates.append(b)
                else:
                    for ext in (".yaml", ".yml", ".json"):
                        manifest_candidates.append(b.with_suffix(ext))
                    manifest_candidates.append(b)

            resolved_path = next((c for c in manifest_candidates if c.exists()), raw_path)
            from pacframework.rendering.animation.manifest import ManifestSpriteSheet

            return ManifestSpriteSheet(manifest_path=resolved_path, assets_path=assets_path)
        except Exception as e:
            logger.debug("Failed to load animator for %s: %s", self.model.image, e)
            return None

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

        # Use movement registry to instantiate controller dynamically
        controller = movement_registry.create(
            config=movement_model,
            render_y_offset=self.model.effective_render_y_offset,
        )

        start_pos = self._resolve_spawn_position(movement_model=movement_model)
        animator = self._load_animator()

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

        self.entity = MovingEntity(
            position=start_pos,
            speed=self.model.speed,
            scale=self.model.scale,
            ground_offset=self.model.ground_offset,
            animator=animator,
            draw_shadow=self.model.draw_shadow,
            render_y_offset=self.model.effective_render_y_offset,
            perspective_scaling=effective_scaling,
            movement_controller=controller,
        )
        if self.model.id and self.scene_manager:
            self.scene_manager.register_entity(entity_id=self.model.id, entity=self.entity)

    def update(self, *, delta_time: float) -> None:
        """Advance NPC/scenery movement and animation.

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
        """Render the animated sprite entity to the screen."""
        self._ensure_entity()
        if self.entity:
            EntitySpriteRenderer.draw_entity(entity=self.entity)
