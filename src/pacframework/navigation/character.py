"""Player Character — Manages character positioning, movement, and rendering.

Provides vector movement along calculated waypoints and Z-ordered drawing.
"""

import logging
import math
from collections.abc import Callable

import arcade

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
    ) -> None:
        """Initialize PlayerCharacter.

        Args:
            x: Initial X coordinate.
            y: Initial Y coordinate.
            speed: Movement speed in pixels per second.
            radius: Character avatar visual radius in pixels.
        """
        self.x: float = x
        self.y: float = y
        self.speed: float = speed
        self.radius: float = radius
        self.waypoints: list[tuple[float, float]] = []
        self.facing_angle: float = 0.0  # Angle in radians
        self.on_arrival: Callable[[], None] | None = None

    @property
    def is_moving(self) -> bool:
        """Check if character is currently moving along waypoints."""
        return len(self.waypoints) > 0

    @property
    def position(self) -> tuple[float, float]:
        """Get current (x, y) position tuple."""
        return (self.x, self.y)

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
        target: tuple[float, float],
        walkbox: list[list[float]] | None = None,
        on_arrival: Callable[[], None] | None = None,
    ) -> None:
        """Set a target destination and calculate path waypoints.

        Args:
            target: Destination (x, y) coordinate.
            walkbox: Optional walkbox polygon to clamp movement path.
            on_arrival: Optional callback invoked when reaching final destination.
        """
        self.on_arrival = on_arrival
        path = find_path((self.x, self.y), target, walkbox)
        # Omit start point if already present
        if len(path) > 1 and path[0] == (self.x, self.y):
            self.waypoints = path[1:]
        else:
            self.waypoints = path

        logger.debug("Set destination to %s, waypoints: %s", target, self.waypoints)

    def update(self, delta_time: float) -> None:
        """Update character position along active waypoints.

        Args:
            delta_time: Frame elapsed time in seconds.
        """
        if not self.waypoints:
            return

        target_x, target_y = self.waypoints[0]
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
            if not self.waypoints and self.on_arrival:
                callback = self.on_arrival
                self.on_arrival = None
                callback()
        else:
            # Move towards waypoint
            self.x += (dx / distance) * move_step
            self.y += (dy / distance) * move_step

    def draw(self) -> None:
        """Render the player character avatar."""
        try:
            # Draw outer glow / shadow
            shadow_rect = arcade.rect.LBWH(
                self.x - self.radius,
                self.y - (self.radius * 0.4),
                self.radius * 2,
                self.radius * 0.8,
            )
            arcade.draw_rect_filled(shadow_rect, (0, 0, 0, 100))

            # Draw body circle (gold/amber)
            body_color = (245, 195, 60, 255)
            arcade.draw_circle_filled(self.x, self.y, self.radius, body_color)

            # Draw border outline
            border_color = (40, 30, 10, 255)
            arcade.draw_circle_outline(self.x, self.y, self.radius, border_color, 2)

            # Draw direction indicator dot
            dir_x = self.x + math.cos(self.facing_angle) * (self.radius * 0.6)
            dir_y = self.y + math.sin(self.facing_angle) * (self.radius * 0.6)
            arcade.draw_circle_filled(dir_x, dir_y, 4, (30, 30, 30, 255))
        except RuntimeError as e:
            logger.debug("Skipping PlayerCharacter draw (no window context): %s", e)
