"""Character classes — Manages positioning, movement, animations, and rendering.

Provides abstractions for both player and scenery character movement and drawing.
"""

import logging
import math
from collections.abc import Callable
from typing import Any, Literal, Protocol

from pacframework.core.navigation.controllers.base import (
    MovementController,
    StaticMovementController,
)
from pacframework.core.navigation.controllers.destination import (
    DestinationMovementController,
)
from pacframework.core.navigation.controllers.patrol import (
    PatrolMovementController,
)
from pacframework.core.navigation.geometry import Point, Polygon

logger = logging.getLogger(__name__)


class SpriteSheetAnimator(Protocol):
    """Protocol defining the expected interface for animation providers in the scene layer."""

    frame_width: int
    frame_height: int

    def get_animation_textures(self, action: Any, direction: Any = None) -> list[Any]:
        """Retrieve the list of texture frames for a specific action and direction."""
        ...

    def get_idle_texture(self, direction: Any = None) -> Any:
        """Retrieve the idle/standing frame texture."""
        ...


class Entity:
    """Base class for all visual game entities that exist in the scene space."""

    def __init__(
        self,
        x: float,
        y: float,
        scale: float = 1.0,
        radius: float = 16.0,
        ground_offset: float = 0.0,
    ) -> None:
        self.x: float = x
        self.y: float = y
        self.scale: float = scale
        self.radius: float = radius
        self.ground_offset: float = ground_offset

    @property
    def position(self) -> tuple[float, float]:
        """Get current (x, y) position tuple."""
        return (self.x, self.y)

    def get_relative_bounding_box(self, min_size: float = 16.0) -> tuple[float, float, float, float]:
        """Calculate the relative bounding box (min_x, min_y, max_x, max_y) around the entity anchor.

        Args:
            min_size: Minimum width and height for the clickable region in pixels.

        Returns:
            Tuple of (min_x, min_y, max_x, max_y) relative to entity (x, y).
        """
        scale = getattr(self, "current_scale", self.scale)
        r = self.radius * scale
        h = r * 4.0
        min_x = -max(r, min_size / 2.0)
        max_x = max(r, min_size / 2.0)
        base_y = self.ground_offset + getattr(self, "render_y_offset", 0.0)
        min_y = base_y
        max_y = base_y + max(h, min_size)
        return (min_x, min_y, max_x, max_y)

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the entity's ground pivot point for sorting."""
        return int(self.y + self.ground_offset)

    def set_position(self, x: float, y: float) -> None:
        """Set position directly."""
        self.x = x
        self.y = y


class MovingEntity(Entity):
    """Abstract base class for entities that move along waypoints with animated textures."""

    def __init__(
        self,
        x: float,
        y: float,
        speed: float = 100.0,
        scale: float = 1.5,
        radius: float = 16.0,
        ground_offset: float = -10.0,
        animator: SpriteSheetAnimator | None = None,
        draw_shadow: bool = True,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
    ) -> None:
        super().__init__(x=x, y=y, scale=scale, radius=radius, ground_offset=ground_offset)
        self.speed: float = speed
        self.animator: SpriteSheetAnimator | None = animator
        self.movement_controller: MovementController = StaticMovementController()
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

    def get_relative_bounding_box(self, min_size: float = 16.0) -> tuple[float, float, float, float]:
        """Calculate the snug relative bounding box taking perspective/dynamic scale into account."""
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
    def waypoints(self, value: list[Point]) -> None:
        """Set waypoints on the active movement controller."""
        self.movement_controller.waypoints = value

    @property
    def current_direction(self) -> str:
        """Get cardinal direction string derived from facing angle."""
        angle_deg = math.degrees(self.facing_angle) % 360
        if 45 <= angle_deg < 135:
            return "up"
        elif 135 <= angle_deg < 225:
            return "left"
        elif 225 <= angle_deg < 315:
            return "down"
        else:
            return "right"

    @current_direction.setter
    def current_direction(self, direction: str) -> None:
        """Set cardinal direction string directly."""
        angles = {
            "right": 0.0,
            "up": math.pi / 2,
            "left": math.pi,
            "down": -math.pi / 2,
        }
        if direction in angles:
            self.facing_angle = angles[direction]

    @property
    def is_moving(self) -> bool:
        """Check if entity is currently moving."""
        return self.movement_controller.is_moving and not self.paused

    def set_position(self, x: float, y: float) -> None:
        """Set position directly and clear active movement."""
        super().set_position(x, y)
        self.waypoints.clear()

    def update(self, delta_time: float) -> None:
        """Update entity position and advance animation clock."""
        self.movement_controller.update(delta_time, self)

    def on_destination_reached(self) -> None:
        """Hook called when final waypoint is reached."""
        pass


