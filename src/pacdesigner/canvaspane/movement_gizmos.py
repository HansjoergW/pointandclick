"""Interactive editing gizmos for movement trajectories (Patrol and Ellipse)."""

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import _get_coord
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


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
        if self._config.mode == "loop" and len(qt_points) > 2:
            path.lineTo(qt_points[0])
        painter.drawPath(path)

        wp_pen = QPen(QColor(80, 200, 220, 220), 1.0, Qt.PenStyle.SolidLine)
        wp_pen.setCosmetic(True)
        painter.setPen(wp_pen)
        painter.setBrush(QBrush(QColor(80, 200, 220, 160)))
        for pt in qt_points:
            painter.drawEllipse(pt, 3.0, 3.0)

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Renders interactive waypoint handles on EditorPane."""
        waypoints = self._config.waypoints
        if not waypoints:
            return

        qt_points = [QPointF(float(wp.x), self._scene_height - float(wp.y)) for wp in waypoints]
        for idx, pt in enumerate(qt_points):
            is_sel = idx in self._selected_indices
            pen = QPen(QColor(255, 255, 255) if is_sel else QColor(0, 0, 0), 1.5)
            brush = QBrush(QColor(255, 215, 0) if is_sel else QColor(80, 200, 220))
            painter.setPen(pen)
            painter.setBrush(brush)
            r = 7.0 if is_sel else 5.5
            painter.drawEllipse(pt, r, r)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press on waypoint handles."""
        if event.button != Qt.MouseButton.LeftButton:
            return False

        sx, sy = _get_coord(pos=event.scene_pos)
        pt = QPointF(sx, sy)

        waypoints = self._config.waypoints
        hit_idx = None
        for idx, wp in enumerate(waypoints):
            wpt = QPointF(float(wp.x), self._scene_height - float(wp.y))
            dx = wpt.x() - pt.x()
            dy = wpt.y() - pt.y()
            if (dx * dx + dy * dy) <= 49.0:  # 7px radius
                hit_idx = idx
                break

        if hit_idx is None:
            if self._selected_indices:
                self._selected_indices.clear()
                return True
            return False

        is_shift = bool(event.modifiers & Qt.KeyboardModifier.ShiftModifier)
        if is_shift:
            if hit_idx in self._selected_indices:
                self._selected_indices.remove(hit_idx)
            else:
                self._selected_indices.add(hit_idx)
        else:
            if hit_idx not in self._selected_indices:
                self._selected_indices = {hit_idx}

        self._is_dragging = True
        self._drag_start_pos = pt
        self._initial_coords = {
            i: QPointF(float(waypoints[i].x), self._scene_height - float(waypoints[i].y))
            for i in self._selected_indices
            if i < len(waypoints)
        }
        return True

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles synchronous dragging of selected waypoints."""
        if not self._is_dragging:
            return False

        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._drag_start_pos.x()
        dy = sy - self._drag_start_pos.y()

        from pacframework.core.navigation.geometry import Point

        for idx, init_pt in self._initial_coords.items():
            new_canvas_x = init_pt.x() + dx
            new_canvas_y = init_pt.y() + dy
            game_x = new_canvas_x
            game_y = self._scene_height - new_canvas_y
            self._config.waypoints[idx] = Point(x=game_x, y=game_y)
        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commits atomic ModifyPatrolWaypointsCommand on drag release."""
        if not self._is_dragging:
            return False

        self._is_dragging = False
        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._drag_start_pos.x()
        dy = sy - self._drag_start_pos.y()

        if (abs(dx) > 1e-4 or abs(dy) > 1e-4) and self._context and self._drawing_id:
            from pacdesigner.commands.movement_commands import ModifyPatrolWaypointsCommand
            from pacframework.core.navigation.geometry import Point

            old_pts: list[Point] = []
            for wp in self._config.waypoints:
                old_pts.append(Point(x=wp.x, y=wp.y))

            for idx in self._initial_coords:
                init_pt = self._initial_coords[idx]
                old_pts[idx] = Point(x=init_pt.x(), y=self._scene_height - init_pt.y())

            new_pts = [Point(x=wp.x, y=wp.y) for wp in self._config.waypoints]
            cmd = ModifyPatrolWaypointsCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                old_waypoints=old_pts,
                new_waypoints=new_pts,
            )
            self._context.push_command(command=cmd)

        self._initial_coords.clear()
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges selected waypoints by delta with atomic command commit."""
        if not self._selected_indices or not self._context or not self._drawing_id:
            return False

        from pacdesigner.commands.movement_commands import ModifyPatrolWaypointsCommand
        from pacframework.core.navigation.geometry import Point

        old_pts = [Point(x=wp.x, y=wp.y) for wp in self._config.waypoints]
        new_pts = [Point(x=wp.x, y=wp.y) for wp in self._config.waypoints]

        game_dy = -dy
        for idx in self._selected_indices:
            if idx < len(new_pts):
                new_pts[idx] = Point(x=new_pts[idx].x + dx, y=new_pts[idx].y + game_dy)
                self._config.waypoints[idx] = new_pts[idx]

        cmd = ModifyPatrolWaypointsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_waypoints=old_pts,
            new_waypoints=new_pts,
        )
        self._context.push_command(command=cmd)
        return True


class EllipseMovementGizmo:
    """Renders ellipse trajectory guide and interactive handles (center, altitude, Rx, Ry)."""

    def __init__(
        self,
        *,
        config: EllipseMovementConfig,
        scene_height: float,
        render_y_offset: float = 0.0,
        drawing_id: str = "",
        context: "DocumentContext | None" = None,
    ) -> None:
        self._config: EllipseMovementConfig = config
        self._scene_height: float = scene_height
        self._render_y_offset: float = render_y_offset
        self._drawing_id: str = drawing_id
        self._context: DocumentContext | None = context
        self._active_handle: str | None = None  # "center", "altitude", "rx", "ry"
        self._drag_start_pos: QPointF = QPointF()
        self._initial_values: dict[str, float] = {}

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders ground anchor crosshair, flight altitude ellipse, and vertical stem."""
        center_x = float(self._config.center.x)
        ground_center_y = self._scene_height - float(self._config.center.y)
        flight_center_y = ground_center_y - self._render_y_offset

        anchor_pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.SolidLine)
        anchor_pen.setCosmetic(True)
        painter.setPen(anchor_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        size = 6.0
        painter.drawLine(QPointF(center_x - size, ground_center_y), QPointF(center_x + size, ground_center_y))
        painter.drawLine(QPointF(center_x, ground_center_y - size), QPointF(center_x, ground_center_y + size))

        if abs(self._render_y_offset) > 0.1:
            stem_pen = QPen(QColor(160, 180, 240, 160), 1.0, Qt.PenStyle.DotLine)
            stem_pen.setCosmetic(True)
            painter.setPen(stem_pen)
            painter.drawLine(QPointF(center_x, ground_center_y), QPointF(center_x, flight_center_y))

        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)
        ellipse_rect = QRectF(center_x - rx, flight_center_y - ry, 2 * rx, 2 * ry)

        ellipse_pen = QPen(QColor(120, 170, 255, 210), 1.5, Qt.PenStyle.DashLine)
        ellipse_pen.setCosmetic(True)
        painter.setPen(ellipse_pen)
        painter.setBrush(QBrush(QColor(120, 170, 255, 20)))
        painter.drawEllipse(ellipse_rect)

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Renders interactive center, altitude, Rx, and Ry handles."""
        center_x = float(self._config.center.x)
        ground_y = self._scene_height - float(self._config.center.y)
        flight_y = ground_y - self._render_y_offset
        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)

        # 1. Ground anchor crosshair handle
        pen = QPen(QColor(255, 215, 0) if self._active_handle == "center" else QColor(0, 220, 255), 2.0)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(0, 220, 255, 120)))
        painter.drawEllipse(QPointF(center_x, ground_y), 6.0, 6.0)

        # 2. Flight altitude handle (if offset != 0)
        if abs(self._render_y_offset) > 0.1:
            painter.setBrush(QBrush(QColor(255, 100, 255, 180)))
            painter.drawEllipse(QPointF(center_x, flight_y), 5.5, 5.5)

        # 3. Rx handle (right apex)
        painter.setBrush(QBrush(QColor(255, 215, 0) if self._active_handle == "rx" else QColor(80, 255, 120)))
        painter.drawEllipse(QPointF(center_x + rx, flight_y), 6.0, 6.0)

        # 4. Ry handle (bottom apex)
        painter.setBrush(QBrush(QColor(255, 215, 0) if self._active_handle == "ry" else QColor(255, 120, 80)))
        painter.drawEllipse(QPointF(center_x, flight_y + ry), 6.0, 6.0)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Hit test handles: center, altitude, rx, ry."""
        if event.button != Qt.MouseButton.LeftButton:
            return False

        sx, sy = _get_coord(pos=event.scene_pos)
        pt = QPointF(sx, sy)

        center_x = float(self._config.center.x)
        ground_y = self._scene_height - float(self._config.center.y)
        flight_y = ground_y - self._render_y_offset
        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)

        handles = {
            "rx": QPointF(center_x + rx, flight_y),
            "ry": QPointF(center_x, flight_y + ry),
            "altitude": QPointF(center_x, flight_y),
            "center": QPointF(center_x, ground_y),
        }

        for name, h_pos in handles.items():
            if name == "altitude" and abs(self._render_y_offset) <= 0.1:
                continue
            dx = h_pos.x() - pt.x()
            dy = h_pos.y() - pt.y()
            if (dx * dx + dy * dy) <= 64.0:  # 8px radius
                self._active_handle = name
                self._drag_start_pos = pt
                self._initial_values = {
                    "cx": center_x,
                    "cy": float(self._config.center.y),
                    "rx": rx,
                    "ry": ry,
                    "alt": self._render_y_offset,
                }
                return True

        if self._active_handle:
            self._active_handle = None
            return True
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Drag active handle with 1D constraints."""
        if not self._active_handle:
            return False

        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._drag_start_pos.x()
        dy = sy - self._drag_start_pos.y()

        from pacframework.core.navigation.geometry import Point

        if self._active_handle == "center":
            game_dy = -dy
            self._config.center = Point(
                x=self._initial_values["cx"] + dx,
                y=self._initial_values["cy"] + game_dy,
            )
        elif self._active_handle == "rx":
            # 1D horizontal constraint
            new_rx = max(5.0, self._initial_values["rx"] + dx)
            self._config.radius_x = new_rx
        elif self._active_handle == "ry":
            # 1D vertical constraint
            new_ry = max(5.0, self._initial_values["ry"] + dy)
            self._config.radius_y = new_ry
        elif self._active_handle == "altitude":
            # 1D vertical altitude constraint
            new_alt = max(0.0, self._initial_values["alt"] - dy)
            self._render_y_offset = new_alt
        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commits atomic ModifyEllipseGeometryCommand on release."""
        if not self._active_handle:
            return False

        self._active_handle = None

        if self._context and self._drawing_id and self._initial_values:
            from pacdesigner.commands.movement_commands import ModifyEllipseGeometryCommand
            from pacframework.core.navigation.geometry import Point

            old_c = Point(x=self._initial_values["cx"], y=self._initial_values["cy"])
            new_c = Point(x=self._config.center.x, y=self._config.center.y)
            cmd = ModifyEllipseGeometryCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                old_center=old_c,
                new_center=new_c,
                old_radius_x=self._initial_values["rx"],
                new_radius_x=float(self._config.radius_x),
                old_radius_y=self._initial_values["ry"],
                new_radius_y=float(self._config.radius_y),
                old_render_y_offset=self._initial_values["alt"],
                new_render_y_offset=self._render_y_offset,
            )
            self._context.push_command(command=cmd)
        self._initial_values.clear()
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges ellipse center by delta with atomic command commit."""
        if not self._context or not self._drawing_id:
            return False

        from pacdesigner.commands.movement_commands import ModifyEllipseGeometryCommand
        from pacframework.core.navigation.geometry import Point

        game_dy = -dy
        old_c = Point(x=self._config.center.x, y=self._config.center.y)
        new_c = Point(x=self._config.center.x + dx, y=self._config.center.y + game_dy)
        self._config.center = new_c

        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=old_c,
            new_center=new_c,
            old_radius_x=float(self._config.radius_x),
            new_radius_x=float(self._config.radius_x),
            old_radius_y=float(self._config.radius_y),
            new_radius_y=float(self._config.radius_y),
            old_render_y_offset=self._render_y_offset,
            new_render_y_offset=self._render_y_offset,
        )
        self._context.push_command(command=cmd)
        return True
