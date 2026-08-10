"""Character classes — Manages positioning, movement, animations, and rendering.

Provides abstractions for both player and scenery character movement and drawing.
"""

import logging
import math
from collections.abc import Callable
from typing import Any, Literal, Protocol

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path

logger = logging.getLogger(__name__)


class SpriteSheetAnimator(Protocol):
    """Protocol defining the expected interface for animation providers in the scene layer."""

    def get_animation_textures(self, action: Any, direction: Any = None) -> list[Any]:
        """Retrieve the list of texture frames for a specific action and direction."""
        ...

    def get_idle_texture(self, direction: Any = None) -> Any:
        """Retrieve the idle/standing frame texture."""
        ...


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
        animator: SpriteSheetAnimator | None = None,
        draw_shadow: bool = True,
    ) -> None:
        super().__init__(x=x, y=y, scale=scale, radius=radius, ground_offset=ground_offset)
        self.speed: float = speed
        self.animator: SpriteSheetAnimator | None = animator
        self.waypoints: list[Point] = []
        self.facing_angle: float = 0.0  # Angle in radians
        self.draw_shadow: bool = draw_shadow

        # Animation State
        self.anim_time: float = 0.0
        self.walk_fps: float = 10.0
        self.frame_width: int = 64
        self.frame_height: int = 64
        self.paused: bool = False

    @property
    def current_direction(self) -> str:
        """Get cardinal direction string derived from facing angle."""
        angle_deg = math.degrees(self.facing_angle) % 360
        if 45 <= angle_deg < 135:
            return "up"
        elif 135 <= angle_deg < 225:
            return "left"
        elif 225 <= angle_deg < 315:
            return "down"
        else:
            return "right"

    @current_direction.setter
    def current_direction(self, direction: str) -> None:
        """Set cardinal direction string directly."""
        angles = {
            "right": 0.0,
            "up": math.pi / 2,
            "left": math.pi,
            "down": -math.pi / 2,
        }
        if direction in angles:
            self.facing_angle = angles[direction]

    @property
    def is_moving(self) -> bool:
        """Check if entity is currently moving."""
        return len(self.waypoints) > 0 and not self.paused

    def set_position(self, x: float, y: float) -> None:
        """Set position directly and clear active movement."""
        super().set_position(x, y)
        self.waypoints.clear()

    def update(self, delta_time: float) -> None:
        """Update entity position and advance animation clock."""
        if self.paused:
            return

        self.anim_time += delta_time

        if not self.waypoints:
            return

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


class PlayerCharacter(MovingEntity):
    """Represents the player avatar in the Point & Click scene."""

    def __init__(
        self,
        x: float = 200.0,
        y: float = 150.0,
        speed: float = 160.0,
        radius: float = 16.0,
        scale: float = 1.5,
        animator: SpriteSheetAnimator | None = None,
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
        self.anim_time = 0.0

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
        animator: SpriteSheetAnimator | None = None,
        draw_shadow: bool = True,
    ) -> None:
        super().__init__(
            x=x,
            y=y,
            speed=speed,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
            animator=animator,
            draw_shadow=draw_shadow,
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
        self.anim_time = 0.0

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
