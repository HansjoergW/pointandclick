import logging
import math
from collections.abc import Callable, Sequence
from typing import Literal

from pydantic import Field

from pacframework.core.navigation.controllers.base import BaseMovementConfig, MovementController
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.registries.movement import movement_registry

logger = logging.getLogger(__name__)


class DestinationMovementConfig(BaseMovementConfig):
    """Configuration for destination movement controller."""

    movement_type: Literal["destination"] = Field(default="destination", alias="type")
    target: PixelPoint | None = Field(default=None, description="Optional initial target coordinate in virtual pixels.")

    def get_initial_spawn_position(self) -> Point:
        """Resolve initial spawn coordinates from target point if set.

        Returns:
            Initial spawn Point coordinates, or Point(0, 0) if no target is configured.
        """
        if self.target is not None:
            return Point(x=float(self.target.x), y=float(self.target.y))
        return Point(x=0.0, y=0.0)


@movement_registry.register(type_name="destination", config_model=DestinationMovementConfig)
class DestinationMovementController(MovementController):
    """Controller that moves the entity to a specific destination coordinate."""

    config_model = DestinationMovementConfig

    def __init__(self, *, target: Point | None = None) -> None:
        self._waypoints: list[Point] = [target] if target is not None else []
        self.on_arrival: Callable[[], None] | None = None

    @classmethod
    def create_component(
        cls,
        *,
        config: DestinationMovementConfig,
        **kwargs: object,
    ) -> "DestinationMovementController":
        """Factory method to instantiate controller from config.

        Args:
            config: The destination movement configuration.
            **kwargs: Additional keyword arguments.

        Returns:
            The instantiated DestinationMovementController.
        """
        return cls(target=config.target.to_point() if config.target is not None else None)

    @property
    def waypoints(self) -> list[Point]:
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._waypoints = list(value)

    @property
    def is_moving(self) -> bool:
        return len(self._waypoints) > 0

    def set_destination(
        self,
        *,
        entity: NavigableEntity,
        target: Point,
        walkboxes: Sequence[Polygon] | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> None:
        """Compute path to target and start movement.

        Args:
            entity: The controlled NavigableEntity.
            target: Destination coordinates Point.
            walkboxes: Optional sequence of active walkbox polygons constraining movement.
            on_arrival: Optional callback invoked on arrival.
            obstacles: Optional obstacle polygons to navigate around.
        """
        self.on_arrival = on_arrival
        start_pt = Point(x=int(entity.x), y=int(entity.y))
        char_scale = float(entity.current_scale)
        char_radius = float(entity.radius) * char_scale
        path = find_path(
            start=start_pt, end=target, walkboxes=walkboxes, obstacles=obstacles, character_radius=char_radius
        )
        if len(path) > 1 and path[0].x == start_pt.x and path[0].y == start_pt.y:
            self._waypoints = path[1:]
        else:
            self._waypoints = path
        entity.anim_time = 0.0
        logger.info(
            "Destination set for %s: start=(%s, %s), target=(%s, %s), waypoints=%s",
            type(entity).__name__,
            start_pt.x,
            start_pt.y,
            target.x,
            target.y,
            [(p.x, p.y) for p in self._waypoints],
        )

    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        """Advance entity movement along calculated waypoints.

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
                logger.info(
                    "Destination reached for %s at position: (%s, %s)",
                    type(entity).__name__,
                    entity.x,
                    entity.y,
                )
                if self.on_arrival:
                    callback = self.on_arrival
                    self.on_arrival = None
                    callback()
                entity.on_destination_reached()
        else:
            entity.x += (dx / distance) * move_step
            entity.y += (dy / distance) * move_step
