"""Sprite renderer utility for entities in the scene."""

import contextlib
import logging
import math
from typing import Any

import arcade

from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.animation import AnimationAction, AnimationDirection

logger = logging.getLogger(__name__)


class EntitySpriteRenderer:
    """Renders MovingEntity instances (shadow, directional animations, vector fallbacks)."""

    @staticmethod
    def get_current_direction(*, entity: MovingEntity) -> AnimationDirection:
        """Calculate the current facing direction based on the entity's facing_angle.

        Args:
            entity: The moving entity whose facing angle is evaluated.

        Returns:
            The calculated AnimationDirection (NORTH, WEST, SOUTH, EAST).
        """
        angle_deg = math.degrees(entity.facing_angle) % 360.0
        if 45.0 <= angle_deg < 135.0:
            return AnimationDirection.NORTH
        elif 135.0 <= angle_deg < 225.0:
            return AnimationDirection.WEST
        elif 225.0 <= angle_deg < 315.0:
            return AnimationDirection.SOUTH
        else:
            return AnimationDirection.EAST

    @staticmethod
    def _draw_shadow(*, entity: MovingEntity, scale_factor: float) -> None:
        if not entity.draw_shadow:
            return
        shadow_width = entity.radius * 2.2 * scale_factor
        shadow_height = entity.radius * 0.7 * scale_factor
        shadow_rect = arcade.rect.LBWH(
            entity.x - (shadow_width / 2),
            entity.y - (shadow_height / 2),
            shadow_width,
            shadow_height,
        )
        arcade.draw_rect_filled(shadow_rect, (0, 0, 0, 110))

    @classmethod
    def _resolve_current_texture(cls, *, entity: MovingEntity, direction: AnimationDirection) -> Any | None:
        animator = entity.animator
        if not animator:
            return None

        if getattr(entity, "current_action", None):
            try:
                textures = animator.get_animation_textures(action=entity.current_action, direction=direction)
            except Exception:
                textures = animator.get_animation_textures(action=entity.current_action)
            frame_offset = int((entity.anim_time * entity.walk_fps) % len(textures))
            return textures[frame_offset]

        if entity.is_moving:
            textures = animator.get_animation_textures(action=AnimationAction.WALK, direction=direction)
            frame_offset = int((entity.anim_time * entity.walk_fps) % len(textures))
            return textures[frame_offset]

        with contextlib.suppress(Exception):
            textures = animator.get_animation_textures(action=AnimationAction.WAIT, direction=direction)
            frame_offset = int((entity.anim_time * 2.0) % len(textures))
            return textures[frame_offset]

        with contextlib.suppress(Exception):
            return animator.get_idle_texture(direction=direction)

        return None

    @classmethod
    def _draw_animated_sprite(cls, *, entity: MovingEntity, current_scale: float) -> bool:
        if not entity.animator:
            return False

        if hasattr(entity.animator, "frame_width") and entity.animator.frame_width > 0:
            entity.frame_width = entity.animator.frame_width
        if hasattr(entity.animator, "frame_height") and entity.animator.frame_height > 0:
            entity.frame_height = entity.animator.frame_height

        direction = cls.get_current_direction(entity=entity)
        texture = cls._resolve_current_texture(entity=entity, direction=direction)
        if texture is None:
            entity.animator = None
            return False

        draw_width = entity.frame_width * current_scale
        draw_height = entity.frame_height * current_scale
        draw_rect = arcade.rect.LBWH(
            entity.x - (draw_width / 2.0),
            entity.y + entity.ground_offset + getattr(entity, "render_y_offset", 0.0),
            draw_width,
            draw_height,
        )
        arcade.draw_texture_rect(texture, draw_rect)
        return True

    @staticmethod
    def _draw_vector_fallback(*, entity: MovingEntity, scale_factor: float) -> None:
        scaled_radius = entity.radius * scale_factor
        cx = entity.x
        cy = entity.y + scaled_radius + getattr(entity, "render_y_offset", 0.0)
        cross_color = (255, 255, 255, 255)
        line_width = max(2.0, 2.0 * scale_factor)

        # Draw white 'X' cross indicating missing/unloaded sprite
        offset = scaled_radius * 0.75
        arcade.draw_line(cx - offset, cy - offset, cx + offset, cy + offset, cross_color, line_width)
        arcade.draw_line(cx - offset, cy + offset, cx + offset, cy - offset, cross_color, line_width)

        # Draw white direction indicator dot
        dir_x = cx + math.cos(entity.facing_angle) * (scaled_radius * 0.9)
        dir_y = cy + math.sin(entity.facing_angle) * (scaled_radius * 0.9)
        arcade.draw_circle_filled(dir_x, dir_y, max(2.0, 3.5 * scale_factor), cross_color)

    @classmethod
    def draw_entity(cls, *, entity: MovingEntity) -> None:
        """Render character shadow and sprite or fallback vector shapes.

        Args:
            entity: The moving entity to render.
        """
        try:
            current_scale = getattr(entity, "current_scale", entity.scale)
            scale_factor = (current_scale / entity.scale) if entity.scale > 0 else 1.0

            cls._draw_shadow(entity=entity, scale_factor=scale_factor)
            drawn = cls._draw_animated_sprite(entity=entity, current_scale=current_scale)
            if not drawn:
                cls._draw_vector_fallback(entity=entity, scale_factor=scale_factor)
        except RuntimeError as e:
            logger.debug("Skipping draw (no window context): %s", e)
