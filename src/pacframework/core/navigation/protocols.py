"""Navigation protocols for decoupling movement controllers from concrete entity classes."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class NavigableEntity(Protocol):
    """Protocol defining the minimal attribute interface required by movement controllers."""

    x: float
    y: float
    speed: float
    scale: float
    radius: float
    paused: bool
    facing_angle: float
    anim_time: float
    render_y_offset: float
    walk_fps: float
    current_action: str | None

    @property
    def current_scale(self) -> float:
        """Dynamically computed or configured scale factor."""
        ...

    def on_destination_reached(self) -> None:
        """Hook invoked when the entity arrives at its final waypoint."""
        ...
