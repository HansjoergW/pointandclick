"""Viewport camera managing 2D pan, zoom, and coordinate projections for scene authoring."""

from pacframework.core.navigation.geometry import Dimension, Point


class EditorCamera:
    """Manages 2D viewport pan, zoom scaling, and world <-> screen coordinate projections.

    Coordinates:
    - Screen coordinates: Arcade window pixel space (0, 0 is bottom-left, width, height top-right).
    - World coordinates: Scene coordinate space (0, 0 is scene origin at bottom-left of background).
    """

    def __init__(
        self,
        *,
        viewport_width: float = 1280.0,
        viewport_height: float = 720.0,
        min_zoom: float = 0.25,
        max_zoom: float = 4.0,
    ) -> None:
        """Initialize EditorCamera with viewport dimensions and zoom constraints.

        Args:
            viewport_width: Width of the editing canvas/window in pixels.
            viewport_height: Height of the editing canvas/window in pixels.
            min_zoom: Minimum zoom scale factor.
            max_zoom: Maximum zoom scale factor.
        """
        self._viewport_width = float(viewport_width)
        self._viewport_height = float(viewport_height)
        self._min_zoom = float(min_zoom)
        self._max_zoom = float(max_zoom)

        # Pan offset in screen pixels (how much the world origin is shifted on screen)
        self._pan_x: float = 0.0
        self._pan_y: float = 0.0
        self._zoom: float = 1.0

    @property
    def pan_x(self) -> float:
        """Horizontal pan offset."""
        return self._pan_x

    @property
    def pan_y(self) -> float:
        """Vertical pan offset."""
        return self._pan_y

    @property
    def zoom(self) -> float:
        """Current zoom scale multiplier."""
        return self._zoom

    @property
    def viewport_width(self) -> float:
        """Viewport width in pixels."""
        return self._viewport_width

    @property
    def viewport_height(self) -> float:
        """Viewport height in pixels."""
        return self._viewport_height

    def set_viewport_size(self, *, size: Dimension) -> None:
        """Update viewport dimensions on window resize.

        Args:
            size: Dimension containing width and height in pixels.
        """
        self._viewport_width = max(1.0, float(size.width))
        self._viewport_height = max(1.0, float(size.height))

    def pan_by(self, *, dx: float, dy: float) -> None:
        """Translate the viewport by screen delta (dx, dy).

        Args:
            dx: Horizontal delta in screen pixels.
            dy: Vertical delta in screen pixels.
        """
        self._pan_x += float(dx)
        self._pan_y += float(dy)

    def set_pan(self, *, pan: Point) -> None:
        """Explicitly set the viewport pan translation.

        Args:
            pan: Point representing (x, y) screen offset.
        """
        self._pan_x = float(pan.x)
        self._pan_y = float(pan.y)

    def zoom_at(self, *, factor: float, screen_x: float, screen_y: float) -> None:
        """Zoom in or out centered at a specific screen coordinate (cursor position).

        Args:
            factor: Multiplier for zoom (e.g. 1.1 to zoom in, 0.9 to zoom out).
            screen_x: Pivot point horizontal coordinate on screen.
            screen_y: Pivot point vertical coordinate on screen.
        """
        old_zoom = self._zoom
        new_zoom = max(self._min_zoom, min(self._max_zoom, old_zoom * float(factor)))
        if new_zoom == old_zoom:
            return

        # Maintain world coordinate under cursor stable:
        # screen = world * zoom + pan => world = (screen - pan) / zoom
        # (screen - new_pan) / new_zoom = (screen - old_pan) / old_zoom
        # new_pan = screen - (screen - old_pan) * (new_zoom / old_zoom)
        ratio = new_zoom / old_zoom
        self._pan_x = float(screen_x) - (float(screen_x) - self._pan_x) * ratio
        self._pan_y = float(screen_y) - (float(screen_y) - self._pan_y) * ratio
        self._zoom = new_zoom

    def reset_view(self) -> None:
        """Reset pan and zoom back to default 1.0x centered or origin."""
        self._pan_x = 0.0
        self._pan_y = 0.0
        self._zoom = 1.0

    def screen_to_world(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert screen pixel coordinates to scene world coordinates.

        Args:
            screen_x: Horizontal screen coordinate.
            screen_y: Vertical screen coordinate.

        Returns:
            Tuple of (world_x, world_y).
        """
        world_x = (float(screen_x) - self._pan_x) / self._zoom
        world_y = (float(screen_y) - self._pan_y) / self._zoom
        return world_x, world_y

    def world_to_screen(self, *, world_x: float, world_y: float) -> tuple[float, float]:
        """Convert scene world coordinates to screen pixel coordinates.

        Args:
            world_x: Horizontal scene coordinate.
            world_y: Vertical scene coordinate.

        Returns:
            Tuple of (screen_x, screen_y).
        """
        screen_x = float(world_x) * self._zoom + self._pan_x
        screen_y = float(world_y) * self._zoom + self._pan_y
        return screen_x, screen_y
