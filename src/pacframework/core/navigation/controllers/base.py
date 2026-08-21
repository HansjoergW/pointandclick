from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pacframework.core.scene.entities import MovingEntity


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
        """No-op update for static entities."""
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
    def waypoints(self, value: list[Point]) -> None:
        """No-op waypoints setter."""
        pass
