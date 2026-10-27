"""Ellipse orbit and altitude trajectory gizmo for pacdesigner canvas.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from typing import Any, Protocol, override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPen
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsItemGroup,
    QGraphicsPathItem,
)

from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.geometry import Point


class EllipseGeometryCommitCallback(Protocol):
    """Protocol for committing modified ellipse geometry."""

    def __call__(
        self,
        *,
        drawing_id: str,
        old_center: Point,
        new_center: Point,
        old_radius_x: float,
        new_radius_x: float,
        old_radius_y: float,
        new_radius_y: float,
        old_render_y_offset: float | None = None,
        new_render_y_offset: float | None = None,
    ) -> None:
        """Execute commit callback."""
        ...


class EllipseHandleItem(QGraphicsEllipseItem):
    """Draggable handle node for adjusting center, radii, or altitude."""

    HANDLE_RADIUS = 6.0

    def __init__(
        self,
        *,
        handle_type: str,
        pos: QPointF,
        brush_color: QColor,
        on_moved: Callable[[str, QPointF], None],
        on_committed: Callable[[str, QPointF, QPointF], None],
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize EllipseHandleItem.

        Args:
            handle_type: Identifier of handle ('center', 'radius_east', 'radius_north', 'altitude').
            pos: Initial Qt scene position.
            brush_color: Handle fill color.
            on_moved: Callback invoked during drag with (handle_type, new_pos).
            on_committed: Callback invoked on mouse release with (handle_type, start_pos, end_pos).
            parent: Optional parent QGraphicsItem.
        """
        r = self.HANDLE_RADIUS
        super().__init__(-r, -r, 2 * r, 2 * r, parent)
        self._handle_type = handle_type
        self._on_moved = on_moved
        self._on_committed = on_committed
        self._drag_start_pos: QPointF | None = None

        self.setPos(pos)
        self.setBrush(QBrush(brush_color))
        self.setPen(QPen(QColor(20, 20, 30), 1.5))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setZValue(50.0)

    @property
    def handle_type(self) -> str:
        """Get the handle type identifier."""
        return self._handle_type

    @override
    def mousePressEvent(self, event: Any) -> None:
        """Record drag start position."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = self.pos()
            event.accept()
        super().mousePressEvent(event)

    @override
    def mouseReleaseEvent(self, event: Any) -> None:
        """Notify commit when moved."""
        super().mouseReleaseEvent(event)
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self._drag_start_pos is not None
            and self.pos() != self._drag_start_pos
        ):
            start = self._drag_start_pos
            self._drag_start_pos = None
            self._on_committed(self._handle_type, start, self.pos())
        event.accept()

    @override
    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:
        """Handle position changes."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and self.scene():
            new_pos = value
            self._on_moved(self._handle_type, new_pos)
        return super().itemChange(change, value)


