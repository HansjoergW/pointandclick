"""Movement trajectory guide strategies for GuidePane rendering."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig


class StationaryTrajectoryGuide:
    """Fallback movement trajectory guide for stationary or unregistered movement configurations."""

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders stationary guide (no-op as pivot is handled by DrawableElement)."""
        del painter

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Renders stationary edit handles (no-op)."""
        del painter

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Stationary guide does not consume trajectory press events."""
        del event
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Stationary guide does not consume trajectory move events."""
        del event
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Stationary guide does not consume trajectory release events."""
        del event
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Stationary guide does not consume nudge events."""
        del dx, dy
        return False


class PatrolTrajectoryGuide:
    """Renders non-interactive patrol trajectory paths and circular waypoint ghost markers."""

    def __init__(
        self,
        *,
        config: PatrolMovementConfig,
        scene_height: float,
    ) -> None:
        """Initialize PatrolTrajectoryGuide.

        Args:
            config: PatrolMovementConfig containing waypoints.
            scene_height: Scene height for inverted-Y coordinate translation.
        """
        self._config: PatrolMovementConfig = config
        self._scene_height: float = scene_height

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders non-interactive movement trajectory path with circular waypoint ghost markers."""
        waypoints = self._config.waypoints
        if not waypoints:
            return

        qt_points = [QPointF(float(wp.x), self._scene_height - float(wp.y)) for wp in waypoints]

        # Draw path connecting waypoints (dashed cyan/teal line)
        path_pen = QPen(QColor(80, 200, 220, 200), 1.5, Qt.PenStyle.DashLine)
        path_pen.setCosmetic(True)
        painter.setPen(path_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        path = QPainterPath()
        path.moveTo(qt_points[0])
        for pt in qt_points[1:]:
            path.lineTo(pt)
        if self._config.mode == "loop" and len(qt_points) > 2:
            path.lineTo(qt_points[0])
        painter.drawPath(path)

        # Draw circular waypoint ghost markers
        wp_pen = QPen(QColor(80, 200, 220, 220), 1.0, Qt.PenStyle.SolidLine)
        wp_pen.setCosmetic(True)
        wp_brush = QBrush(QColor(80, 200, 220, 160))
        painter.setPen(wp_pen)
        painter.setBrush(wp_brush)
        for pt in qt_points:
            painter.drawEllipse(pt, 3.0, 3.0)

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Interactive handles are handled in Phase 4 EditorPane."""

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Non-interactive guide unconditionally returns False."""
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Non-interactive guide unconditionally returns False."""
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Non-interactive guide unconditionally returns False."""
        return False


class EllipseTrajectoryGuide:
    """Renders ground anchor crosshair, flight altitude orbital ellipse, and connecting vertical stem."""

    def __init__(
        self,
        *,
        config: EllipseMovementConfig,
        scene_height: float,
        render_y_offset: float = 0.0,
    ) -> None:
        """Initialize EllipseTrajectoryGuide.

        Args:
            config: EllipseMovementConfig containing center and radii.
            scene_height: Scene height for inverted-Y coordinate translation.
            render_y_offset: Visual altitude offset applied to the flight ellipse.
        """
        self._config: EllipseMovementConfig = config
        self._scene_height: float = scene_height
        self._render_y_offset: float = render_y_offset

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders ground anchor crosshair, flight altitude ellipse, and vertical stem."""
        center_x = float(self._config.center.x)
        ground_center_y = self._scene_height - float(self._config.center.y)
        flight_center_y = ground_center_y - self._render_y_offset

        # 1. Ground anchor crosshair at (center.x, ground_y)
        anchor_pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.SolidLine)
        anchor_pen.setCosmetic(True)
        painter.setPen(anchor_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        size = 6.0
        painter.drawLine(QPointF(center_x - size, ground_center_y), QPointF(center_x + size, ground_center_y))
        painter.drawLine(QPointF(center_x, ground_center_y - size), QPointF(center_x, ground_center_y + size))

        # 2. Subtle vertical connecting stem from ground anchor to flight altitude center
        if abs(self._render_y_offset) > 0.1:
            stem_pen = QPen(QColor(160, 180, 240, 160), 1.0, Qt.PenStyle.DotLine)
            stem_pen.setCosmetic(True)
            painter.setPen(stem_pen)
            painter.drawLine(QPointF(center_x, ground_center_y), QPointF(center_x, flight_center_y))

        # 3. Orbital ellipse at flight altitude
        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)
        ellipse_rect = QRectF(center_x - rx, flight_center_y - ry, 2 * rx, 2 * ry)

        ellipse_pen = QPen(QColor(120, 170, 255, 210), 1.5, Qt.PenStyle.DashLine)
        ellipse_pen.setCosmetic(True)
        painter.setPen(ellipse_pen)
        painter.setBrush(QBrush(QColor(120, 170, 255, 20)))
        painter.drawEllipse(ellipse_rect)

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Interactive handles are handled in Phase 4 EditorPane."""

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Non-interactive guide unconditionally returns False."""
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Non-interactive guide unconditionally returns False."""
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Non-interactive guide unconditionally returns False."""
        return False
