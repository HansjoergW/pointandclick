import math
import random
from typing import Literal

from pydantic import Field

from pacframework.core.navigation.controllers.base import BaseMovementConfig, MovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.registries.movement import movement_registry


class EllipseMovementConfig(BaseMovementConfig):
    """Configuration for elliptical movement pattern."""

    movement_type: Literal["ellipse"] = Field(default="ellipse", alias="type")
    center: PixelPoint = Field(description="Center coordinate of the ellipse in virtual pixels.")
    radius_x: int = Field(description="Radius along the X axis in virtual pixels.")
    radius_y: int = Field(description="Radius along the Y axis in virtual pixels.")
    render_y_offset: int = Field(default=0, description="Visual render offset added to drawing Y coordinate in pixels.")
    render_y_offset_random: int = Field(
        default=0, ge=0, description="Maximum vertical random variation band in pixels."
    )
    y_random_max: int = Field(default=0, ge=0, description="Deprecated alias for render_y_offset_random.")

    def get_initial_spawn_position(self) -> Point:
        """Resolve initial spawn coordinates on the right vertex of the ellipse.

        Returns:
            Initial spawn Point coordinates calculated from center and radius_x.
        """
        return Point(x=float(self.center.x + self.radius_x), y=float(self.center.y))

    @property
    def effective_random_max(self) -> int:
        """Return render_y_offset_random if set, otherwise fallback to y_random_max."""
        return self.render_y_offset_random if self.render_y_offset_random > 0 else self.y_random_max


@movement_registry.register(type_name="ellipse", config_model=EllipseMovementConfig)
class EllipseMovementController(MovementController):
    """Moves the entity along an elliptical orbit path with optional stochastic vertical drift."""

    config_model = EllipseMovementConfig

    def __init__(
        self,
        *,
        center: Point,
        radius_x: float,
        radius_y: float,
        render_y_offset: float = 0.0,
        render_y_offset_random: float = 0.0,
    ) -> None:
        self.center: Point = center
        self.radius_x: float = radius_x
        self.radius_y: float = radius_y
        self.base_render_y_offset: float = float(render_y_offset)
        self.render_y_offset_random: float = max(0.0, float(render_y_offset_random))
        self.theta: float = 0.0

        # Stochastic drift state
        self._current_y_offset: float = 0.0
        self._current_drift_dir: int = 0  # +1: up, -1: down, 0: neutral
        self._drift_persistence_steps: int = 0
        self._drift_timer: float = 0.0

    @classmethod
    def create_component(
        cls,
        *,
        config: EllipseMovementConfig,
        render_y_offset: float | None = None,
        **kwargs: object,
    ) -> "EllipseMovementController":
        """Factory method to instantiate controller from config.

        Args:
            config: Ellipse movement configuration model.
            render_y_offset: Optional base render Y offset.
            **kwargs: Additional keyword arguments.

        Returns:
            The instantiated EllipseMovementController.
        """
        effective_offset = float(config.render_y_offset) if render_y_offset is None else render_y_offset
        return cls(
            center=config.center.to_point(),
            radius_x=float(config.radius_x),
            radius_y=float(config.radius_y),
            render_y_offset=effective_offset,
            render_y_offset_random=float(config.effective_random_max),
        )

    @property
    def waypoints(self) -> list[Point]:
        return []

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._waypoints = list(value)

    @property
    def is_moving(self) -> bool:
        return True

    def _step_stochastic_drift(self) -> None:
        """Evaluate next drift direction based on current offset, boundaries, and directional inertia."""
        if self.render_y_offset_random <= 0.0:
            self._current_y_offset = 0.0
            return

        # Normalized position in [-1.0, 1.0]
        norm_pos = self._current_y_offset / self.render_y_offset_random if self.render_y_offset_random > 0 else 0.0

        # Boundary checks
        if norm_pos >= 1.0:
            self._current_drift_dir = -1 if random.random() < 0.7 else 0
            self._drift_persistence_steps = 1
            return
        elif norm_pos <= -1.0:
            self._current_drift_dir = 1 if random.random() < 0.7 else 0
            self._drift_persistence_steps = 1
            return

        p_up_base = 0.4 * (1.0 - norm_pos)
        p_down_base = 0.4 * (1.0 + norm_pos)
        p_neutral_base = 0.2

        inertia_bonus = max(0.0, 0.4 - self._drift_persistence_steps * 0.08)

        if self._current_drift_dir == 1:
            p_up = p_up_base + inertia_bonus
            p_down = p_down_base
            p_neutral = p_neutral_base
        elif self._current_drift_dir == -1:
            p_up = p_up_base
            p_down = p_down_base + inertia_bonus
            p_neutral = p_neutral_base
        else:
            p_up = p_up_base
            p_down = p_down_base
            p_neutral = p_neutral_base

        total_p = p_up + p_down + p_neutral
        p_up /= total_p
        p_down /= total_p

        roll = random.random()
        if roll < p_up:
            new_dir = 1
        elif roll < p_up + p_down:
            new_dir = -1
        else:
            new_dir = 0

        if new_dir == self._current_drift_dir and new_dir != 0:
            self._drift_persistence_steps += 1
        else:
            self._current_drift_dir = new_dir
            self._drift_persistence_steps = 1

    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        """Advance entity orbital position and stochastic drift along the ellipse.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
            entity: The controlled NavigableEntity instance.
        """
        if entity.paused:
            return

        entity.anim_time += delta_time

        denom = math.sqrt((self.radius_x * math.sin(self.theta)) ** 2 + (self.radius_y * math.cos(self.theta)) ** 2)
        scale_ratio = entity.current_scale / entity.scale
        d_theta = (entity.speed * scale_ratio * delta_time) / denom if denom > 0 else 0.0

        self.theta = (self.theta + d_theta) % (2 * math.pi)

        if self.render_y_offset_random > 0.0:
            self._drift_timer += delta_time
            if self._drift_timer >= 0.1:
                self._step_stochastic_drift()
                self._drift_timer = 0.0

            drift_speed = self.render_y_offset_random * 1.5
            self._current_y_offset += self._current_drift_dir * drift_speed * delta_time
            self._current_y_offset = max(
                -self.render_y_offset_random, min(self.render_y_offset_random, self._current_y_offset)
            )
        else:
            self._current_y_offset = 0.0

        entity.x = float(self.center.x) + self.radius_x * math.cos(self.theta)
        entity.y = float(self.center.y) + self.radius_y * math.sin(self.theta)
        entity.render_y_offset = self.base_render_y_offset + self._current_y_offset

        vx = -self.radius_x * math.sin(self.theta)
        vy = self.radius_y * math.cos(self.theta)
        entity.facing_angle = math.atan2(vy, vx)
