"""CameraController — Presentation layer controller for smooth 2D camera tracking and boundary clamping."""

from typing import Any


class CameraController:
    """Calculates smooth camera center tracking and clamps viewports strictly within scene world bounds."""

    def __init__(
        self,
        viewport_width: float,
        viewport_height: float,
        world_width: float,
        world_height: float,
        lerp_speed: float = 5.0,
        deadzone_width: float = 0.0,
        deadzone_height: float = 0.0,
        pixel_snap: bool = True,
    ) -> None:
        """Initialize CameraController.

        Args:
            viewport_width: Width of the camera viewport in virtual pixels.
            viewport_height: Height of the camera viewport in virtual pixels.
            world_width: Total width of the world scene in virtual pixels.
            world_height: Total height of the world scene in virtual pixels.
            lerp_speed: Smoothing speed multiplier (> 0; higher = faster tracking).
            deadzone_width: Horizontal deadzone width around the center where target movement doesn't scroll camera.
            deadzone_height: Vertical deadzone height around the center.
            pixel_snap: If True, snap returned positions to whole integers to prevent pixel jitter.
        """
        self.viewport_width = float(viewport_width)
        self.viewport_height = float(viewport_height)
        self.world_width = float(world_width)
        self.world_height = float(world_height)
        self.lerp_speed = float(lerp_speed)
        self.deadzone_width = float(deadzone_width)
        self.deadzone_height = float(deadzone_height)
        self.pixel_snap = bool(pixel_snap)

        self._target: Any | tuple[float, float] | None = None

        # Position represents the center of the camera in world coordinates
        self._pos_x: float = self.viewport_width / 2.0
        self._pos_y: float = self.viewport_height / 2.0
        self._clamp_position()

    def set_bounds(self, world_width: float, world_height: float) -> None:
        """Update world boundary dimensions and re-clamp current camera position.

        Args:
            world_width: Total width of the world scene.
            world_height: Total height of the world scene.
        """
        self.world_width = float(world_width)
        self.world_height = float(world_height)
        self._clamp_position()

    def set_target(self, target: Any | tuple[float, float] | None) -> None:
        """Set a target entity (having .x, .y attributes) or static (x, y) coordinate tuple to track.

        Args:
            target: Entity, (x, y) tuple, or None to clear target.
        """
        self._target = target

    def snap_to(self, x: float, y: float) -> None:
        """Immediately reposition camera center to given coordinate without smoothing.

        Args:
            x: Target center X coordinate.
            y: Target center Y coordinate.
        """
        self._pos_x = float(x)
        self._pos_y = float(y)
        self._clamp_position()

    def update(self, dt: float) -> None:
        """Advance camera smoothing towards target.

        Args:
            dt: Delta time in seconds since last frame.
        """
        if self._target is None or dt <= 0.0:
            return

        target_x, target_y = self._resolve_target_pos()

        # Compute desired camera center considering deadzone
        desired_x = self._pos_x
        desired_y = self._pos_y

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

        # Frame-rate independent exponential smoothing
        import math

        blend = 1.0 - math.exp(-self.lerp_speed * dt) if self.lerp_speed > 0.0 else 1.0
        self._pos_x += (desired_x - self._pos_x) * blend
        self._pos_y += (desired_y - self._pos_y) * blend

        self._clamp_position()

    def get_position(self) -> tuple[float, float]:
        """Return the current camera center coordinate in world space.

        Returns:
            Tuple of (center_x, center_y).
        """
        if self.pixel_snap:
            return (round(self._pos_x), round(self._pos_y))
        return (self._pos_x, self._pos_y)

    def get_view_offset(self) -> tuple[float, float]:
        """Return the offset between virtual design base (0, 0) and the world bottom-left corner visible in camera.

        Returns:
            Tuple of (offset_x, offset_y) = (cam_x - vw/2, cam_y - vh/2).
        """
        cx, cy = self.get_position()
        return (cx - (self.viewport_width / 2.0), cy - (self.viewport_height / 2.0))

    def _resolve_target_pos(self) -> tuple[float, float]:
        """Extract (x, y) coordinates from the current target."""
        if isinstance(self._target, (tuple, list)) and len(self._target) >= 2:
            return (float(self._target[0]), float(self._target[1]))
        if self._target is not None:
            target_x = getattr(self._target, "x", None)
            target_y = getattr(self._target, "y", None)
            if target_x is not None and target_y is not None:
                return (float(target_x), float(target_y))
        return (self._pos_x, self._pos_y)

    def _clamp_position(self) -> None:
        """Clamp camera center strictly within boundaries."""
        half_w = self.viewport_width / 2.0
        half_h = self.viewport_height / 2.0

        if self.world_width <= self.viewport_width:
            self._pos_x = self.world_width / 2.0
        else:
            min_x = half_w
            max_x = self.world_width - half_w
            self._pos_x = max(min_x, min(max_x, self._pos_x))

        if self.world_height <= self.viewport_height:
            self._pos_y = self.world_height / 2.0
        else:
            min_y = half_h
            max_y = self.world_height - half_h
            self._pos_y = max(min_y, min(max_y, self._pos_y))
