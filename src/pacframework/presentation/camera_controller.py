"""CameraController — Presentation layer controller for smooth 2D camera tracking and boundary clamping."""

from typing import Any, Protocol, runtime_checkable

from pacframework.core.navigation.geometry import Dimension, Point


@runtime_checkable
class PositionalTarget(Protocol):
    """Protocol for targets that can be tracked by CameraController."""

    x: float
    y: float


@runtime_checkable
class CameraControllerProtocol(Protocol):
    """Protocol representing a camera controller capable of providing current position."""

    def get_position(self) -> Point:
        """Get the current camera center position in world coordinates.

        Returns:
            Current camera center as a Point in world space.
        """
        ...


class CameraController:
    """Calculates smooth camera center tracking and clamps viewports strictly within scene world bounds."""

    def __init__(
        self,
        *,
        viewport_size: Dimension,
        world_size: Dimension,
        lerp_speed: float = 5.0,
        deadzone: Dimension | None = None,
        pixel_snap: bool = True,
    ) -> None:
        """Initialize CameraController.

        Args:
            viewport_size: Dimension (width, height) of the camera viewport in virtual pixels.
            world_size: Dimension (width, height) of the world scene in virtual pixels.
            lerp_speed: Smoothing speed multiplier (> 0; higher = faster tracking).
            deadzone: Dimension (width, height) deadzone around center where target movement doesn't scroll camera.
            pixel_snap: If True, snap returned positions to whole integers to prevent pixel jitter.
        """
        dz = deadzone or Dimension(width=0.0, height=0.0)
        self.viewport_width = float(viewport_size.width)
        self.viewport_height = float(viewport_size.height)
        self.world_width = float(world_size.width)
        self.world_height = float(world_size.height)
        self.lerp_speed = float(lerp_speed)
        self.deadzone_width = float(dz.width)
        self.deadzone_height = float(dz.height)
        self.pixel_snap = bool(pixel_snap)

        self._target: Any | Point | None = None

        # Zoom state tracking
        self._zoom: float = 1.0
        self._target_zoom: float = 1.0
        self._zoom_speed: float = 3.0
        self._zoom_start: float = 1.0
        self._zoom_duration: float = 0.0
        self._zoom_elapsed: float = 0.0

        # Position represents the center of the camera in world coordinates
        self._pos_x: float = self.viewport_width / 2.0
        self._pos_y: float = self.viewport_height / 2.0
        self._clamp_position()

    def set_zoom(self, *, zoom: float) -> None:
        """Immediately set camera zoom factor without interpolation.

        Args:
            zoom: Zoom factor (> 0; 1.0 = normal, >1.0 = close-up, <1.0 = wide).
        """
        self._zoom = max(0.1, float(zoom))
        self._target_zoom = self._zoom
        self._zoom_duration = 0.0
        self._zoom_elapsed = 0.0
        self._clamp_position()

    def zoom_to(self, *, target_zoom: float, duration: float = 0.0, speed: float = 3.0) -> None:
        """Smoothly interpolate camera zoom towards target_zoom.

        Args:
            target_zoom: Target zoom factor (> 0).
            duration: Optional fixed duration in seconds. If 0.0, uses exponential smoothing with speed.
            speed: Smoothing speed multiplier when duration is 0.0.
        """
        self._target_zoom = max(0.1, float(target_zoom))
        if duration > 0.0:
            self._zoom_duration = float(duration)
            self._zoom_elapsed = 0.0
            self._zoom_start = self._zoom
        else:
            self._zoom_duration = 0.0
            self._zoom_speed = float(speed)

    def reset_zoom(self, *, duration: float = 0.0) -> None:
        """Reset camera zoom back to default 1.0 factor.

        Args:
            duration: Optional interpolation duration in seconds.
        """
        self.zoom_to(target_zoom=1.0, duration=duration)

    def get_zoom(self) -> float:
        """Return current camera zoom multiplier.

        Returns:
            Current zoom factor.
        """
        return self._zoom

    def set_bounds(self, *, world_size: Dimension) -> None:
        """Update world boundary dimensions and re-clamp current camera position.

        Args:
            world_size: Dimension representing total dimension of the world scene.
        """
        self.world_width = float(world_size.width)
        self.world_height = float(world_size.height)
        self._clamp_position()

    def set_target(self, *, target: Any | Point | None) -> None:
        """Set a target entity (having .x, .y or .position attributes) or static Point to track.

        Args:
            target: Entity, Point, or None to clear target.
        """
        self._target = target

    def snap_to(self, *, position: Point) -> None:
        """Immediately reposition camera center to given coordinate without smoothing.

        Args:
            position: Target center Point coordinate.
        """
        self._pos_x = float(position.x)
        self._pos_y = float(position.y)
        self._clamp_position()

    def _update_zoom_interpolation(self, *, dt: float) -> None:
        import math

        if self._zoom == self._target_zoom:
            return

        if self._zoom_duration > 0.0:
            self._zoom_elapsed += dt
            t = min(1.0, self._zoom_elapsed / self._zoom_duration)
            ease = t * t * (3.0 - 2.0 * t)
            self._zoom = self._zoom_start + (self._target_zoom - self._zoom_start) * ease
            if t >= 1.0:
                self._zoom = self._target_zoom
                self._zoom_duration = 0.0
        else:
            blend_zoom = 1.0 - math.exp(-self._zoom_speed * dt) if self._zoom_speed > 0.0 else 1.0
            self._zoom += (self._target_zoom - self._zoom) * blend_zoom
            if abs(self._zoom - self._target_zoom) < 0.001:
                self._zoom = self._target_zoom

    def _calculate_deadzone_desired(self, *, target_pos: tuple[float, float]) -> tuple[float, float]:
        target_x, target_y = target_pos
        desired_x, desired_y = self._pos_x, self._pos_y

        half_dz_w = self.deadzone_width / 2.0
        if half_dz_w > 0.0:
            if target_x > self._pos_x + half_dz_w:
                desired_x = target_x - half_dz_w
            elif target_x < self._pos_x - half_dz_w:
                desired_x = target_x + half_dz_w
        else:
            desired_x = target_x

        half_dz_h = self.deadzone_height / 2.0
        if half_dz_h > 0.0:
            if target_y > self._pos_y + half_dz_h:
                desired_y = target_y - half_dz_h
            elif target_y < self._pos_y - half_dz_h:
                desired_y = target_y + half_dz_h
        else:
            desired_y = target_y

        return desired_x, desired_y

    def _update_position_tracking(self, *, dt: float) -> None:
        import math

        if self._target is None:
            return

        target_pos = self._resolve_target_pos()
        desired_x, desired_y = self._calculate_deadzone_desired(target_pos=target_pos)

        blend_pos = 1.0 - math.exp(-self.lerp_speed * dt) if self.lerp_speed > 0.0 else 1.0
        self._pos_x += (desired_x - self._pos_x) * blend_pos
        self._pos_y += (desired_y - self._pos_y) * blend_pos

    def update(self, *, dt: float) -> None:
        """Advance camera smoothing towards target position and zoom level.

        Args:
            dt: Delta time in seconds since last frame.
        """
        if dt <= 0.0:
            return

        self._update_zoom_interpolation(dt=dt)
        self._update_position_tracking(dt=dt)
        self._clamp_position()

    def get_position(self) -> Point:
        """Return the current camera center coordinate in world space as a Point.

        Returns:
            Point representing (center_x, center_y).
        """
        if self.pixel_snap:
            return Point(x=round(self._pos_x), y=round(self._pos_y))
        return Point(x=self._pos_x, y=self._pos_y)

    def get_view_offset(self) -> Point:
        """Return the offset between virtual design base (0, 0) and the world bottom-left corner visible in camera.

        Returns:
            Point representing (offset_x, offset_y).
        """
        c = self.get_position()
        return Point(x=c.x - (self.viewport_width / 2.0), y=c.y - (self.viewport_height / 2.0))

    def _resolve_target_pos(self) -> tuple[float, float]:
        """Extract (x, y) coordinates from the current target."""
        if isinstance(self._target, (tuple, list)) and len(self._target) >= 2:
            return (float(self._target[0]), float(self._target[1]))
        if isinstance(self._target, (Point, PositionalTarget)):
            return (float(self._target.x), float(self._target.y))
        return (self._pos_x, self._pos_y)

    def _clamp_position(self) -> None:
        """Clamp camera center strictly within boundaries based on current zoom factor."""
        zoom = max(0.1, self._zoom)
        visible_w = self.viewport_width / zoom
        visible_h = self.viewport_height / zoom

        half_w = visible_w / 2.0
        half_h = visible_h / 2.0

        if self.world_width <= visible_w:
            self._pos_x = self.world_width / 2.0
        else:
            min_x = half_w
            max_x = self.world_width - half_w
            self._pos_x = max(min_x, min(max_x, self._pos_x))

        if self.world_height <= visible_h:
            self._pos_y = self.world_height / 2.0
        else:
            min_y = half_h
            max_y = self.world_height - half_h
            self._pos_y = max(min_y, min(max_y, self._pos_y))
