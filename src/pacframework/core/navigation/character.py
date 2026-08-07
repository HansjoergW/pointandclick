"""Character classes — Manages positioning, movement, animations, and rendering.

Provides abstractions for both player and scenery character movement and drawing.
"""

import logging
import math
from collections.abc import Callable
from typing import Literal

import arcade

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path
from pacframework.rendering.animation import (
    AnimationAction,
    AnimationDirection,
    SpriteSheetAnimationProvider,
)

logger = logging.getLogger(__name__)


class Entity:
    """Base class for all visual game entities that exist in the scene space."""

    def __init__(
        self,
        x: float,
        y: float,
        scale: float = 1.0,
        radius: float = 16.0,
        ground_offset: float = 0.0,
    ) -> None:
        self.x: float = x
        self.y: float = y
        self.scale: float = scale
        self.radius: float = radius
        self.ground_offset: float = ground_offset

    @property
    def position(self) -> tuple[float, float]:
        """Get current (x, y) position tuple."""
        return (self.x, self.y)

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the entity's ground pivot point for sorting."""
        return int(self.y + self.ground_offset)

    def set_position(self, x: float, y: float) -> None:
        """Set position directly."""
        self.x = x
        self.y = y


class MovingEntity(Entity):
    """Abstract base class for entities that move along waypoints with animated textures."""

    def __init__(
        self,
        x: float,
        y: float,
        speed: float = 100.0,
        scale: float = 1.5,
        radius: float = 16.0,
        ground_offset: float = -10.0,
        animator: SpriteSheetAnimationProvider | None = None,
    ) -> None:
        super().__init__(x=x, y=y, scale=scale, radius=radius, ground_offset=ground_offset)
        self.speed: float = speed
        self.animator: SpriteSheetAnimationProvider | None = animator
        self.waypoints: list[Point] = []
        self.facing_angle: float = 0.0  # Angle in radians

        # Animation State
        self.anim_time: float = 0.0
        self.walk_fps: float = 10.0
        self.frame_width: int = 64
        self.frame_height: int = 64

    @property
    def is_moving(self) -> bool:
        """Check if entity is currently moving."""
        return len(self.waypoints) > 0

    def set_position(self, x: float, y: float) -> None:
        """Set position directly and clear active movement."""
        super().set_position(x, y)
        self.waypoints.clear()

    def update(self, delta_time: float) -> None:
        """Update entity position and advance animation clock."""
        if not self.waypoints:
            self.anim_time = 0.0
            return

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
            self.x = target_x
            self.y = target_y
            self.waypoints.pop(0)
            if not self.waypoints:
                self.anim_time = 0.0
                self.on_destination_reached()
        else:
            self.x += (dx / distance) * move_step
            self.y += (dy / distance) * move_step

    def on_destination_reached(self) -> None:
        """Hook called when final waypoint is reached."""
        pass

    def get_current_direction(self) -> AnimationDirection:
        """Calculate the current facing direction based on facing_angle."""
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
        """Render character shadow and sprite or fallback vector shapes."""
        try:
            # Shadow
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
                # Vector Fallback
                body_color = (245, 195, 60, 255)
                arcade.draw_circle_filled(self.x, self.y + self.radius, self.radius, body_color)
                border_color = (40, 30, 10, 255)
                arcade.draw_circle_outline(self.x, self.y + self.radius, self.radius, border_color, 2)
                dir_x = self.x + math.cos(self.facing_angle) * (self.radius * 0.6)
                dir_y = (self.y + self.radius) + math.sin(self.facing_angle) * (self.radius * 0.6)
                arcade.draw_circle_filled(dir_x, dir_y, 4, (30, 30, 30, 255))
        except RuntimeError as e:
            logger.debug("Skipping draw (no window context): %s", e)


class PlayerCharacter(MovingEntity):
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
        super().__init__(
            x=x,
            y=y,
            speed=speed,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
            animator=animator,
        )
        self.on_arrival: Callable[[], None] | None = None

    def set_position(self, x: float, y: float) -> None:
        super().set_position(x, y)
        self.on_arrival = None

    def set_destination(
        self,
        target: Point,
        walkbox: Polygon | None = None,
        on_arrival: Callable[[], None] | None = None,
    ) -> None:
        self.on_arrival = on_arrival
        start_pt = Point(x=int(self.x), y=int(self.y))
        path = find_path(start_pt, target, walkbox)
        if len(path) > 1 and path[0].x == start_pt.x and path[0].y == start_pt.y:
            self.waypoints = path[1:]
        else:
            self.waypoints = path

    def on_destination_reached(self) -> None:
        if self.on_arrival:
            callback = self.on_arrival
            self.on_arrival = None
            callback()


class SceneryCharacter(MovingEntity):
    """NPC Scenery Character that patrols along a predefined list of waypoints."""

    def __init__(
        self,
        x: float,
        y: float,
        patrol_path: list[Point],
        patrol_mode: Literal["pingpong", "loop"] = "pingpong",
        speed: float = 100.0,
        scale: float = 1.5,
        radius: float = 16.0,
        ground_offset: float = -10.0,
        animator: SpriteSheetAnimationProvider | None = None,
    ) -> None:
        super().__init__(
            x=x,
            y=y,
            speed=speed,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
            animator=animator,
        )
        self.patrol_path: list[Point] = patrol_path
        self.patrol_mode: Literal["pingpong", "loop"] = patrol_mode
        self._current_patrol_idx: int = 0
        self._direction: int = 1  # 1 for forward, -1 for backward (pingpong)

        # Start patrol immediately
        self._set_next_patrol_waypoint()

    def _set_next_patrol_waypoint(self) -> None:
        if not self.patrol_path:
            return

        target = self.patrol_path[self._current_patrol_idx]
        self.waypoints = [target]

    def on_destination_reached(self) -> None:
        """Selects the next waypoint on the patrol path."""
        n = len(self.patrol_path)
        if n <= 1:
            return

        if self.patrol_mode == "loop":
            self._current_patrol_idx = (self._current_patrol_idx + 1) % n
        else:  # pingpong
            next_idx = self._current_patrol_idx + self._direction
            if next_idx >= n:
                self._direction = -1
                self._current_patrol_idx = n - 2
            elif next_idx < 0:
                self._direction = 1
                self._current_patrol_idx = 1
            else:
                self._current_patrol_idx = next_idx

        self._set_next_patrol_waypoint()
