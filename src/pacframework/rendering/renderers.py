"""Renderers for scenery models and objects."""

import contextlib
import logging
import math
from typing import Any

import arcade

from pacframework.core.json.models import (
    MovingCharacterDrawingModel,
    PatrollingCharacterDrawingModel,
    StaticImageDrawingModel,
)
from pacframework.core.navigation.geometry import Drawable
from pacframework.core.scene.entities import MovingEntity, SceneryCharacter
from pacframework.rendering.animation import AnimationAction, AnimationDirection

logger = logging.getLogger(__name__)


class MovingEntityRenderer(Drawable):
    """Renderer wrapper for MovingEntity.

    Implements the Drawable protocol.
    """

    def __init__(self, entity: MovingEntity) -> None:
        """Initialize the renderer with a MovingEntity.

        Args:
            entity: The MovingEntity to render.
        """
        self.entity: MovingEntity = entity

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the entity's ground pivot point."""
        return self.entity.get_ground_pivot()

    def get_current_direction(self) -> AnimationDirection:
        """Calculate the current facing direction based on the entity's facing_angle."""
        angle_deg = math.degrees(self.entity.facing_angle) % 360.0
        if 45.0 <= angle_deg < 135.0:
            return AnimationDirection.NORTH
        elif 135.0 <= angle_deg < 225.0:
            return AnimationDirection.WEST
        elif 225.0 <= angle_deg < 315.0:
            return AnimationDirection.SOUTH
        else:
            return AnimationDirection.EAST

    def draw(self) -> None:
        """Render character shadow and sprite or fallback vector shapes."""
        entity = self.entity
        try:
            current_scale = getattr(entity, "current_scale", entity.scale)
            scale_factor = (current_scale / entity.scale) if entity.scale > 0 else 1.0

            # Shadow
            if entity.draw_shadow:
                shadow_width = entity.radius * 2.2 * scale_factor
                shadow_height = entity.radius * 0.7 * scale_factor
                shadow_rect = arcade.rect.LBWH(
                    entity.x - (shadow_width / 2),
                    entity.y - (shadow_height / 2),
                    shadow_width,
                    shadow_height,
                )
                arcade.draw_rect_filled(shadow_rect, (0, 0, 0, 110))

            if entity.animator:
                if hasattr(entity.animator, "frame_width") and entity.animator.frame_width > 0:
                    entity.frame_width = entity.animator.frame_width
                if hasattr(entity.animator, "frame_height") and entity.animator.frame_height > 0:
                    entity.frame_height = entity.animator.frame_height

                direction = self.get_current_direction()
                if getattr(entity, "current_action", None):
                    try:
                        textures = entity.animator.get_animation_textures(entity.current_action, direction)
                    except Exception:
                        textures = entity.animator.get_animation_textures(entity.current_action, None)
                    frame_offset = int((entity.anim_time * entity.walk_fps) % len(textures))
                    texture = textures[frame_offset]
                elif entity.is_moving:
                    textures = entity.animator.get_animation_textures(AnimationAction.WALK, direction)
                    frame_offset = int((entity.anim_time * entity.walk_fps) % len(textures))
                    texture = textures[frame_offset]
                else:
                    try:
                        textures = entity.animator.get_animation_textures(AnimationAction.WAIT, direction)
                        frame_offset = int((entity.anim_time * 2.0) % len(textures))
                        texture = textures[frame_offset]
                    except Exception:
                        texture = entity.animator.get_idle_texture(direction)

                draw_width = entity.frame_width * current_scale
                draw_height = entity.frame_height * current_scale

                arcade.draw_texture_rect(
                    texture,
                    arcade.rect.LBWH(
                        entity.x - (draw_width / 2.0),
                        entity.y + entity.ground_offset + getattr(entity, "render_y_offset", 0.0),
                        draw_width,
                        draw_height,
                    ),
                )
            else:
                # Vector Fallback
                body_color = (245, 195, 60, 255)
                scaled_radius = entity.radius * scale_factor
                ry = entity.y + scaled_radius + getattr(entity, "render_y_offset", 0.0)
                arcade.draw_circle_filled(entity.x, ry, scaled_radius, body_color)
                border_color = (40, 30, 10, 255)
                arcade.draw_circle_outline(entity.x, ry, scaled_radius, border_color, 2)
                dir_x = entity.x + math.cos(entity.facing_angle) * (scaled_radius * 0.6)
                dir_y = ry + math.sin(entity.facing_angle) * (scaled_radius * 0.6)
                arcade.draw_circle_filled(dir_x, dir_y, max(1.0, 4.0 * scale_factor), (30, 30, 30, 255))
        except RuntimeError as e:
            logger.debug("Skipping draw (no window context): %s", e)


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


