"""Interactive editing gizmos for movement trajectories (Patrol and Ellipse)."""

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen

from pacdesigner.canvaspane.ellipse_movement_gizmo import EllipseMovementGizmo
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import _get_coord
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext

__all__ = ["EllipseMovementGizmo", "PatrolMovementGizmo", "StationaryTrajectoryGuide"]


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

    def set_zoom(self, *, zoom: float) -> None:
        """Stationary guide ignores viewport zoom."""
        del zoom

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Stationary guide does not consume trajectory release events."""
        del event
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Stationary guide does not consume nudge events."""
        del dx, dy
        return False


class PatrolMovementGizmo:
    """Renders patrol guide lines and interactive waypoint handles with multi-select and drag."""

    def __init__(
        self,
        *,
        config: PatrolMovementConfig,
        scene_height: float,
        drawing_id: str = "",
        context: "DocumentContext | None" = None,
    ) -> None:
        self._config: PatrolMovementConfig = config
        self._scene_height: float = scene_height
        self._drawing_id: str = drawing_id
        self._context: DocumentContext | None = context
        self._selected_indices: set[int] = set()
        self._is_dragging: bool = False
        self._drag_start_pos: QPointF = QPointF()
        self._initial_coords: dict[int, QPointF] = {}

    @property
    def selected_indices(self) -> set[int]:
        """Returns the set of currently selected waypoint indices."""
        return set(self._selected_indices)

    def restore_selected_indices(self, *, indices: set[int]) -> None:
        """Restores selected waypoint indices."""
        valid_indices = {i for i in indices if 0 <= i < len(self._config.waypoints)}
        self._selected_indices = valid_indices

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders passive trajectory line and waypoint ghost markers."""
        waypoints = self._config.waypoints
        if not waypoints:
            return

        qt_points = [QPointF(float(wp.x), self._scene_height - float(wp.y)) for wp in waypoints]
        path_pen = QPen(QColor(80, 200, 220, 200), 1.5, Qt.PenStyle.DashLine)
        path_pen.setCosmetic(True)
        painter.setPen(path_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        path = QPainterPath()
        path.moveTo(qt_points[0])
        for pt in qt_points[1:]:
            path.lineTo(pt)

        is_ping_pong = self._config.mode == "pingpong"
        if is_ping_pong and len(qt_points) > 1:
            painter.drawPath(path)
        elif not is_ping_pong and len(qt_points) > 2:
            path.closeSubpath()
            painter.drawPath(path)
        else:
            painter.drawPath(path)

        # Draw ghost waypoints
        for pt in qt_points:
            painter.setPen(QPen(QColor(80, 200, 220, 180), 1.0))
            painter.setBrush(QBrush(QColor(40, 80, 100, 160)))
            painter.drawEllipse(pt, 3.0, 3.0)

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Renders trajectory wireframe path and interactive draggable waypoint handles."""
        waypoints = self._config.waypoints
        if not waypoints:
            return

        qt_points = [QPointF(float(wp.x), self._scene_height - float(wp.y)) for wp in waypoints]

        # 1. Trajectory wireframe path connecting waypoints
        path_pen = QPen(QColor(80, 200, 220, 220), 1.5, Qt.PenStyle.DashLine)
        path_pen.setCosmetic(True)
        painter.setPen(path_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        path = QPainterPath()
        path.moveTo(qt_points[0])
        for pt in qt_points[1:]:
            path.lineTo(pt)

        is_ping_pong = self._config.mode == "pingpong"
        if not is_ping_pong and len(qt_points) > 2:
            path.closeSubpath()
        painter.drawPath(path)

        # 2. Interactive waypoint handles
        for idx, pt in enumerate(qt_points):
            is_selected = idx in self._selected_indices

            if is_selected:
                painter.setPen(QPen(QColor(255, 255, 255), 1.5))
                painter.setBrush(QBrush(QColor(255, 200, 50, 240)))
                size = 8.0
            else:
                painter.setPen(QPen(QColor(40, 40, 40), 1.0))
                painter.setBrush(QBrush(QColor(80, 200, 220, 220)))
                size = 6.0

            handle_rect = QRectF(pt.x() - size / 2, pt.y() - size / 2, size, size)
            painter.drawRect(handle_rect)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Hit tests waypoint handles for single/multi selection and starts drag."""
        pos = event.scene_pos
        px, py = _get_coord(pos=pos)
        tolerance = 8.0

        clicked_idx: int | None = None
        for idx, wp in enumerate(self._config.waypoints):
            wpt = QPointF(float(wp.x), self._scene_height - float(wp.y))
            if abs(px - wpt.x()) <= tolerance and abs(py - wpt.y()) <= tolerance:
                clicked_idx = idx
                break

        shift = bool(event.modifiers and (event.modifiers & Qt.KeyboardModifier.ShiftModifier))
        if clicked_idx is None:
            if not shift:
                self._selected_indices.clear()
            return False

        if shift:
            if clicked_idx in self._selected_indices:
                self._selected_indices.remove(clicked_idx)
            else:
                self._selected_indices.add(clicked_idx)
        else:
            if clicked_idx not in self._selected_indices:
                self._selected_indices = {clicked_idx}

        self._is_dragging = True
        self._drag_start_pos = QPointF(px, py)
        self._initial_coords = {
            idx: QPointF(
                float(self._config.waypoints[idx].x), self._scene_height - float(self._config.waypoints[idx].y)
            )
            for idx in self._selected_indices
        }
        return True

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Translates selected waypoints during drag."""
        if not self._is_dragging or not self._selected_indices:
            return False

        pos = event.scene_pos
        px, py = _get_coord(pos=pos)
        dx = px - self._drag_start_pos.x()
        dy = py - self._drag_start_pos.y()

        from pacframework.core.navigation.pixel_geometry import PixelPoint

        for idx in self._selected_indices:
            init_pt = self._initial_coords[idx]
            new_x = round(init_pt.x() + dx)
            new_y = round(init_pt.y() + dy)
            game_y = round(self._scene_height - new_y)
            self._config.waypoints[idx] = PixelPoint(x=new_x, y=game_y)

        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commits waypoint move to undo stack via ModifyPatrolWaypointsCommand."""
        if not self._is_dragging:
            return False

        self._is_dragging = False
        if self._context and self._drawing_id:
            from pacdesigner.commands.movement_commands import ModifyPatrolWaypointsCommand
            from pacframework.core.navigation.pixel_geometry import PixelPoint

            old_pts = [PixelPoint(x=wp.x, y=wp.y) for wp in self._config.waypoints]
            for idx in self._selected_indices:
                init_pt = self._initial_coords[idx]
                old_pts[idx] = PixelPoint(x=round(init_pt.x()), y=round(self._scene_height - init_pt.y()))

            new_pts = [PixelPoint(x=wp.x, y=wp.y) for wp in self._config.waypoints]
            cmd = ModifyPatrolWaypointsCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                old_waypoints=old_pts,
                new_waypoints=new_pts,
            )
            self._context.push_command(command=cmd)

        self._initial_coords.clear()
        return True

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom for zoom-invariant handle rendering."""
        self._zoom = max(0.01, float(zoom))

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges selected waypoints by delta with atomic command commit."""
        if not self._selected_indices or not self._context or not self._drawing_id:
            return False

        from pacdesigner.commands.movement_commands import ModifyPatrolWaypointsCommand
        from pacframework.core.navigation.pixel_geometry import PixelPoint

        old_pts = [PixelPoint(x=wp.x, y=wp.y) for wp in self._config.waypoints]
        new_pts = [PixelPoint(x=wp.x, y=wp.y) for wp in self._config.waypoints]
        int_dx = round(dx)
        game_dy = round(-dy)

        for idx in range(len(self._config.waypoints)):
            if idx in self._selected_indices:
                new_pts[idx] = PixelPoint(x=new_pts[idx].x + int_dx, y=new_pts[idx].y + game_dy)
                self._config.waypoints[idx] = new_pts[idx]

        cmd = ModifyPatrolWaypointsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_waypoints=old_pts,
            new_waypoints=new_pts,
        )
        self._context.push_command(command=cmd)
        return True