class EllipseGizmo(QGraphicsItemGroup):
    """Gizmo visualizing and manipulating elliptical orbits, altitude, and drift limits."""

    def __init__(
        self,
        *,
        drawing_id: str,
        config: EllipseMovementConfig,
        scene_height: float,
        on_geometry_commit: EllipseGeometryCommitCallback | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize EllipseGizmo.

        Args:
            drawing_id: Identifier of the owner drawing entity.
            config: EllipseMovementConfig instance.
            scene_height: Scene height for inverted-Y coordinate translation.
            on_geometry_commit: Callback on handle drag release.
            parent: Optional parent graphics item.
        """
        super().__init__(parent)
        self.drawing_id = drawing_id
        self._config = config
        self._scene_height = scene_height
        self._on_geometry_commit = on_geometry_commit
        self._is_selected = True
        self._is_ghost_visible = False
        self._show_drift_envelope = True

        self._path_item = QGraphicsPathItem(self)
        self._handles: dict[str, EllipseHandleItem] = {}
        self.setZValue(30.0)
        self.update_geometry()

    def update_geometry(self) -> None:
        """Recalculate ground ellipse, elevated ring, stem, drift bands, and handle positions."""
        self._rebuild_handles()
        self._redraw_shapes()

    def set_show_drift_envelope(self, *, show: bool) -> None:
        """Toggle visualization of random drift boundary bands."""
        self._show_drift_envelope = show
        self._redraw_shapes()

    def _rebuild_handles(self) -> None:
        """Reconstruct cardinal and altitude handles."""
        for handle in self._handles.values():
            self.removeFromGroup(handle)
            if handle.scene():
                handle.scene().removeItem(handle)
        self._handles.clear()

        c_ground_qt = QPointF(self._config.center.x, self._scene_height - self._config.center.y)
        c_flight_qt = QPointF(
            self._config.center.x,
            (self._scene_height - self._config.center.y) - self._config.render_y_offset,
        )

        # Center handle
        self._handles["center"] = EllipseHandleItem(
            handle_type="center",
            pos=c_ground_qt,
            brush_color=QColor(255, 200, 0, 230),
            on_moved=lambda t, p: self._handle_moved(handle_type=t, new_pos=p),
            on_committed=lambda t, s, e: self._handle_committed(handle_type=t, start_pos=s, end_pos=e),
            parent=self,
        )

        # Radius East handle
        self._handles["radius_east"] = EllipseHandleItem(
            handle_type="radius_east",
            pos=QPointF(c_flight_qt.x() + self._config.radius_x, c_flight_qt.y()),
            brush_color=QColor(0, 220, 255, 230),
            on_moved=lambda t, p: self._handle_moved(handle_type=t, new_pos=p),
            on_committed=lambda t, s, e: self._handle_committed(handle_type=t, start_pos=s, end_pos=e),
            parent=self,
        )

        # Radius North handle
        self._handles["radius_north"] = EllipseHandleItem(
            handle_type="radius_north",
            pos=QPointF(c_flight_qt.x(), c_flight_qt.y() - self._config.radius_y),
            brush_color=QColor(0, 220, 255, 230),
            on_moved=lambda t, p: self._handle_moved(handle_type=t, new_pos=p),
            on_committed=lambda t, s, e: self._handle_committed(handle_type=t, start_pos=s, end_pos=e),
            parent=self,
        )

        # Altitude handle (if render_y_offset > 0 or interactive)
        self._handles["altitude"] = EllipseHandleItem(
            handle_type="altitude",
            pos=c_flight_qt,
            brush_color=QColor(255, 100, 200, 230),
            on_moved=lambda t, p: self._handle_moved(handle_type=t, new_pos=p),
            on_committed=lambda t, s, e: self._handle_committed(handle_type=t, start_pos=s, end_pos=e),
            parent=self,
        )

        for handle in self._handles.values():
            handle.setVisible(self._is_selected)

    def _handle_moved(self, *, handle_type: str, new_pos: QPointF) -> None:
        """Handle real-time drag of ellipse handles."""
        c_ground_qt = QPointF(self._config.center.x, self._scene_height - self._config.center.y)
        c_flight_qt = QPointF(
            self._config.center.x,
            (self._scene_height - self._config.center.y) - self._config.render_y_offset,
        )

        if handle_type == "center":
            self._config.center = Point(x=new_pos.x(), y=self._scene_height - new_pos.y())
        elif handle_type == "radius_east":
            dx = abs(new_pos.x() - c_flight_qt.x())
            self._config.radius_x = max(5.0, dx)
        elif handle_type == "radius_north":
            dy = abs(new_pos.y() - c_flight_qt.y())
            self._config.radius_y = max(5.0, dy)
        elif handle_type == "altitude":
            # Dragging upwards (lower Qt Y) increases render_y_offset
            dy = c_ground_qt.y() - new_pos.y()
            self._config.render_y_offset = max(0.0, dy)

        self._redraw_shapes()

    def _handle_committed(self, *, handle_type: str, start_pos: QPointF, end_pos: QPointF) -> None:
        """Trigger commit callback on release."""
        del end_pos
        if self._on_geometry_commit is None:
            return

        old_center = Point(x=self._config.center.x, y=self._config.center.y)
        old_rx = self._config.radius_x
        old_ry = self._config.radius_y
        old_offset = self._config.render_y_offset

        if handle_type == "center":
            old_center = Point(x=start_pos.x(), y=self._scene_height - start_pos.y())
        elif handle_type == "radius_east":
            c_flight_qt = QPointF(self._config.center.x, (self._scene_height - self._config.center.y) - old_offset)
            old_rx = max(5.0, abs(start_pos.x() - c_flight_qt.x()))
        elif handle_type == "radius_north":
            c_flight_qt = QPointF(self._config.center.x, (self._scene_height - self._config.center.y) - old_offset)
            old_ry = max(5.0, abs(start_pos.y() - c_flight_qt.y()))
        elif handle_type == "altitude":
            c_ground_qt = QPointF(self._config.center.x, self._scene_height - self._config.center.y)
            old_offset = max(0.0, c_ground_qt.y() - start_pos.y())

        self._on_geometry_commit(
            drawing_id=self.drawing_id,
            old_center=old_center,
            new_center=self._config.center,
            old_radius_x=old_rx,
            new_radius_x=self._config.radius_x,
            old_radius_y=old_ry,
            new_radius_y=self._config.radius_y,
            old_render_y_offset=old_offset,
            new_render_y_offset=self._config.render_y_offset,
        )

    def _redraw_shapes(self) -> None:
        """Draw ground ellipse, elevated flight ring, stem line, and drift bands."""
        path = QPainterPath()
        c_ground_qt = QPointF(self._config.center.x, self._scene_height - self._config.center.y)
        c_flight_qt = QPointF(
            self._config.center.x,
            (self._scene_height - self._config.center.y) - self._config.render_y_offset,
        )

        rx = self._config.radius_x
        ry = self._config.radius_y

        # Ground ellipse (subtle / dashed)
        path.addEllipse(c_ground_qt, rx, ry)

        # Connecting vertical altitude stem
        if self._config.render_y_offset > 0.0:
            path.moveTo(c_ground_qt)
            path.lineTo(c_flight_qt)
            # Elevated flight ring
            path.addEllipse(c_flight_qt, rx, ry)

        # Drift bands (faint dashed outer lines)
        drift = self._config.effective_random_max
        if self._show_drift_envelope and drift > 0.0:
            upper_center = QPointF(c_flight_qt.x(), c_flight_qt.y() - drift)
            lower_center = QPointF(c_flight_qt.x(), c_flight_qt.y() + drift)
            path.addEllipse(upper_center, rx, ry)
            path.addEllipse(lower_center, rx, ry)

        color = QColor(0, 200, 255, 200) if self._is_selected else QColor(0, 200, 255, 60)
        pen = QPen(color, 1.8, Qt.PenStyle.DashLine)
        self._path_item.setPen(pen)
        self._path_item.setPath(path)

    def set_selected(self, *, selected: bool) -> None:
        """Set whether gizmo is selected."""
        self._is_selected = selected
        for handle in self._handles.values():
            handle.setVisible(selected)
        self.setVisible(self._is_selected or self._is_ghost_visible)
        self._redraw_shapes()

    def set_ghost_visible(self, *, visible: bool) -> None:
        """Set ghost path visibility."""
        self._is_ghost_visible = visible
        self.setVisible(self._is_selected or self._is_ghost_visible)
        self._redraw_shapes()

    def translate_trajectory(self, *, delta_x: float, delta_y: float) -> None:
        """Translate center coordinate by delta in game coordinates."""
        self._config.center = Point(
            x=self._config.center.x + delta_x,
            y=self._config.center.y + delta_y,
        )
        self.update_geometry()

    def as_graphics_item(self) -> QGraphicsItem:
        """Return self as QGraphicsItem."""
        return self
