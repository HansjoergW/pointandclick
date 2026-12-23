from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.protocols import NavigableEntity


class BaseMovementConfig(BaseModel):
    """Base configuration model for movement patterns providing default polymorphic hooks."""

    render_y_offset: int = Field(default=0, description="Visual render offset added to drawing Y coordinate in pixels.")
    model_config = {"populate_by_name": True}

    def get_initial_spawn_position(self) -> Point:
        """Resolve initial spawn coordinates polymorphically for this movement pattern.

        Returns:
            Initial spawn Point coordinates (defaults to origin Point(0, 0)).
        """
        return Point(x=0.0, y=0.0)


class MovementController(ABC):
    """Abstract base class for movement patterns."""

    def __init__(self) -> None:
        self.on_arrival: Callable[[], None] | None = None

    @abstractmethod
    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        """Update position, direction, and animation state of the entity.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The NavigableEntity being controlled.
        """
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
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set the current list of waypoints."""
        pass

    def resume_movement(self) -> None:
        """Resume or advance movement after an interruption (e.g. cutscene)."""
        return None


@runtime_checkable
class NavigableMovementController(Protocol):
    """Protocol for movement controllers capable of navigating to target coordinates."""

    on_arrival: Callable[[], None] | None

    def set_destination(
        self,
        *,
        entity: Any,
        target: Point,
        walkboxes: Sequence[Polygon] | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> None:
        """Calculate and initiate path towards target coordinates.

        Args:
            entity: The target entity to navigate.
            target: The destination Point coordinates.
            walkboxes: Optional sequence of active walkbox polygons constraining movement.
            on_arrival: Optional callback invoked on arrival.
            obstacles: Optional obstacle polygons to navigate around.
        """
        ...


class StaticMovementController(MovementController):
    """Movement controller for static entities."""

    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        """No-op update for static entities.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The NavigableEntity instance.
        """
        pass

    @property
    def is_moving(self) -> bool:
        """Static entity is never moving."""
        return False

    @property
    def waypoints(self) -> list[Point]:
        """Static entity has no waypoints."""
        return []

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        """No-op waypoints setter."""
        pass
