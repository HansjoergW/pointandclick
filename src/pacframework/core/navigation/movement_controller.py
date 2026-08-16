"""Movement Controllers — Decouples movement logic and pathing from entities."""

import logging
import math
import random
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import TYPE_CHECKING, Literal

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path

if TYPE_CHECKING:
    from pacframework.core.scene.entities import MovingEntity

logger = logging.getLogger(__name__)


class MovementController(ABC):
    """Abstract base class for movement patterns."""

    @abstractmethod
    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        """Update position, direction, and animation state of the entity."""
        pass

    @property
    @abstractmethod
    def is_moving(self) -> bool:
        """Return True if the entity is currently executing movement."""
        pass

    @property
    @abstractmethod
    def waypoints(self) -> list[Point]:
        """Return the current list of waypoints."""
        pass

    @waypoints.setter
    @abstractmethod
    def waypoints(self, value: list[Point]) -> None:
        """Set the current list of waypoints."""
        pass


class StaticMovementController(MovementController):
    """Movement controller for static entities."""

    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        pass

    @property
    def is_moving(self) -> bool:
        return False

    @property
    def waypoints(self) -> list[Point]:
        return []

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        pass


class StationaryMovementController(MovementController):
    """Movement controller for fixed-position entities that loop an animation."""

    def __init__(self, position: Point, action: str = "run", fps: float | None = None) -> None:
        self.position = position
        self.action = action
        self.fps = fps

    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        if entity.paused:
            return

        entity.anim_time += delta_time
        entity.x = float(self.position.x)
        entity.y = float(self.position.y)
        if self.fps is not None:
            entity.walk_fps = self.fps
        entity.current_action = self.action

    @property
    def is_moving(self) -> bool:
        return False

    @property
    def waypoints(self) -> list[Point]:
        return [self.position]

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        if value:
            self.position = value[0]


class DestinationMovementController(MovementController):
    """Controller that moves the entity to a specific destination coordinate."""

    def __init__(self) -> None:
        self._waypoints: list[Point] = []
        self.on_arrival: Callable[[], None] | None = None

    @property
    def waypoints(self) -> list[Point]:
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        self._waypoints = value

    @property
    def is_moving(self) -> bool:
        return len(self._waypoints) > 0

    def set_destination(
        self,
        entity: "MovingEntity",
        target: Point,
        walkbox: Polygon | None = None,
        on_arrival: Callable[[], None] | None = None,
    ) -> None:
        """Compute path to target and start movement."""
        self.on_arrival = on_arrival
        start_pt = Point(x=int(entity.x), y=int(entity.y))
        path = find_path(start_pt, target, walkbox)
        if len(path) > 1 and path[0].x == start_pt.x and path[0].y == start_pt.y:
            self._waypoints = path[1:]
        else:
            self._waypoints = path
        entity.anim_time = 0.0

    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        if entity.paused:
            return

        entity.anim_time += delta_time

        if not self._waypoints:
            return

        target_pt = self._waypoints[0]
        target_x, target_y = float(target_pt.x), float(target_pt.y)
        dx = target_x - entity.x
        dy = target_y - entity.y
        distance = math.hypot(dx, dy)

        if distance > 0:
            entity.facing_angle = math.atan2(dy, dx)

        scale_ratio = getattr(entity, "current_scale", entity.scale) / entity.scale
        move_step = entity.speed * scale_ratio * delta_time

        if distance <= move_step:
            entity.x = target_x
            entity.y = target_y
            self._waypoints.pop(0)
            if not self._waypoints:
                entity.anim_time = 0.0
                if self.on_arrival:
                    callback = self.on_arrival
                    self.on_arrival = None
                    callback()
                entity.on_destination_reached()
        else:
            entity.x += (dx / distance) * move_step
            entity.y += (dy / distance) * move_step


class PatrolMovementController(MovementController):
    """Controller that moves the entity along a patrol path (pingpong or loop)."""

    def __init__(
        self,
        patrol_path: list[Point],
        patrol_mode: Literal["pingpong", "loop"] = "pingpong",
    ) -> None:
        self.patrol_path: list[Point] = patrol_path
        self.patrol_mode: Literal["pingpong", "loop"] = patrol_mode
        self._current_patrol_idx: int = 0
        self._direction: int = 1  # 1 for forward, -1 for backward
        self._waypoints: list[Point] = []

        # Start patrol immediately
        self._set_next_patrol_waypoint()

    @property
    def waypoints(self) -> list[Point]:
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        self._waypoints = value

    @property
    def is_moving(self) -> bool:
        return len(self._waypoints) > 0

    def _set_next_patrol_waypoint(self) -> None:
        if not self.patrol_path:
            return

        target = self.patrol_path[self._current_patrol_idx]
        self._waypoints = [target]

    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        if entity.paused:
            return

        entity.anim_time += delta_time

        if not self._waypoints:
            return

        target_pt = self._waypoints[0]
        target_x, target_y = float(target_pt.x), float(target_pt.y)
        dx = target_x - entity.x
        dy = target_y - entity.y
        distance = math.hypot(dx, dy)

        if distance > 0:
            entity.facing_angle = math.atan2(dy, dx)

        scale_ratio = getattr(entity, "current_scale", entity.scale) / entity.scale
        move_step = entity.speed * scale_ratio * delta_time

        if distance <= move_step:
            entity.x = target_x
            entity.y = target_y
            self._waypoints.pop(0)
            if not self._waypoints:
                entity.anim_time = 0.0
                # Advance patrol logic
                self._advance_patrol()
                self._set_next_patrol_waypoint()
                entity.on_destination_reached()
        else:
            entity.x += (dx / distance) * move_step
            entity.y += (dy / distance) * move_step

    def _advance_patrol(self) -> None:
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


