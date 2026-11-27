import math
from typing import Literal

from pydantic import Field

from pacframework.core.navigation.controllers.base import BaseMovementConfig, MovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.registries.movement import movement_registry


class PatrolMovementConfig(BaseMovementConfig):
    """Configuration for patrol movement pattern."""

    movement_type: Literal["patrol"] = Field(default="patrol", alias="type")
    waypoints: list[PixelPoint] = Field(description="Coordinates defining the patrol path in virtual pixels.")
    mode: Literal["pingpong", "loop"] = Field(default="pingpong", description="Patrol path completion behavior.")

    def get_initial_spawn_position(self) -> Point:
        """Resolve initial spawn coordinates from the first patrol waypoint.

        Returns:
            Initial spawn Point coordinates, or Point(0, 0) if waypoints are empty.
        """
        if self.waypoints:
            first_wp = self.waypoints[0]
            return Point(x=float(first_wp.x), y=float(first_wp.y))
        return Point(x=0.0, y=0.0)


@movement_registry.register(type_name="patrol", config_model=PatrolMovementConfig)
class PatrolMovementController(MovementController):
    """Controller that moves the entity along a patrol path (pingpong or loop)."""

    config_model = PatrolMovementConfig

    def __init__(
        self,
        *,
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

    @classmethod
    def create_component(cls, *, config: PatrolMovementConfig, **kwargs: object) -> "PatrolMovementController":
        """Factory method to instantiate controller from config.

        Args:
            config: Patrol movement configuration model.
            **kwargs: Additional keyword arguments.

        Returns:
            The instantiated PatrolMovementController.
        """
        return cls(patrol_path=[wp.to_point() for wp in config.waypoints], patrol_mode=config.mode)

    @property
    def waypoints(self) -> list[Point]:
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._waypoints = list(value)

    @property
    def is_moving(self) -> bool:
        return len(self._waypoints) > 0

    def resume_movement(self) -> None:
        """Resume patrol movement if stopped without waypoints."""
        if not self._waypoints and self.patrol_path:
            self._set_next_patrol_waypoint()

    def _set_next_patrol_waypoint(self) -> None:
        if not self.patrol_path:
            return

        target = self.patrol_path[self._current_patrol_idx]
        self._waypoints = [target]

    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        """Advance entity along patrol waypoints based on patrol mode.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The controlled NavigableEntity instance.
        """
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

        scale_ratio = entity.current_scale / entity.scale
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
