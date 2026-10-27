"""WalkboxGraphicsItem rendering polygon and draggable vertex handles.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from typing import override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsEllipseItem, QGraphicsItem, QGraphicsPolygonItem

from pacdesigner.canvas.layer_constants import CanvasLayerZ


class VertexHandleItem(QGraphicsEllipseItem):
    """Draggable vertex handle node for walkbox polygon editing."""

    HANDLE_RADIUS: float = 6.0

    def __init__(
        self,
        *,
        index: int,
        pos: QPointF,
        on_moved: Callable[[int, QPointF], None],
        on_committed: Callable[[int, QPointF, QPointF], None] | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize vertex handle.

        Args:
            index: Vertex index in polygon.
            pos: Initial position in parent coordinates.
            on_moved: Callback invoked when handle moves.
            on_committed: Optional callback invoked on mouse release when moved.
            parent: Parent graphics item.
        """
        r = self.HANDLE_RADIUS
        super().__init__(-r, -r, 2 * r, 2 * r, parent)
        self._index: int = index
        self._on_moved: Callable[[int, QPointF], None] = on_moved
        self._on_committed: Callable[[int, QPointF, QPointF], None] | None = on_committed
        self._drag_start_pos: QPointF | None = None

        self.setPos(pos)
        self.setBrush(QBrush(QColor(255, 255, 0, 220)))  # Yellow
        self.setPen(QPen(QColor(0, 0, 0), 1.5))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setZValue(CanvasLayerZ.EDIT_PLANE)

    @property
    def vertex_index(self) -> int:
        """Get the index of the vertex."""
        return self._index

    @property
    def drag_start_pos(self) -> QPointF | None:
        """Get the recorded drag start position."""
        return self._drag_start_pos

    def set_drag_start_pos(self, *, pos: QPointF | None) -> None:
        """Set the recorded drag start position.

        Args:
            pos: Starting coordinate point or None.
        """
        self._drag_start_pos = pos

    def _coordinate_selected_sibling_drag(self) -> None:
        """Coordinate drag start positions across all selected sibling handles."""
        parent_item = self.parentItem()
        if parent_item is not None:
            for child in parent_item.childItems():
                if isinstance(child, VertexHandleItem) and child.isSelected():
                    child.set_drag_start_pos(pos=child.pos())
            return

        scene = self.scene()
        if scene is not None:
            for item in scene.selectedItems():
                if isinstance(item, VertexHandleItem):
                    item.set_drag_start_pos(pos=item.pos())

    @override
    def mousePressEvent(self, event: object) -> None:
        """Record start position on mouse press for self and any selected sibling handles."""
        self._drag_start_pos = self.pos()
        super().mousePressEvent(event)  # type: ignore[arg-type]

        if self.isSelected():
            self._coordinate_selected_sibling_drag()

    @override
    def mouseReleaseEvent(self, event: object) -> None:
        """Commit final position on mouse release if changed."""
        super().mouseReleaseEvent(event)  # type: ignore[arg-type]
        if self._drag_start_pos is not None and self._on_committed is not None and self.pos() != self._drag_start_pos:
            self._on_committed(self._index, self._drag_start_pos, self.pos())
        self._drag_start_pos = None

    @override
    def itemChange(
        self,
        change: QGraphicsItem.GraphicsItemChange,
        value: object,
    ) -> object:
        """Handle position and selection changes and notify parent."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and isinstance(value, QPointF):
            self._on_moved(self._index, value)
        elif change == QGraphicsItem.GraphicsItemChange.ItemSelectedHasChanged:
            is_selected = bool(value)
            if is_selected:
                self.setBrush(QBrush(QColor(255, 60, 0, 255)))  # Red/Orange when selected
                self.setPen(QPen(QColor(255, 255, 255), 2.0))
            else:
                self.setBrush(QBrush(QColor(255, 255, 0, 220)))  # Yellow default
                self.setPen(QPen(QColor(0, 0, 0), 1.5))
        return super().itemChange(change, value)


class WalkboxGraphicsItem(QGraphicsPolygonItem):
    """Interactive visual representation of scene Walkbox polygon."""

    def __init__(
        self,
        *,
        vertices: list[tuple[float, float]],
        on_vertices_changed: Callable[[list[tuple[float, float]]], None],
        on_vertex_committed: Callable[[int, tuple[float, float], tuple[float, float]], None] | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize WalkboxGraphicsItem.

        Args:
            vertices: List of (x, y) coordinates.
            on_vertices_changed: Callback invoked when any vertex changes.
            on_vertex_committed: Optional callback invoked on mouse release when vertex moved.
            parent: Parent graphics item.
        """
        super().__init__(parent)
        self._on_vertices_changed: Callable[[list[tuple[float, float]]], None] = on_vertices_changed
        self._on_vertex_committed: Callable[[int, tuple[float, float], tuple[float, float]], None] | None = (
            on_vertex_committed
        )
        self._handles: list[VertexHandleItem] = []
        self._current_vertices: list[tuple[float, float]] = list(vertices)
        self._updating_handles: bool = False

        self.setBrush(QBrush(QColor(0, 255, 128, 60)))  # Semi-transparent green
        self.setPen(QPen(QColor(0, 255, 128, 220), 2.0))
        self.setZValue(CanvasLayerZ.PASSIVE_GUIDES)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.set_vertices(vertices=vertices)

    @property
    def handles(self) -> list[VertexHandleItem]:
        """Get the vertex handle items."""
        return self._handles

    @property
    def current_vertices(self) -> list[tuple[float, float]]:
        """Get current Qt vertex coordinates."""
        return list(self._current_vertices)

    def set_vertices(self, *, vertices: list[tuple[float, float]]) -> None:
        """Update polygon geometry and vertex handles.

        Args:
            vertices: New vertex coordinate pairs.
        """
        self._current_vertices = list(vertices)
        poly = QPolygonF([QPointF(x, y) for x, y in vertices])
        self.setPolygon(poly)

        # In-flight tear-down guard: reuse handles if count matches
        if len(self._handles) == len(vertices):
            self._updating_handles = True
            try:
                for handle, (x, y) in zip(self._handles, vertices, strict=False):
                    target_pt = QPointF(x, y)
                    if handle.pos() != target_pt:
                        handle.setPos(target_pt)
            finally:
                self._updating_handles = False
            return

        # If vertex count changed, cleanly remove and recreate handles
        for h in self._handles:
            sc = h.scene()
            if sc:
                sc.removeItem(h)
        self._handles.clear()

        for i, (x, y) in enumerate(vertices):
            pt = QPointF(x, y)
            handle = VertexHandleItem(
                index=i,
                pos=pt,
                on_moved=lambda idx, p: self._handle_vertex_moved(index=idx, new_pos=p),
                on_committed=(
                    lambda idx, p_old, p_new: (
                        self._on_vertex_committed(idx, (p_old.x(), p_old.y()), (p_new.x(), p_new.y()))
                        if self._on_vertex_committed
                        else None
                    )
                ),
                parent=self,
            )
            handle.setVisible(self.isSelected())
            self._handles.append(handle)

    def _handle_vertex_moved(self, *, index: int, new_pos: QPointF) -> None:
        """Update polygon when handle is moved."""
        if self._updating_handles:
            return
        if 0 <= index < len(self._current_vertices):
            if self._current_vertices[index] == (new_pos.x(), new_pos.y()):
                return
            self._current_vertices[index] = (new_pos.x(), new_pos.y())
            poly = QPolygonF([QPointF(x, y) for x, y in self._current_vertices])
            self.setPolygon(poly)
            self._on_vertices_changed(list(self._current_vertices))

    @override
    def setSelected(self, selected: bool) -> None:
        """Control vertex handle visibility based on selection."""
        super().setSelected(selected)
        for h in self._handles:
            h.setVisible(selected)
