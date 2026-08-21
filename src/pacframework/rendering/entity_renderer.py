"""Renderer wrapper for MovingEntity."""

import logging
import math

import arcade

from pacframework.core.navigation.geometry import Drawable
from pacframework.core.scene.entities import MovingEntity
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
