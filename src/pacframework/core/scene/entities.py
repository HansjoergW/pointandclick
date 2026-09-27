"""Character classes — Manages positioning, movement, animations, and rendering.

Provides abstractions for both player and scenery character movement and drawing.
"""

import logging
from collections.abc import Callable, Sequence
from typing import Any, Protocol

from pacframework.core.navigation.controllers.base import (
    MovementController,
    NavigableMovementController,
    StaticMovementController,
)
from pacframework.core.navigation.geometry import Direction, Point, Polygon

logger = logging.getLogger(__name__)


class SpriteSheetAnimator(Protocol):
    """Protocol defining the expected interface for animation providers in the scene layer."""

    frame_width: int
    frame_height: int

    def get_animation_textures(self, *, action: Any, direction: Any = None) -> list[Any]:
        """Retrieve the list of texture frames for a specific action and direction.

        Args:
            action: The animation action identifier.
            direction: Optional direction identifier.

        Returns:
            List of texture objects for the frame sequence.
        """
        ...

    def get_idle_texture(self, *, direction: Any = None) -> Any:
        """Retrieve the idle/standing frame texture.

        Args:
            direction: Optional direction identifier.

        Returns:
            The idle texture frame.
        """
        ...


class Entity:
    """Base class for all visual game entities that exist in the scene space."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        scale: float = 1.0,
        radius: float = 16.0,
        ground_offset: float = 0.0,
    ) -> None:
        pos = position or Point(x=0.0, y=0.0)
        self.x: float = float(pos.x)
        self.y: float = float(pos.y)
        self.scale: float = scale
        self.radius: float = radius
        self.ground_offset: float = ground_offset
        self.render_y_offset: float = 0.0

    @property
    def current_scale(self) -> float:
        """Get the current visual scale factor of the entity."""
        return self.scale

    @property
    def position(self) -> Point:
        """Get current position as Point."""
        return Point(x=self.x, y=self.y)

    def get_relative_bounding_box(self, *, min_size: float = 16.0) -> tuple[float, float, float, float]:
        """Calculate the relative bounding box (min_x, min_y, max_x, max_y) around the entity anchor.

        Args:
            min_size: Minimum width and height for the clickable region in pixels.

        Returns:
            Tuple of (min_x, min_y, max_x, max_y) relative to entity (x, y).
        """
        r = self.radius * self.current_scale
        h = r * 4.0
        min_x = -max(r, min_size / 2.0)
        max_x = max(r, min_size / 2.0)
        base_y = self.ground_offset + self.render_y_offset
        min_y = base_y
        max_y = base_y + max(h, min_size)
        return (min_x, min_y, max_x, max_y)

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the entity's ground pivot point for sorting.

        Returns:
            The rounded integer Y ground pivot coordinate.
        """
        return round(self.y + self.ground_offset)

    def set_position(self, *, position: Point) -> None:
        """Set position directly using a Point.

        Args:
            position: The target Point position.
        """
        self.x = position.x
        self.y = position.y


