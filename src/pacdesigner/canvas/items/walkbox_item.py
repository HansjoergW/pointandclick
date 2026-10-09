"""WalkboxGraphicsItem rendering polygon and draggable vertex handles."""

from collections.abc import Callable
from typing import override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsEllipseItem, QGraphicsItem, QGraphicsPolygonItem


class VertexHandleItem(QGraphicsEllipseItem):
    """Draggable vertex handle node for walkbox polygon editing."""

    HANDLE_RADIUS: float = 6.0

    def __init__(
        self,
        *,
        index: int,
        pos: QPointF,
        on_moved: Callable[[int, QPointF], None],
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize vertex handle.

        Args:
            index: Vertex index in polygon.
            pos: Initial position in parent coordinates.
            on_moved: Callback invoked when handle moves.
            parent: Parent graphics item.
        """
        r = self.HANDLE_RADIUS
        super().__init__(-r, -r, 2 * r, 2 * r, parent)
        self._index: int = index
        self._on_moved: Callable[[int, QPointF], None] = on_moved

        self.setPos(pos)
        self.setBrush(QBrush(QColor(255, 255, 0, 220)))  # Yellow
        self.setPen(QPen(QColor(0, 0, 0), 1.5))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setZValue(50.0)

    @property
    def vertex_index(self) -> int:
        """Get the index of the vertex."""
        return self._index

    @override
    def itemChange(
        self,
        change: QGraphicsItem.GraphicsItemChange,
        value: object,
    ) -> object:
        """Handle position changes and notify parent."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and isinstance(value, QPointF):
            self._on_moved(self._index, value)
        return super().itemChange(change, value)


class WalkboxGraphicsItem(QGraphicsPolygonItem):
    """Interactive visual representation of scene Walkbox polygon."""

    def __init__(
        self,
        *,
        vertices: list[tuple[float, float]],
        on_vertices_changed: Callable[[list[tuple[float, float]]], None],
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize WalkboxGraphicsItem.

        Args:
            vertices: List of (x, y) coordinates.
            on_vertices_changed: Callback invoked when any vertex changes.
            parent: Parent graphics item.
        """
        super().__init__(parent)
        self._on_vertices_changed: Callable[[list[tuple[float, float]]], None] = on_vertices_changed
        self._handles: list[VertexHandleItem] = []
        self._current_vertices: list[tuple[float, float]] = list(vertices)

        self.setBrush(QBrush(QColor(0, 255, 128, 60)))  # Semi-transparent green
        self.setPen(QPen(QColor(0, 255, 128, 220), 2.0))
        self.setZValue(30.0)
        self.set_vertices(vertices=vertices)

    def set_vertices(self, *, vertices: list[tuple[float, float]]) -> None:
        """Update polygon geometry and vertex handles.

        Args:
            vertices: New vertex coordinate pairs.
        """
        self._current_vertices = list(vertices)
        for h in self._handles:
            sc = h.scene()
            if sc:
                sc.removeItem(h)
        self._handles.clear()

        poly = QPolygonF()
        for i, (x, y) in enumerate(vertices):
            pt = QPointF(x, y)
            poly.append(pt)
            handle = VertexHandleItem(
                index=i,
                pos=pt,
                on_moved=lambda idx, p: self._handle_vertex_moved(index=idx, new_pos=p),
                parent=self,
            )
            self._handles.append(handle)

        self.setPolygon(poly)

    def _handle_vertex_moved(self, *, index: int, new_pos: QPointF) -> None:
        """Update polygon when handle is moved."""
        if 0 <= index < len(self._current_vertices):
            self._current_vertices[index] = (new_pos.x(), new_pos.y())
            poly = QPolygonF([QPointF(x, y) for x, y in self._current_vertices])
            self.setPolygon(poly)
            self._on_vertices_changed(list(self._current_vertices))
