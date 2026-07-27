"""Player Character — Manages character positioning, movement, animations, and rendering.

Provides vector movement along calculated waypoints, sprite sheet animation, and Z-ordered drawing.
"""

import logging
import math
from collections.abc import Callable
from pathlib import Path

import arcade

from pacframework.navigation.pathfinding import find_path

logger = logging.getLogger(__name__)

# Path to project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class PlayerCharacter:
    """Represents the player avatar in the Point & Click scene."""

    def __init__(
        self,
        x: float = 200.0,
        y: float = 150.0,
        speed: float = 160.0,
        radius: float = 16.0,
        scale: float = 0.75,
    ) -> None:
        """Initialize PlayerCharacter.

        Args:
            x: Initial X coordinate (feet ground position).
            y: Initial Y coordinate (feet ground position).
            speed: Movement speed in pixels per second.
            radius: Character avatar visual radius in pixels (for fallback rendering).
            scale: Sprite visual scale factor.
        """
        self.x: float = x
        self.y: float = y
        self.speed: float = speed
        self.radius: float = radius
        self.scale: float = scale
        self.waypoints: list[tuple[float, float]] = []
        self.facing_angle: float = 0.0  # Angle in radians (0.0 = right, pi = left)
        self.on_arrival: Callable[[], None] | None = None

        # Animation state
        self.anim_time: float = 0.0
        self.walk_fps: float = 10.0
        self.sprite_textures_right: list[arcade.Texture] = []
        self.sprite_textures_left: list[arcade.Texture] = []
        self.frame_width: int = 96
        self.frame_height: int = 128
        self._textures_loaded: bool = False

    def _load_textures(self) -> None:
        """Attempt to load player sprite sheet textures when an active Arcade window is present."""
        if self._textures_loaded:
            return

        sheet_path = PROJECT_ROOT / "assets" / "sprites" / "player" / "player_sheet.png"
        if not sheet_path.exists():
            logger.warning("Player sprite sheet not found at: %s", sheet_path)
            return

        try:
            for i in range(8):
                tex_right = arcade.load_texture(
                    sheet_path,
                    x=i * self.frame_width,  # pyright: ignore[reportCallIssue]
                    y=0,  # pyright: ignore[reportCallIssue]
                    width=self.frame_width,  # pyright: ignore[reportCallIssue]
                    height=self.frame_height,  # pyright: ignore[reportCallIssue]
                )
                tex_left = tex_right.flip_horizontally()
                self.sprite_textures_right.append(tex_right)
                self.sprite_textures_left.append(tex_left)
            self._textures_loaded = True
            logger.info(
                "PlayerCharacter: Successfully loaded %d sprite textures from %s",
                len(self.sprite_textures_right),
                sheet_path,
            )
        except Exception as e:
            logger.debug("Could not load player sprite sheet yet (window active?): %s", e)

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
        """Update character position and animation frame.

        Args:
            delta_time: Frame elapsed time in seconds.
        """
        if not self.waypoints:
            self.anim_time = 0.0
            return

        # Advance animation clock
        self.anim_time += delta_time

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

    def draw(self) -> None:
        """Render the player character sprite or vector fallback avatar."""
        try:
            if not self._textures_loaded:
                self._load_textures()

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

            if self.sprite_textures_right:
                # Select current frame (frames 1..7 for walk animation, frame 0 for idle)
                frame_offset = int((self.anim_time * self.walk_fps) % 7) + 1 if self.is_moving else 0

                # Determine horizontal flip based on facing angle
                facing_left = math.cos(self.facing_angle) < 0.0
                textures = self.sprite_textures_left if facing_left else self.sprite_textures_right
                texture = textures[frame_offset]

                draw_width = self.frame_width * self.scale
                draw_height = self.frame_height * self.scale

                arcade.draw_texture_rect(
                    texture,
                    arcade.rect.LBWH(
                        self.x - (draw_width / 2.0),
                        self.y - 10.0,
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
