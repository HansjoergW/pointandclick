"""Player Character — Manages character positioning, movement, animations, and rendering.

Provides vector movement along calculated waypoints, sprite sheet animation, and Z-ordered drawing.
"""

import logging
import math
from collections.abc import Callable

import arcade

from pacframework.animation import (
    AnimationAction,
    AnimationDirection,
    SpriteSheetAnimationProvider,
)
from pacframework.navigation.geometry import Point, Polygon
from pacframework.navigation.pathfinding import find_path

logger = logging.getLogger(__name__)


class PlayerCharacter:
    """Represents the player avatar in the Point & Click scene."""

    def __init__(
        self,
        x: float = 200.0,
        y: float = 150.0,
        speed: float = 160.0,
        radius: float = 16.0,
        scale: float = 1.5,
        animator: SpriteSheetAnimationProvider | None = None,
        ground_offset: float = -10.0,
    ) -> None:
        """Initialize PlayerCharacter.

        Args:
            x: Initial X coordinate (feet ground position).
            y: Initial Y coordinate (feet ground position).
            speed: Movement speed in pixels per second.
            radius: Character avatar visual radius in pixels (for fallback rendering).
            scale: Sprite visual scale factor.
            animator: Provider supplying animation textures.
            ground_offset: Visual Y draw offset for the character's feet.
        """
        self.x: float = x
        self.y: float = y
        self.speed: float = speed
        self.radius: float = radius
        self.scale: float = scale
        self.animator: SpriteSheetAnimationProvider | None = animator
        self.ground_offset: float = ground_offset
        self.waypoints: list[Point] = []
        self.facing_angle: float = 0.0  # Angle in radians (0.0 = right, pi = left)
        self.on_arrival: Callable[[], None] | None = None

        # Animation state
        self.anim_time: float = 0.0
        self.walk_fps: float = 10.0
        self.frame_width: int = 64
        self.frame_height: int = 64

    @property
    def is_moving(self) -> bool:
        """Check if character is currently moving along waypoints."""
        return len(self.waypoints) > 0

    @property
    def position(self) -> tuple[float, float]:
        """Get current (x, y) position tuple."""
        return (self.x, self.y)

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the character's ground pivot point (feet position)."""
        return int(self.y + self.ground_offset)

    def set_position(self, x: float, y: float) -> None:
        """Set position directly and clear active waypoints and arrival callback.

        Args:
            x: New X coordinate.
            y: New Y coordinate.
        """
        self.x = x
        self.y = y
        self.waypoints.clear()
        self.on_arrival = None

    def set_destination(
        self,
        target: Point,
        walkbox: Polygon | None = None,
        on_arrival: Callable[[], None] | None = None,
    ) -> None:
        """Set a target destination and calculate path waypoints.

        Args:
            target: Destination Point.
            walkbox: Optional walkbox Polygon to clamp movement path.
            on_arrival: Optional callback invoked when reaching final destination.
        """
        self.on_arrival = on_arrival
        start_pt = Point(x=int(self.x), y=int(self.y))
        path = find_path(start_pt, target, walkbox)
        # Omit start point if already present
        if len(path) > 1 and path[0].x == start_pt.x and path[0].y == start_pt.y:
            self.waypoints = path[1:]
        else:
            self.waypoints = path

        logger.debug("Set destination to %s, waypoints: %s", target, self.waypoints)

    def update(self, delta_time: float) -> None:
        """Update character position and animation frame.

        Args:
            delta_time: Frame elapsed time in seconds.
        """
        if not self.waypoints:
            self.anim_time = 0.0
            return

        # Advance animation clock
        self.anim_time += delta_time

        target_pt = self.waypoints[0]
        target_x, target_y = float(target_pt.x), float(target_pt.y)
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)

        if distance > 0:
            self.facing_angle = math.atan2(dy, dx)

        move_step = self.speed * delta_time

        if distance <= move_step:
            # Reached current waypoint
            self.x = target_x
            self.y = target_y
            self.waypoints.pop(0)

            # Check if final destination reached
            if not self.waypoints:
                self.anim_time = 0.0
                if self.on_arrival:
                    callback = self.on_arrival
                    self.on_arrival = None
                    callback()
        else:
            # Move towards waypoint
            self.x += (dx / distance) * move_step
            self.y += (dy / distance) * move_step

    def get_current_direction(self) -> AnimationDirection:
        """Calculate the current facing direction based on facing_angle and return its string value."""
        angle_deg = math.degrees(self.facing_angle) % 360.0
        if 45.0 <= angle_deg < 135.0:
            return AnimationDirection.NORTH
        elif 135.0 <= angle_deg < 225.0:
            return AnimationDirection.EAST
        elif 225.0 <= angle_deg < 315.0:
            return AnimationDirection.SOUTH
        else:
            return AnimationDirection.WEST

    def draw(self) -> None:
        """Render the player character sprite or vector fallback avatar."""
        try:
            # Render shadow at feet position
            shadow_width = self.radius * 2.2
            shadow_height = self.radius * 0.7
            shadow_rect = arcade.rect.LBWH(
                self.x - (shadow_width / 2),
                self.y - (shadow_height / 2),
                shadow_width,
                shadow_height,
            )
            arcade.draw_rect_filled(shadow_rect, (0, 0, 0, 110))

            if self.animator:
                direction = self.get_current_direction()

                if self.is_moving:
                    textures = self.animator.get_animation_textures(AnimationAction.WALK, direction)
                    frame_offset = int((self.anim_time * self.walk_fps) % len(textures))
                    texture = textures[frame_offset]
                else:
                    texture = self.animator.get_idle_texture(direction)

                draw_width = self.frame_width * self.scale
                draw_height = self.frame_height * self.scale

                arcade.draw_texture_rect(
                    texture,
                    arcade.rect.LBWH(
                        self.x - (draw_width / 2.0),
                        self.y + self.ground_offset,
                        draw_width,
                        draw_height,
                    ),
                )
            else:
                # Vector fallback if sprite sheet is not available
                body_color = (245, 195, 60, 255)
                arcade.draw_circle_filled(self.x, self.y + self.radius, self.radius, body_color)
                border_color = (40, 30, 10, 255)
                arcade.draw_circle_outline(self.x, self.y + self.radius, self.radius, border_color, 2)
                dir_x = self.x + math.cos(self.facing_angle) * (self.radius * 0.6)
                dir_y = (self.y + self.radius) + math.sin(self.facing_angle) * (self.radius * 0.6)
                arcade.draw_circle_filled(dir_x, dir_y, 4, (30, 30, 30, 255))
        except RuntimeError as e:
            logger.debug("Skipping PlayerCharacter draw (no window context): %s", e)
