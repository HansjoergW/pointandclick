"""Interactive editing gizmo for elliptical movement trajectories."""

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import _get_coord
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class EllipseMovementGizmo:
    """Renders ellipse trajectory guide and interactive handles (center, altitude, Rx, Ry)."""

    def __init__(
        self,
        *,
        config: EllipseMovementConfig,
        scene_height: float,
        elevation: float = 0.0,
        drawing_id: str = "",
        context: "DocumentContext | None" = None,
    ) -> None:
        self._config: EllipseMovementConfig = config
        self._scene_height: float = scene_height
        self._elevation: float = float(elevation)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext | None = context
        self._selected_indices: set[int] = set()
        self._is_dragging: bool = False
        self._active_handle: str | None = None  # "center", "altitude", "rx", "ry"
        self._drag_start_pos: QPointF = QPointF()
        self._initial_values: dict[str, float] = {}
        self._zoom: float = 1.0

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom for zoom-invariant handle rendering."""
        self._zoom = max(0.01, float(zoom))

    @property
    def selected_indices(self) -> set[int]:
        """Returns the set of selected handle indices."""
        return set(self._selected_indices)

    def restore_selected_indices(self, *, indices: set[int]) -> None:
        """Restores the selected handle from an index set."""
        self._selected_indices = set(indices)
        rev_mapping = {0: "center", 1: "altitude", 2: "rx", 3: "ry"}
        for idx in indices:
            if idx in rev_mapping:
                self._active_handle = rev_mapping[idx]
                return
        self._active_handle = None

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders ground anchor crosshair, flight altitude ellipse, and vertical stem."""
        center_x = float(self._config.center.x)
        ground_center_y = self._scene_height - float(self._config.center.y)
        flight_center_y = ground_center_y - self._elevation

        anchor_pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.SolidLine)
        anchor_pen.setCosmetic(True)
        painter.setPen(anchor_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        size = 6.0
        painter.drawLine(QPointF(center_x - size, ground_center_y), QPointF(center_x + size, ground_center_y))
        painter.drawLine(QPointF(center_x, ground_center_y - size), QPointF(center_x, ground_center_y + size))

        if abs(self._elevation) > 0.1:
            stem_pen = QPen(QColor(160, 180, 240, 160), 1.0, Qt.PenStyle.DotLine)
            stem_pen.setCosmetic(True)
            painter.setPen(stem_pen)
            painter.drawLine(QPointF(center_x, ground_center_y), QPointF(center_x, flight_center_y))

        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)
        ellipse_rect = QRectF(center_x - rx, flight_center_y - ry, 2 * rx, 2 * ry)

        ellipse_pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.DashLine)
        ellipse_pen.setCosmetic(True)
        painter.setPen(ellipse_pen)
        painter.drawEllipse(ellipse_rect)

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Renders orbital ellipse wireframe, stem line, and handles for center, altitude, Rx, and Ry."""
        center_x = float(self._config.center.x)
        ground_center_y = self._scene_height - float(self._config.center.y)
        flight_center_y = ground_center_y - self._elevation
        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)

        # 1. Wireframe: vertical stem connecting ground anchor to flight altitude
        if abs(self._elevation) > 0.1:
            stem_pen = QPen(QColor(160, 180, 240, 180), 1.0, Qt.PenStyle.DotLine)
            stem_pen.setCosmetic(True)
            painter.setPen(stem_pen)
            painter.drawLine(QPointF(center_x, ground_center_y), QPointF(center_x, flight_center_y))

        # 2. Wireframe: orbital flight ellipse
        ellipse_rect = QRectF(center_x - rx, flight_center_y - ry, 2 * rx, 2 * ry)
        ellipse_pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.DashLine)
        ellipse_pen.setCosmetic(True)
        painter.setPen(ellipse_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(ellipse_rect)

        # 3. Interactive handles
        handles = {
            "center": (QPointF(center_x, ground_center_y), QColor(255, 200, 50), 0),
            "rx": (QPointF(center_x + rx, flight_center_y), QColor(255, 100, 100), 2),
            "ry": (QPointF(center_x, flight_center_y + ry), QColor(100, 100, 255), 3),
        }
        if self._elevation != 0.0:
            handles["altitude"] = (QPointF(center_x, flight_center_y), QColor(100, 255, 100), 1)

        for name, (pt, color, idx) in handles.items():
            painter.setPen(QPen(QColor(0, 0, 0, 200), 1.0))
            if idx in self._selected_indices or self._active_handle == name:
                painter.setBrush(QBrush(QColor(255, 255, 255)))
                painter.drawRect(QRectF(pt.x() - 4.5, pt.y() - 4.5, 9.0, 9.0))
            else:
                painter.setBrush(QBrush(color))
                painter.drawRect(QRectF(pt.x() - 3.5, pt.y() - 3.5, 7.0, 7.0))

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Checks for click on center, altitude, Rx, or Ry handle."""
        pos = event.scene_pos
        px, py = _get_coord(pos=pos)

        center_x = float(self._config.center.x)
        ground_center_y = self._scene_height - float(self._config.center.y)
        flight_center_y = ground_center_y - self._elevation
        rx = float(self._config.radius_x)
        ry = float(self._config.radius_y)

        handle_points = {
            "ry": (center_x, flight_center_y + ry),
            "rx": (center_x + rx, flight_center_y),
            "center": (center_x, ground_center_y),
        }
        if self._elevation != 0.0:
            handle_points["altitude"] = (center_x, flight_center_y)

        tolerance = 8.0
        for name, (hx, hy) in handle_points.items():
            if abs(px - hx) <= tolerance and abs(py - hy) <= tolerance:
                self._active_handle = name
                mapping = {"center": 0, "altitude": 1, "rx": 2, "ry": 3}
                self._selected_indices = {mapping[name]}
                self._is_dragging = True
                self._drag_start_pos = QPointF(px, py)
                self._initial_values = {
                    "center_x": center_x,
                    "center_y": float(self._config.center.y),
                    "elevation": self._elevation,
                    "radius_x": rx,
                    "radius_y": ry,
                }
                return True

        self._active_handle = None
        self._selected_indices.clear()
        self._is_dragging = False
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Drags active handle with 1D constraint."""
        if not self._is_dragging or self._active_handle is None:
            return False

        pos = event.scene_pos
        px, py = _get_coord(pos=pos)
        dx = px - self._drag_start_pos.x()
        dy = py - self._drag_start_pos.y()

        from pacframework.core.navigation.pixel_geometry import PixelPoint

        if self._active_handle == "center":
            new_cx = round(self._initial_values["center_x"] + dx)
            new_cy = round(self._initial_values["center_y"] - dy)
            self._config.center = PixelPoint(x=new_cx, y=new_cy)
        elif self._active_handle == "altitude":
            self._elevation = float(round(self._initial_values["elevation"] - dy))
        elif self._active_handle == "rx":
            new_rx = max(5, round(self._initial_values["radius_x"] + dx))
            self._config.radius_x = new_rx
        elif self._active_handle == "ry":
            new_ry = max(5, round(self._initial_values["radius_y"] + dy))
            self._config.radius_y = new_ry

        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commits ellipse modification to undo stack via ModifyEllipseGeometryCommand."""
        if not self._is_dragging or self._active_handle is None:
            return False

        self._is_dragging = False
        if self._context and self._drawing_id:
            if self._active_handle == "altitude":
                from pacdesigner.commands.drawing_commands import UpdateDrawingVerticalOffsetsCommand

                old_elev = round(self._initial_values["elevation"])
                new_elev = round(self._elevation)
                if new_elev != old_elev:
                    elev_cmd = UpdateDrawingVerticalOffsetsCommand(
                        context=self._context,
                        drawing_id=self._drawing_id,
                        elevation=new_elev,
                        old_elevation=old_elev,
                        text="Update Drawing Elevation",
                    )
                    self._context.push_command(command=elev_cmd)
            else:
                from pacdesigner.commands.movement_commands import ModifyEllipseGeometryCommand
                from pacframework.core.navigation.pixel_geometry import PixelPoint

                old_center = PixelPoint(
                    x=round(self._initial_values["center_x"]),
                    y=round(self._initial_values["center_y"]),
                )
                cmd = ModifyEllipseGeometryCommand(
                    context=self._context,
                    drawing_id=self._drawing_id,
                    old_center=old_center,
                    new_center=self._config.center,
                    old_radius_x=round(self._initial_values["radius_x"]),
                    new_radius_x=self._config.radius_x,
                    old_radius_y=round(self._initial_values["radius_y"]),
                    new_radius_y=self._config.radius_y,
                )
                self._context.push_command(command=cmd)

        self._active_handle = None
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges active ellipse handle (center, rx, ry, or altitude) by delta with atomic command commit."""
        if not self._context or not self._drawing_id:
            return False

        int_dx = round(dx)
        game_dy = round(-dy)
        if self._active_handle == "altitude":
            from pacdesigner.commands.drawing_commands import UpdateDrawingVerticalOffsetsCommand

            old_elev = round(self._elevation)
            new_elev = old_elev + game_dy
            self._elevation = float(new_elev)
            elev_cmd = UpdateDrawingVerticalOffsetsCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                elevation=new_elev,
                old_elevation=old_elev,
                text="Update Drawing Elevation",
            )
            self._context.push_command(command=elev_cmd)
            return True

        from pacdesigner.commands.movement_commands import ModifyEllipseGeometryCommand
        from pacframework.core.navigation.pixel_geometry import PixelPoint

        old_center = PixelPoint(x=self._config.center.x, y=self._config.center.y)
        new_center = old_center
        old_rx = self._config.radius_x
        new_rx = old_rx
        old_ry = self._config.radius_y
        new_ry = old_ry

        if self._active_handle == "rx":
            new_rx = max(0, old_rx + int_dx)
            self._config.radius_x = new_rx
        elif self._active_handle == "ry":
            new_ry = max(0, old_ry + game_dy)
            self._config.radius_y = new_ry
        else:
            new_center = PixelPoint(x=old_center.x + int_dx, y=old_center.y + game_dy)
            self._config.center = new_center

        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=old_center,
            new_center=new_center,
            old_radius_x=old_rx,
            new_radius_x=new_rx,
            old_radius_y=old_ry,
            new_radius_y=new_ry,
        )
        self._context.push_command(command=cmd)
        return True
