from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from pacframework.core.navigation.geometry import Point, Polygon

if TYPE_CHECKING:
    from pacframework.core.scene.entities import MovingEntity


class MovementController(ABC):
    """Abstract base class for movement patterns."""

    def __init__(self) -> None:
        self.on_arrival: Callable[[], None] | None = None

    @abstractmethod
    def update(self, *, delta_time: float, entity: "MovingEntity") -> None:
        """Update position, direction, and animation state of the entity.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The MovingEntity being controlled.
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
        walkbox: Polygon | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> None:
        """Calculate and initiate path towards target coordinates.

        Args:
            entity: The target entity to navigate.
            target: The destination Point coordinates.
            walkbox: Optional walkbox constraint.
            on_arrival: Optional callback invoked upon arrival.
            obstacles: Optional obstacle polygons to navigate around.
        """
        ...


class StaticMovementController(MovementController):
    """Movement controller for static entities."""

    def update(self, *, delta_time: float, entity: "MovingEntity") -> None:
        """No-op update for static entities.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The MovingEntity instance.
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