class EllipseMovementController(MovementController):
    """Moves the entity along an elliptical orbit path with optional stochastic vertical drift."""

    def __init__(
        self,
        center: Point,
        radius_x: float,
        radius_y: float,
        render_y_offset: float = 0.0,
        render_y_offset_random: float = 0.0,
    ) -> None:
        self.center: Point = center
        self.radius_x: float = radius_x
        self.radius_y: float = radius_y
        self.base_render_y_offset: float = float(render_y_offset)
        self.render_y_offset_random: float = max(0.0, float(render_y_offset_random))
        self.theta: float = 0.0

        # Stochastic drift state
        self._current_y_offset: float = 0.0
        self._current_drift_dir: int = 0  # +1: up, -1: down, 0: neutral
        self._drift_persistence_steps: int = 0
        self._drift_timer: float = 0.0

    @property
    def waypoints(self) -> list[Point]:
        return []

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        pass

    @property
    def is_moving(self) -> bool:
        return True

    def _step_stochastic_drift(self) -> None:
        """Evaluate next drift direction based on current offset, boundaries, and directional inertia."""
        if self.render_y_offset_random <= 0.0:
            self._current_y_offset = 0.0
            return

        # Normalized position in [-1.0, 1.0]
        norm_pos = self._current_y_offset / self.render_y_offset_random if self.render_y_offset_random > 0 else 0.0

        # Boundary checks
        if norm_pos >= 1.0:
            # At upper limit: only stay or go down
            self._current_drift_dir = -1 if random.random() < 0.7 else 0
            self._drift_persistence_steps = 1
            return
        elif norm_pos <= -1.0:
            # At lower limit: only stay or go up
            self._current_drift_dir = 1 if random.random() < 0.7 else 0
            self._drift_persistence_steps = 1
            return

        # Base probabilities depending on distance from center (restoring force)
        # Closer to top (+1) -> p_up decreases, p_down increases
        # Closer to bottom (-1) -> p_down decreases, p_up increases
        p_up_base = 0.4 * (1.0 - norm_pos)
        p_down_base = 0.4 * (1.0 + norm_pos)
        p_neutral_base = 0.2

        # Directional inertia:
        inertia_bonus = max(0.0, 0.4 - self._drift_persistence_steps * 0.08)

        if self._current_drift_dir == 1:
            p_up = p_up_base + inertia_bonus
            p_down = p_down_base
            p_neutral = p_neutral_base
        elif self._current_drift_dir == -1:
            p_up = p_up_base
            p_down = p_down_base + inertia_bonus
            p_neutral = p_neutral_base
        else:
            p_up = p_up_base
            p_down = p_down_base
            p_neutral = p_neutral_base

        # Normalize probabilities
        total_p = p_up + p_down + p_neutral
        p_up /= total_p
        p_down /= total_p

        roll = random.random()
        if roll < p_up:
            new_dir = 1
        elif roll < p_up + p_down:
            new_dir = -1
        else:
            new_dir = 0

        if new_dir == self._current_drift_dir and new_dir != 0:
            self._drift_persistence_steps += 1
        else:
            self._current_drift_dir = new_dir
            self._drift_persistence_steps = 1

    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        if entity.paused:
            return

        entity.anim_time += delta_time

        # Calculate step in theta based on constant linear speed
        denom = math.sqrt((self.radius_x * math.sin(self.theta)) ** 2 + (self.radius_y * math.cos(self.theta)) ** 2)
        scale_ratio = getattr(entity, "current_scale", entity.scale) / entity.scale
        d_theta = (entity.speed * scale_ratio * delta_time) / denom if denom > 0 else 0.0

        self.theta = (self.theta + d_theta) % (2 * math.pi)

        # Update stochastic drift
        if self.render_y_offset_random > 0.0:
            self._drift_timer += delta_time
            # Update decision ~10 times per second for smooth organic behavior
            if self._drift_timer >= 0.1:
                self._step_stochastic_drift()
                self._drift_timer = 0.0

            # Smooth drift step per frame
            drift_speed = self.render_y_offset_random * 1.5  # pixels per second drift
            self._current_y_offset += self._current_drift_dir * drift_speed * delta_time
            # Clamp strictly within [-render_y_offset_random, render_y_offset_random]
            self._current_y_offset = max(
                -self.render_y_offset_random, min(self.render_y_offset_random, self._current_y_offset)
            )
        else:
            self._current_y_offset = 0.0

        # Update ground position (strictly elliptical, preserves Z-order sorting!)
        entity.x = float(self.center.x) + self.radius_x * math.cos(self.theta)
        entity.y = float(self.center.y) + self.radius_y * math.sin(self.theta)

        # Update visual render height
        entity.render_y_offset = self.base_render_y_offset + self._current_y_offset

        # Update facing angle to match tangent of movement
        vx = -self.radius_x * math.sin(self.theta)
        vy = self.radius_y * math.cos(self.theta)
        entity.facing_angle = math.atan2(vy, vx)
