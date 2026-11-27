from typing import Literal

from pydantic import Field

from pacframework.core.navigation.controllers.base import BaseMovementConfig, MovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.registries.movement import movement_registry


class StationaryMovementConfig(BaseMovementConfig):
    """Configuration for stationary/fixed position entities playing looped actions."""

    movement_type: Literal["stationary"] = Field(default="stationary", alias="type")
    position: PixelPoint = Field(description="Fixed coordinate where the entity is placed in virtual pixels.")
    action: str = Field(default="loop", description="Animation action name to play/loop.")
    fps: float | None = Field(default=None, description="Optional custom playback frame rate.")

    def get_initial_spawn_position(self) -> Point:
        """Resolve initial spawn coordinates from the configured stationary position.

        Returns:
            Initial spawn Point coordinates.
        """
        return Point(x=float(self.position.x), y=float(self.position.y))


@movement_registry.register(type_name="stationary", config_model=StationaryMovementConfig)
class StationaryMovementController(MovementController):
    """Movement controller for fixed-position entities that loop an animation."""

    config_model = StationaryMovementConfig

    def __init__(self, *, position: Point, action: str = "loop", fps: float | None = None) -> None:
        self.position = position
        self.action = action
        self.fps = fps

    @classmethod
    def create_component(cls, *, config: StationaryMovementConfig, **kwargs: object) -> "StationaryMovementController":
        """Factory method to instantiate controller from config.

        Args:
            config: Stationary movement configuration model.
            **kwargs: Additional keyword arguments.

        Returns:
            The instantiated StationaryMovementController.
        """
        return cls(position=config.position.to_point(), action=config.action, fps=config.fps)

    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        """Advance animation timer and lock entity to configured stationary position.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The controlled NavigableEntity instance.
        """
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
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        if value:
            self.position = value[0]