class PatrollingCharacterRenderer(Drawable):
    """Renderer and updater wrapper for PatrollingCharacterDrawingModel.

    Implements both Drawable and exposes update.
    """

    def __init__(self, model: PatrollingCharacterDrawingModel, scene_manager: Any = None) -> None:
        self.model: PatrollingCharacterDrawingModel = model
        self.scene_manager: Any = scene_manager
        self.character: SceneryCharacter | None = None
        self._renderer: MovingEntityRenderer | None = None

    def _ensure_character(self) -> None:
        if self.character is not None:
            return

        # Setup SceneryCharacter
        waypoints = self.model.patrol.waypoints
        # Initial spawn position is the first waypoint
        start_x = float(waypoints[0].x) if waypoints else 0.0
        start_y = float(waypoints[0].y) if waypoints else 0.0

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

        self.character = SceneryCharacter(
            x=start_x,
            y=start_y,
            patrol_path=waypoints,
            patrol_mode=self.model.patrol.mode,
            speed=self.model.speed,
            scale=self.model.scale,
            ground_offset=self.model.ground_offset,
            animator=animator,
            draw_shadow=self.model.draw_shadow,
        )
        self._renderer = MovingEntityRenderer(self.character)
        if self.model.id and self.scene_manager:
            self.scene_manager.register_entity(self.model.id, self.character)

    def update(self, delta_time: float) -> None:
        """Advance NPC patrol movement and animation."""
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


class MovingCharacterRenderer(Drawable):
    """Renderer and updater wrapper for MovingCharacterDrawingModel.

    Implements both Drawable and exposes update.
    """

    def __init__(self, model: MovingCharacterDrawingModel, scene_manager: Any = None) -> None:
        self.model: MovingCharacterDrawingModel = model
        self.scene_manager: Any = scene_manager
        self.character: SceneryCharacter | None = None
        self._renderer: MovingEntityRenderer | None = None

    def _ensure_character(self) -> None:
        if self.character is not None:
            return

        movement_model = self.model.movement
        if movement_model.movement_type == "patrol":
            start_x = float(movement_model.waypoints[0].x) if movement_model.waypoints else 0.0
            start_y = float(movement_model.waypoints[0].y) if movement_model.waypoints else 0.0
            from pacframework.core.navigation.movement_controller import PatrolMovementController

            controller = PatrolMovementController(movement_model.waypoints, movement_model.mode)
        elif movement_model.movement_type == "ellipse":
            start_x = float(movement_model.center.x) + movement_model.radius_x
            start_y = float(movement_model.center.y)
            from pacframework.core.navigation.movement_controller import EllipseMovementController

            controller = EllipseMovementController(
                center=movement_model.center,
                radius_x=movement_model.radius_x,
                radius_y=movement_model.radius_y,
                render_y_offset=self.model.effective_render_y_offset,
                render_y_offset_random=movement_model.effective_random_max,
            )
        elif movement_model.movement_type == "stationary":
            start_x = float(movement_model.position.x)
            start_y = float(movement_model.position.y)
            from pacframework.core.navigation.movement_controller import StationaryMovementController

            controller = StationaryMovementController(
                position=movement_model.position,
                action=movement_model.action,
                fps=movement_model.fps,
            )
        else:
            raise ValueError(f"Unknown movement type: {movement_model.movement_type}")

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

        self.character = SceneryCharacter(
            x=start_x,
            y=start_y,
            patrol_path=movement_model.waypoints if movement_model.movement_type == "patrol" else [],
            patrol_mode=movement_model.mode if movement_model.movement_type == "patrol" else "pingpong",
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
        """Advance NPC movement and animation."""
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