class StaticSceneryEntity(Entity):
    """Represents an unmoving static scenery object anchored in scene coordinates."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        scale: float = 1.0,
        radius: float = 16.0,
        ground_offset: float = 0.0,
    ) -> None:
        super().__init__(
            position=position,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
        )


class MovingEntity(Entity):
    """Base class for entities that move along waypoints with animated textures and controllers."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        speed: float = 100.0,
        scale: float = 1.5,
        radius: float = 16.0,
        ground_offset: float = -10.0,
        animator: SpriteSheetAnimator | None = None,
        draw_shadow: bool = True,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
        movement_controller: MovementController | None = None,
    ) -> None:
        super().__init__(position=position, scale=scale, radius=radius, ground_offset=ground_offset)
        self.speed: float = speed
        self.animator: SpriteSheetAnimator | None = animator
        self.movement_controller: MovementController = movement_controller or StaticMovementController()
        self._controller_stack: list[MovementController] = []
        self.facing_angle: float = 0.0  # Angle in radians
        self.draw_shadow: bool = draw_shadow
        self.render_y_offset: float = render_y_offset
        self.perspective_scaling: Any = perspective_scaling

        # Animation State
        self.anim_time: float = 0.0
        self.walk_fps: float = 10.0
        self.frame_width: int = 64
        self.frame_height: int = 64
        self.paused: bool = False
        self.current_action: str | None = None

    def get_relative_bounding_box(self, *, min_size: float = 16.0) -> tuple[float, float, float, float]:
        """Calculate the snug relative bounding box taking perspective/dynamic scale into account.

        Args:
            min_size: Minimum pixel dimension.

        Returns:
            Tuple of (min_x, min_y, max_x, max_y) relative coordinates.
        """
        return super().get_relative_bounding_box(min_size=min_size)

    @property
    def current_scale(self) -> float:
        """Get the dynamically computed scale factor based on perspective projection."""
        if self.perspective_scaling is None:
            return self.scale

        ps = self.perspective_scaling
        if ps.y_far == ps.y_near:
            return ps.scale_near

        # Clamp Y coordinate between y_near and y_far
        y_min = min(ps.y_near, ps.y_far)
        y_max = max(ps.y_near, ps.y_far)
        clamped_y = max(y_min, min(y_max, self.y))

        # Linear interpolation
        t = (clamped_y - ps.y_near) / (ps.y_far - ps.y_near)
        return ps.scale_near + t * (ps.scale_far - ps.scale_near)

    @property
    def waypoints(self) -> list[Point]:
        """Expose waypoints from the active movement controller."""
        return self.movement_controller.waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set waypoints on the active movement controller."""
        self.movement_controller.waypoints = value

    @property
    def on_arrival(self) -> Callable[[], None] | None:
        """Get the on_arrival callback from the active movement controller."""
        return self.movement_controller.on_arrival

    @on_arrival.setter
    def on_arrival(self, value: Callable[[], None] | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set the on_arrival callback on the active movement controller."""
        self.movement_controller.on_arrival = value

    @property
    def current_direction(self) -> Direction:
        """Get cardinal direction enum derived from facing angle."""
        return Direction.from_radians(angle_rad=self.facing_angle)

    @current_direction.setter
    def current_direction(self, direction: Direction | str) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set cardinal direction directly via Direction enum or string alias."""
        dir_enum = Direction.from_str(value=direction) if isinstance(direction, str) else direction
        self.facing_angle = dir_enum.to_radians()

    @property
    def is_moving(self) -> bool:
        """Check if entity is currently in motion according to its controller."""
        if self.paused:
            return False
        return self.movement_controller.is_moving

    def push_movement_controller(self, *, controller: MovementController) -> None:
        """Push current movement controller to stack and activate a new controller.

        Args:
            controller: The new MovementController instance to activate.
        """
        self._controller_stack.append(self.movement_controller)
        self.movement_controller = controller

    def pop_movement_controller(self) -> MovementController | None:
        """Restore and return the previously active movement controller from the stack.

        Returns:
            The restored MovementController, or None if the stack was empty.
        """
        if self._controller_stack:
            restored = self._controller_stack.pop()
            self.movement_controller = restored
            return restored
        return None

    def set_position(self, *, position: Point) -> None:
        """Set position directly and clear active movement.

        Args:
            position: The target Point coordinate.
        """
        super().set_position(position=position)
        self.waypoints.clear()
        self.on_arrival = None

    def set_destination(
        self,
        *,
        target: Point,
        walkbox: Polygon | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> None:
        """Navigate to target coordinates using the active controller if navigable.

        Args:
            target: Destination Point coordinates.
            walkbox: Optional walkbox constraint.
            on_arrival: Optional callback invoked upon arrival.
            obstacles: Optional obstacle polygons to navigate around.
        """
        if isinstance(self.movement_controller, NavigableMovementController):
            self.movement_controller.set_destination(
                entity=self,
                target=target,
                walkbox=walkbox,
                on_arrival=on_arrival,
                obstacles=obstacles,
            )
        else:
            logger.warning(
                "set_destination called on %s with non-navigable controller: %s",
                type(self).__name__,
                type(self.movement_controller).__name__,
            )

    def update(self, *, delta_time: float) -> None:
        """Advance entity movement and animation via its active movement controller.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        if self.paused:
            return

        self.movement_controller.update(delta_time=delta_time, entity=self)

    def on_destination_reached(self) -> None:
        """Hook called when final waypoint is reached."""
        pass


def _create_default_destination_controller() -> MovementController:
    """Create default destination movement controller dynamically via registry."""
    from pacframework.core.registries.movement import movement_registry

    if movement_registry.has(type_name="destination"):
        model_cls = movement_registry.get_config_model(type_name="destination")
        config = model_cls()
        return movement_registry.create(config=config)

    # If registry has not loaded destination yet, load module dynamically without direct import
    import importlib

    importlib.import_module("pacframework.core.navigation.controllers.destination")
    model_cls = movement_registry.get_config_model(type_name="destination")
    config = model_cls()
    return movement_registry.create(config=config)


class PlayerCharacterEntity(MovingEntity):
    """Represents the player avatar in the Point & Click scene."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        speed: float = 160.0,
        radius: float = 16.0,
        scale: float = 1.5,
        animator: SpriteSheetAnimator | None = None,
        ground_offset: float = -10.0,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
        movement_controller: MovementController | None = None,
    ) -> None:
        resolved_controller = movement_controller or _create_default_destination_controller()
        pos = position or Point(x=200.0, y=150.0)
        super().__init__(
            position=pos,
            speed=speed,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
            animator=animator,
            render_y_offset=render_y_offset,
            perspective_scaling=perspective_scaling,
            movement_controller=resolved_controller,
        )
