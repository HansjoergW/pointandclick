"""Sprite renderer utility for entities in the scene."""

import contextlib
import logging
import math
from typing import Any

import arcade

from pacframework.core.navigation.geometry import Direction
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.animation import AnimationAction
from pacframework.rendering.layout import calculate_entity_shadow_rect, calculate_entity_sprite_rect

logger = logging.getLogger(__name__)


class EntitySpriteRenderer:
    """Renders MovingEntity instances (shadow, directional animations, vector fallbacks)."""

    @staticmethod
    def get_current_direction(*, entity: MovingEntity) -> Direction:
        """Calculate the current facing direction based on the entity's facing_angle.

        Args:
            entity: The moving entity whose facing angle is evaluated.

        Returns:
            The calculated Direction (NORTH, WEST, SOUTH, EAST).
        """
        return Direction.from_radians(angle_rad=entity.facing_angle)

    @staticmethod
    def _draw_shadow(*, entity: MovingEntity, scale_factor: float) -> None:
        if not entity.draw_shadow:
            return
        shadow_x, shadow_y, shadow_w, shadow_h = calculate_entity_shadow_rect(
            x=entity.x,
            y=entity.y,
            radius=entity.radius,
            scale_factor=scale_factor,
        )
        shadow_rect = arcade.rect.LBWH(shadow_x, shadow_y, shadow_w, shadow_h)
        arcade.draw_rect_filled(shadow_rect, (0, 0, 0, 110))

    @classmethod
    def _resolve_current_texture(cls, *, entity: MovingEntity, direction: Direction) -> Any | None:
        animator = entity.animator
        if not animator:
            return None

        if entity.current_action:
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
    def _draw_animated_sprite(cls, *, entity: MovingEntity) -> bool:
        if not entity.animator:
            return False

        if entity.animator.frame_width > 0:
            entity.frame_width = entity.animator.frame_width
        if entity.animator.frame_height > 0:
            entity.frame_height = entity.animator.frame_height

        direction = cls.get_current_direction(entity=entity)
        texture = cls._resolve_current_texture(entity=entity, direction=direction)
        if texture is None:
            entity.animator = None
            return False

        scale_x, scale_y = entity.resolve_effective_scale(
            native_width=float(entity.frame_width),
            native_height=float(entity.frame_height),
        )
        draw_x, draw_y, draw_width, draw_height = calculate_entity_sprite_rect(
            x=entity.x,
            y=entity.y,
            frame_width=float(entity.frame_width),
            frame_height=float(entity.frame_height),
            scale_x=scale_x,
            scale_y=scale_y,
            anchor_offset_y=float(entity.anchor_offset_y),
            elevation=float(entity.elevation),
            render_y_offset=float(entity.render_y_offset),
        )
        draw_rect = arcade.rect.LBWH(draw_x, draw_y, draw_width, draw_height)
        arcade.draw_texture_rect(texture, draw_rect)
        return True

    @staticmethod
    def _draw_vector_fallback(*, entity: MovingEntity, scale_factor: float) -> None:
        scaled_radius = entity.radius * scale_factor
        cx = entity.x
        cy = entity.y + scaled_radius + entity.elevation + entity.render_y_offset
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
            current_scale = entity.current_scale
            scale_factor = (current_scale / entity.scale) if entity.scale > 0 else 1.0

            cls._draw_shadow(entity=entity, scale_factor=scale_factor)
            drawn = cls._draw_animated_sprite(entity=entity)
            if not drawn:
                cls._draw_vector_fallback(entity=entity, scale_factor=scale_factor)
        except RuntimeError as e:
            logger.debug("Skipping draw (no window context): %s", e)
