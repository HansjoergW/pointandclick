"""Character classes — Manages positioning, movement, animations, and rendering.

Provides abstractions for both player and scenery character movement and drawing.
"""

import logging
from collections.abc import Callable, Sequence
from typing import Any

from pacframework.core.navigation.controllers.base import (
    MovementController,
    NavigableMovementController,
    StaticMovementController,
)
from pacframework.core.navigation.controllers.destination import DestinationMovementController
from pacframework.core.navigation.geometry import Direction, Point, Polygon
from pacframework.core.scene.entities_animator import SpriteSheetAnimator

logger = logging.getLogger(__name__)


class Entity:
    """Base class for all visual game entities that exist in the scene space."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        scale: float = 1.0,
        radius: float = 16.0,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
    ) -> None:
        pos = position or Point(x=0.0, y=0.0)
        self.x: float = float(pos.x)
        self.y: float = float(pos.y)
        self.scale: float = scale
        self.radius: float = radius
        self.anchor_offset_y: float = float(anchor_offset_y)
        self.elevation: float = float(elevation)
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
        base_y = self.elevation + self.render_y_offset
        min_y = base_y
        max_y = base_y + max(h, min_size)
        return (min_x, min_y, max_x, max_y)

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the entity's ground pivot point for sorting.

        Returns:
            The rounded integer Y ground pivot coordinate.
        """
        return round(self.y)

    def set_position(self, *, position: Point) -> None:
        """Set position directly using a Point.

        Args:
            position: The target Point position.
        """
        self.x = position.x
        self.y = position.y

    def pause_movement(self) -> None:
        """Pause active movement if entity supports movement control (default no-op)."""
        pass

    def resume_movement(self) -> None:
        """Resume movement if entity supports movement control (default no-op)."""
        pass

    def navigate_to(
        self,
        *,
        target: Point,
        walkboxes: Sequence[Polygon] | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> bool:
        """Navigate to target coordinates if entity supports navigation (default no-op returning False).

        Args:
            target: Target destination coordinates.
            walkboxes: Optional sequence of active walkbox polygons constraining movement.
            on_arrival: Optional callback invoked upon arrival.
            obstacles: Optional obstacle polygons to navigate around.

        Returns:
            True if navigation was initiated, False otherwise.
        """
        return False

    def pop_movement_controller(self) -> Any | None:
        """Pop previously stacked movement controller if supported.

        Returns:
            The restored MovementController or None if not supported/empty.
        """
        return None

    def set_direction(self, *, direction: Direction | str) -> None:
        """Set cardinal facing direction if supported (default no-op).

        Args:
            direction: Direction enum or string identifier.
        """
        pass

    def play_animation(
        self,
        *,
        animation: str,
        loop: bool = False,
        on_complete: Callable[[], None] | None = None,
    ) -> None:
        """Play a named animation sequence if supported (default immediate no-op).

        Args:
            animation: Named animation sequence key from the entity's Sprite-Sheet Manifest.
            loop: Whether the animation repeats indefinitely.
            on_complete: Optional callback invoked when a non-looping animation finishes.
        """
        if not loop and on_complete is not None:
            on_complete()


class StaticSceneryEntity(Entity):
    """Represents an unmoving static scenery object anchored in scene coordinates."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        scale: float = 1.0,
        radius: float = 16.0,
        width: int | None = None,
        height: int | None = None,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
    ) -> None:
        super().__init__(
            position=position,
            scale=scale,
            radius=radius,
            anchor_offset_y=anchor_offset_y,
            elevation=elevation,
        )
        self.width: int | None = width
        self.height: int | None = height

    def get_relative_bounding_box(self, *, min_size: float = 16.0) -> tuple[float, float, float, float]:
        """Calculate the relative bounding box around the static scenery anchor.

        Args:
            min_size: Minimum width and height for the clickable region in pixels.

        Returns:
            Tuple of (min_x, min_y, max_x, max_y) relative to entity (x, y).
        """
        if self.width is not None or self.height is not None:
            w = max(float(self.width) if self.width is not None else min_size, min_size)
            h = max(float(self.height) if self.height is not None else min_size, min_size)
            min_x = -(w / 2.0)
            max_x = w / 2.0
            min_y = self.elevation + self.render_y_offset - self.anchor_offset_y
            max_y = min_y + h
            return (min_x, min_y, max_x, max_y)
        return super().get_relative_bounding_box(min_size=min_size)


class MovingEntity(Entity):
    """Base class for entities that move along waypoints with animated textures and controllers."""

    def __init__(
        self,
        *,
        position: Point | None = None,
        speed: float = 100.0,
        scale: float = 1.5,
        base_width: int | None = None,
        base_height: int | None = None,
        radius: float = 16.0,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        animator: SpriteSheetAnimator | None = None,
        draw_shadow: bool = False,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
        movement_controller: MovementController | None = None,
    ) -> None:
        super().__init__(
            position=position,
            scale=scale,
            radius=radius,
            anchor_offset_y=anchor_offset_y,
            elevation=elevation,
        )
        self.speed: float = speed
        self.base_width: int | None = base_width
        self.base_height: int | None = base_height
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
        self._active_animation_loop: bool = True
        self._active_animation_duration: float | None = None
        self._active_animation_on_complete: Callable[[], None] | None = None

    @property
    def perspective_factor(self) -> float:
        """Compute the multiplicative perspective scale factor at the entity's ground Y coordinate.

        Returns:
            Interpolated perspective factor when perspective scaling is active, otherwise 1.0.
        """
        if self.perspective_scaling is None:
            return 1.0

        ps = self.perspective_scaling
        if ps.y_far == ps.y_near:
            return float(ps.scale_near)

        y_min = min(ps.y_near, ps.y_far)
        y_max = max(ps.y_near, ps.y_far)
        clamped_y = max(y_min, min(y_max, self.y))

        t = (clamped_y - ps.y_near) / (ps.y_far - ps.y_near)
        return float(ps.scale_near + t * (ps.scale_far - ps.scale_near))

    def resolve_effective_scale(self, *, native_width: float, native_height: float) -> tuple[float, float]:
        """Resolve effective independent (scale_x, scale_y) preserving non-uniform aspect ratios across perspective.

        Args:
            native_width: Native unscaled frame or texture width in pixels.
            native_height: Native unscaled frame or texture height in pixels.

        Returns:
            Tuple of (effective_scale_x, effective_scale_y).
        """
        p = self.perspective_factor
        default_base = 1.0 if self.perspective_scaling is not None else self.scale
        base_sx = (
            float(self.base_width) / float(native_width)
            if self.base_width is not None and native_width > 0
            else default_base
        )
        base_sy = (
            float(self.base_height) / float(native_height)
            if self.base_height is not None and native_height > 0
            else default_base
        )
        return (base_sx * p, base_sy * p)

    def get_relative_bounding_box(self, *, min_size: float = 16.0) -> tuple[float, float, float, float]:
        """Calculate the relative bounding box around the moving entity anchor.

        Uses explicit ``base_width`` / ``base_height`` scaled by ``perspective_factor`` when set,
        otherwise falls back to ``Entity.get_relative_bounding_box``.

        Args:
            min_size: Minimum width and height for the clickable region in pixels.

        Returns:
            Tuple of (min_x, min_y, max_x, max_y) relative to entity (x, y).
        """
        if self.base_width is not None or self.base_height is not None:
            p = self.perspective_factor
            w = max(float(self.base_width) * p if self.base_width is not None else min_size, min_size)
            h = max(float(self.base_height) * p if self.base_height is not None else min_size, min_size)
            min_x = -(w / 2.0)
            max_x = w / 2.0
            base_y = self.elevation + self.render_y_offset
            return (min_x, base_y, max_x, base_y + h)
        return super().get_relative_bounding_box(min_size=min_size)

    @property
    def current_scale(self) -> float:
        """Get the dynamically computed scale factor based on perspective projection."""
        if self.perspective_scaling is None:
            return self.scale
        return self.perspective_factor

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

    def set_direction(self, *, direction: Direction | str) -> None:
        """Set cardinal facing direction directly via Direction enum or string alias.

        Args:
            direction: Direction enum or string alias.
        """
        self.current_direction = direction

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

    def pause_movement(self) -> None:
        """Pause active movement by pushing a static controller onto the controller stack."""
        self.push_movement_controller(controller=StaticMovementController())
        self.paused = True

    def resume_movement(self) -> None:
        """Resume active movement by popping the controller stack and resuming the controller."""
        if self._controller_stack:
            self.pop_movement_controller()
        self.paused = False
        self.movement_controller.resume_movement()

    def navigate_to(
        self,
        *,
        target: Point,
        walkboxes: Sequence[Polygon] | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> bool:
        """Navigate to target coordinates, pushing a DestinationMovementController if non-navigable.

        Args:
            target: Destination Point coordinates.
            walkboxes: Optional sequence of active walkbox polygons constraining movement.
            on_arrival: Optional callback invoked upon arrival.
            obstacles: Optional obstacle polygons to navigate around.

        Returns:
            True indicating navigation was accepted and started.
        """
        if not isinstance(self.movement_controller, NavigableMovementController):
            self.push_movement_controller(controller=DestinationMovementController())

        self.set_destination(
            target=target,
            walkboxes=walkboxes,
            on_arrival=on_arrival,
            obstacles=obstacles,
        )
        return True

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
        walkboxes: Sequence[Polygon] | None = None,
        on_arrival: Callable[[], None] | None = None,
        obstacles: Sequence[Polygon] | None = None,
    ) -> None:
        """Navigate to target coordinates using the active controller if navigable.

        Args:
            target: Destination Point coordinates.
            walkboxes: Optional sequence of active walkbox polygons constraining movement.
            on_arrival: Optional callback invoked upon arrival.
            obstacles: Optional obstacle polygons to navigate around.
        """
        if isinstance(self.movement_controller, NavigableMovementController):
            self.movement_controller.set_destination(
                entity=self,
                target=target,
                walkboxes=walkboxes,
                on_arrival=on_arrival,
                obstacles=obstacles,
            )
        else:
            logger.warning(
                "set_destination called on %s with non-navigable controller: %s",
                type(self).__name__,
                type(self.movement_controller).__name__,
            )

    def play_animation(
        self,
        *,
        animation: str,
        loop: bool = False,
        on_complete: Callable[[], None] | None = None,
    ) -> None:
        """Play a named animation sequence from the entity's Sprite-Sheet Manifest.

        Args:
            animation: Named animation sequence key.
            loop: Whether the animation repeats indefinitely.
            on_complete: Optional callback invoked when a non-looping animation completes.
        """
        self.current_action = animation
        self.anim_time = 0.0
        self._active_animation_loop = loop
        self._active_animation_on_complete = on_complete
        if loop:
            self._active_animation_duration = None
            return

        frames: list[Any] = []
        if self.animator is not None:
            frames = self.animator.get_animation_textures(action=animation, direction=self.current_direction)
        if frames and self.walk_fps > 0.0:
            self._active_animation_duration = len(frames) / self.walk_fps
        else:
            self._active_animation_duration = None
            callback = self._active_animation_on_complete
            self._active_animation_on_complete = None
            if callback is not None:
                callback()

    def update(self, *, delta_time: float) -> None:
        """Advance entity movement and animation via its active movement controller.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        if self._active_animation_duration is not None and not self._active_animation_loop:
            self.anim_time += delta_time
            if self.anim_time >= self._active_animation_duration:
                self._active_animation_duration = None
                callback = self._active_animation_on_complete
                self._active_animation_on_complete = None
                if callback is not None:
                    callback()

        if self.paused:
            return

        self.movement_controller.update(delta_time=delta_time, entity=self)

    def on_destination_reached(self) -> None:
        """Hook called when final waypoint is reached."""
        pass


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
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        draw_shadow: bool = False,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
        movement_controller: MovementController | None = None,
    ) -> None:
        resolved_controller = movement_controller or DestinationMovementController()
        pos = position or Point(x=200.0, y=150.0)
        super().__init__(
            position=pos,
            speed=speed,
            scale=scale,
            radius=radius,
            anchor_offset_y=anchor_offset_y,
            elevation=elevation,
            animator=animator,
            draw_shadow=draw_shadow,
            render_y_offset=render_y_offset,
            perspective_scaling=perspective_scaling,
            movement_controller=resolved_controller,
        )