class PlayerCharacterEntity(MovingEntity):
    """Represents the player avatar in the Point & Click scene."""

    def __init__(
        self,
        x: float = 200.0,
        y: float = 150.0,
        speed: float = 160.0,
        radius: float = 16.0,
        scale: float = 1.5,
        animator: SpriteSheetAnimator | None = None,
        ground_offset: float = -10.0,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
    ) -> None:
        super().__init__(
            x=x,
            y=y,
            speed=speed,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
            animator=animator,
            render_y_offset=render_y_offset,
            perspective_scaling=perspective_scaling,
        )
        self.movement_controller = DestinationMovementController()

    @property
    def on_arrival(self) -> Callable[[], None] | None:
        """Get the on_arrival callback from the destination controller."""
        if isinstance(self.movement_controller, DestinationMovementController):
            ctrl: DestinationMovementController = self.movement_controller
            return ctrl.on_arrival
        return None

    @on_arrival.setter
    def on_arrival(self, value: Callable[[], None] | None) -> None:
        """Set the on_arrival callback on the destination controller."""
        if isinstance(self.movement_controller, DestinationMovementController):
            ctrl: DestinationMovementController = self.movement_controller
            ctrl.on_arrival = value

    def set_position(self, x: float, y: float) -> None:
        super().set_position(x, y)
        self.on_arrival = None

    def set_destination(
        self,
        target: Point,
        walkbox: Polygon | None = None,
        on_arrival: Callable[[], None] | None = None,
    ) -> None:
        if isinstance(self.movement_controller, DestinationMovementController):
            ctrl: DestinationMovementController = self.movement_controller
            ctrl.set_destination(self, target, walkbox, on_arrival)
        else:
            logger.warning(
                "set_destination called on PlayerCharacterEntity with non-destination controller: %s",
                type(self.movement_controller),
            )


class DynamicSceneryEntity(MovingEntity):
    """Dynamic Scenery Entity (NPC, creature, or animated prop) that patrols along a predefined list of waypoints."""

    def __init__(
        self,
        x: float,
        y: float,
        patrol_path: list[Point],
        patrol_mode: Literal["pingpong", "loop"] = "pingpong",
        speed: float = 100.0,
        scale: float = 1.5,
        radius: float = 16.0,
        ground_offset: float = -10.0,
        animator: SpriteSheetAnimator | None = None,
        draw_shadow: bool = True,
        render_y_offset: float = 0.0,
        perspective_scaling: Any = None,
    ) -> None:
        super().__init__(
            x=x,
            y=y,
            speed=speed,
            scale=scale,
            radius=radius,
            ground_offset=ground_offset,
            animator=animator,
            draw_shadow=draw_shadow,
            render_y_offset=render_y_offset,
            perspective_scaling=perspective_scaling,
        )
        self.movement_controller = PatrolMovementController(patrol_path, patrol_mode)

    @property
    def patrol_path(self) -> list[Point]:
        """Expose patrol path from the active patrol controller."""
        if isinstance(self.movement_controller, PatrolMovementController):
            ctrl: PatrolMovementController = self.movement_controller
            return ctrl.patrol_path
        return []

    @patrol_path.setter
    def patrol_path(self, value: list[Point]) -> None:
        """Set patrol path on the active patrol controller."""
        if isinstance(self.movement_controller, PatrolMovementController):
            ctrl: PatrolMovementController = self.movement_controller
            ctrl.patrol_path = value

    @property
    def patrol_mode(self) -> str:
        """Expose patrol mode from the active patrol controller."""
        if isinstance(self.movement_controller, PatrolMovementController):
            ctrl: PatrolMovementController = self.movement_controller
            return ctrl.patrol_mode
        return "pingpong"

    @patrol_mode.setter
    def patrol_mode(self, value: Literal["pingpong", "loop"]) -> None:
        """Set patrol mode on the active patrol controller."""
        if isinstance(self.movement_controller, PatrolMovementController):
            ctrl: PatrolMovementController = self.movement_controller
            ctrl.patrol_mode = value
