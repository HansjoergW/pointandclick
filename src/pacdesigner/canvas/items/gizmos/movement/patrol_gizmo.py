"""Patrol trajectory gizmo rendering interactive waypoints, paths, arrows, and loop/pingpong styling.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from typing import Any, Protocol, override

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsItemGroup,
    QGraphicsPathItem,
    QStyleOptionGraphicsItem,
    QWidget,
)

from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point


class WaypointCommitCallback(Protocol):
    """Protocol for committing modified patrol waypoints."""

    def __call__(
        self,
        *,
        drawing_id: str,
        old_waypoints: list[Point],
        new_waypoints: list[Point],
    ) -> None:
        """Execute commit callback."""
        ...


class WaypointHandleItem(QGraphicsEllipseItem):
    """Draggable handle node representing a patrol waypoint."""

    HANDLE_RADIUS = 7.0

    def __init__(
        self,
        *,
        index: int,
        pos: QPointF,
        on_moved: Callable[[int, QPointF], None],
        on_committed: Callable[[int, QPointF, QPointF], None],
        on_deleted: Callable[[int], None] | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize WaypointHandleItem.

        Args:
            index: Zero-based waypoint index.
            pos: Initial Qt scene position.
            on_moved: Callback invoked during drag with (index, new_pos).
            on_committed: Callback invoked on mouse release with (index, start_pos, end_pos).
            on_deleted: Optional callback when handle is removed (Delete key).
            parent: Optional parent QGraphicsItem.
        """
        r = self.HANDLE_RADIUS
        super().__init__(-r, -r, 2 * r, 2 * r, parent)
        self._index: int = index
        self._on_moved = on_moved
        self._on_committed = on_committed
        self._on_deleted = on_deleted
        self._drag_start_pos: QPointF | None = None

        self.setPos(pos)
        self.setBrush(QBrush(QColor(0, 200, 255, 230)))
        self.setPen(QPen(QColor(10, 40, 60), 1.5))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setZValue(50.0)

    @property
    def waypoint_index(self) -> int:
        """Get index of waypoint."""
        return self._index

    @override
    def mousePressEvent(self, event: Any) -> None:
        """Record drag start position."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = self.pos()
            event.accept()
        super().mousePressEvent(event)

    @override
    def mouseReleaseEvent(self, event: Any) -> None:
        """Notify on_committed when moved."""
        super().mouseReleaseEvent(event)
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self._drag_start_pos is not None
            and self.pos() != self._drag_start_pos
        ):
            start = self._drag_start_pos
            self._drag_start_pos = None
            self._on_committed(self._index, start, self.pos())
        event.accept()

    @override
    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:
        """Handle position change notifications."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and self.scene():
            new_pos = value
            self._on_moved(self._index, new_pos)
        return super().itemChange(change, value)

    @override
    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionGraphicsItem,
        widget: QWidget | None = None,
    ) -> None:
        """Paint handle with index number."""
        super().paint(painter, option, widget)
        painter.save()
        painter.setPen(QPen(QColor(255, 255, 255)))
        font = painter.font()
        font.setPointSize(7)
        font.setBold(True)
        painter.setFont(font)
        text = str(self._index + 1)
        r = self.HANDLE_RADIUS
        painter.drawText(QRectF(-r, -r, 2 * r, 2 * r), Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()


class PatrolGizmo(QGraphicsItemGroup):
    """Gizmo visualizing and manipulating patrol paths and waypoint handles."""

    def __init__(
        self,
        *,
        drawing_id: str,
        config: PatrolMovementConfig,
        scene_height: float,
        on_waypoint_commit: WaypointCommitCallback | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize PatrolGizmo.

        Args:
            drawing_id: Identifier of the owner drawing entity.
            config: PatrolMovementConfig instance.
            scene_height: Scene height for inverted-Y coordinate translation.
            on_waypoint_commit: Callback invoked when waypoints are modified and committed.
            parent: Optional parent graphics item.
        """
        super().__init__(parent)
        self.drawing_id = drawing_id
        self._config = config
        self._scene_height = scene_height
        self._on_waypoint_commit = on_waypoint_commit
        self._is_selected = True
        self._is_ghost_visible = False

        self._path_item = QGraphicsPathItem(self)
        self._handles: list[WaypointHandleItem] = []
        self.setZValue(30.0)
        self.update_geometry()

    def update_geometry(self) -> None:
        """Recalculate path segments, arrows, and handle positions."""
        self._rebuild_handles()
        self._redraw_path()

    def _rebuild_handles(self) -> None:
        """Reconstruct waypoint handles in-place."""
        for handle in self._handles:
            self.removeFromGroup(handle)
            if handle.scene():
                handle.scene().removeItem(handle)
        self._handles.clear()

        for idx, wp in enumerate(self._config.waypoints):
            qt_pos = QPointF(wp.x, self._scene_height - wp.y)
            handle = WaypointHandleItem(
                index=idx,
                pos=qt_pos,
                on_moved=lambda i, p: self._handle_moved(index=i, new_pos=p),
                on_committed=lambda i, s, e: self._handle_committed(index=i, start_pos=s, end_pos=e),
                parent=self,
            )
            handle.setVisible(self._is_selected)
            self._handles.append(handle)

    def _handle_moved(self, *, index: int, new_pos: QPointF) -> None:
        """Handle real-time drag of waypoint handle."""
        if 0 <= index < len(self._config.waypoints):
            game_y = self._scene_height - new_pos.y()
            self._config.waypoints[index] = Point(x=new_pos.x(), y=game_y)
            self._redraw_path()

    def _handle_committed(self, *, index: int, start_pos: QPointF, end_pos: QPointF) -> None:
        """Handle drag release and trigger commit callback."""
        del end_pos
        if self._on_waypoint_commit is not None:
            old_wps = [Point(x=p.x, y=p.y) for p in self._config.waypoints]
            old_game_y = self._scene_height - start_pos.y()
            old_wps[index] = Point(x=start_pos.x(), y=old_game_y)
            self._on_waypoint_commit(
                drawing_id=self.drawing_id,
                old_waypoints=old_wps,
                new_waypoints=self._config.waypoints,
            )

    def _redraw_path(self) -> None:
        """Draw path segments between waypoints with flow arrows."""
        if not self._config.waypoints:
            self._path_item.setPath(QPainterPath())
            return

        painter_path = QPainterPath()
        points_qt = [QPointF(wp.x, self._scene_height - wp.y) for wp in self._config.waypoints]

        painter_path.moveTo(points_qt[0])
        for pt in points_qt[1:]:
            painter_path.lineTo(pt)

        is_loop = self._config.mode == "loop"
        if is_loop and len(points_qt) > 2:
            painter_path.lineTo(points_qt[0])

        color = QColor(0, 180, 240, 200) if self._is_selected else QColor(0, 180, 240, 70)
        pen_style = Qt.PenStyle.SolidLine if not is_loop else Qt.PenStyle.DashLine
        pen = QPen(color, 2.0, pen_style)
        self._path_item.setPen(pen)
        self._path_item.setPath(painter_path)

    def set_selected(self, *, selected: bool) -> None:
        """Set whether gizmo is selected."""
        self._is_selected = selected
        for handle in self._handles:
            handle.setVisible(selected)
        self.setVisible(self._is_selected or self._is_ghost_visible)
        self._redraw_path()

    def set_ghost_visible(self, *, visible: bool) -> None:
        """Set ghost path visibility."""
        self._is_ghost_visible = visible
        self.setVisible(self._is_selected or self._is_ghost_visible)
        self._redraw_path()

    def translate_trajectory(self, *, delta_x: float, delta_y: float) -> None:
        """Translate all waypoints by delta in game coordinates."""
        for wp in self._config.waypoints:
            wp.x += delta_x
            wp.y += delta_y
        self.update_geometry()

    def as_graphics_item(self) -> QGraphicsItem:
        """Return self as QGraphicsItem."""
        return self
