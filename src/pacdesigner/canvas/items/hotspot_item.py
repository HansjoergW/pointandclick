"""HotspotGraphicsItem rendering polygon boundary, ID label, vertex handles, and drag manipulation.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from typing import override

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPen, QPolygonF
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsPolygonItem,
    QGraphicsSceneMouseEvent,
    QGraphicsSimpleTextItem,
)

from pacdesigner.canvas.items.walkbox_item import VertexHandleItem
from pacdesigner.canvas.layer_constants import CanvasLayerZ


class HotspotGraphicsItem(QGraphicsPolygonItem):
    """Interactive visual representation of scene Hotspot."""

    def __init__(
        self,
        *,
        hotspot_id: str,
        name: str | None = None,
        polygon: list[tuple[float, float]],
        on_selected: Callable[[str], None],
        on_polygon_changed: Callable[[str, list[tuple[float, float]]], None],
        on_polygon_committed: Callable[[str, list[tuple[float, float]], list[tuple[float, float]]], None] | None = None,
        on_vertex_committed: Callable[[str, int, tuple[float, float], tuple[float, float]], None] | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize HotspotGraphicsItem.

        Args:
            hotspot_id: Hotspot identifier.
            name: Display name.
            polygon: Polygon coordinates.
            on_selected: Callback when hotspot is selected.
            on_polygon_changed: Callback when hotspot geometry moves.
            on_polygon_committed: Optional callback on mouse release when whole polygon moved.
            on_vertex_committed: Optional callback on mouse release when a vertex moved.
            parent: Parent graphics item.
        """
        super().__init__(parent)
        self._hotspot_id: str = hotspot_id
        self._name: str | None = name
        self._on_selected: Callable[[str], None] = on_selected
        self._on_polygon_changed: Callable[[str, list[tuple[float, float]]], None] = on_polygon_changed
        self._on_polygon_committed: (
            Callable[[str, list[tuple[float, float]], list[tuple[float, float]]], None] | None
        ) = on_polygon_committed
        self._on_vertex_committed: Callable[[str, int, tuple[float, float], tuple[float, float]], None] | None = (
            on_vertex_committed
        )
        self._handles: list[VertexHandleItem] = []
        self._current_polygon: list[tuple[float, float]] = list(polygon)
        self._drag_start_pos: QPointF | None = None
        self._drag_start_polygon: list[tuple[float, float]] | None = None
        self._updating_handles: bool = False

        self.setBrush(QBrush(QColor(0, 150, 255, 40)))  # Semi-transparent blue
        self.setPen(QPen(QColor(0, 150, 255, 200), 1.5))
        self.setZValue(CanvasLayerZ.PASSIVE_GUIDES)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)

        self._label = QGraphicsSimpleTextItem(f"[{hotspot_id}]", self)
        font = QFont("Arial", 9)
        font.setBold(True)
        self._label.setFont(font)
        self._label.setBrush(QBrush(QColor(255, 255, 255, 230)))
        self._label.setZValue(1.0)

        self.set_polygon(polygon=polygon)

    @property
    def hotspot_id(self) -> str:
        """Get the hotspot identifier."""
        return self._hotspot_id

    @property
    def current_polygon(self) -> list[tuple[float, float]]:
        """Get current Qt polygon vertex coordinates."""
        return list(self._current_polygon)

    @property
    def handles(self) -> list[VertexHandleItem]:
        """Get active vertex handles."""
        return self._handles

    def set_polygon(self, *, polygon: list[tuple[float, float]]) -> None:
        """Update polygon geometry.

        Args:
            polygon: Coordinate pairs.
        """
        self._current_polygon = list(polygon)
        poly = QPolygonF([QPointF(x, y) for x, y in polygon])
        self.setPolygon(poly)
        bounds: QRectF = poly.boundingRect()
        self._label.setPos(bounds.topLeft() + QPointF(4, 4))

        if self.isSelected():
            self._update_vertex_handles()
        else:
            self._clear_vertex_handles()

    def _update_vertex_handles(self) -> None:
        """Create or update vertex handles in-place."""
        if len(self._handles) == len(self._current_polygon):
            self._updating_handles = True
            try:
                for handle, (x, y) in zip(self._handles, self._current_polygon, strict=False):
                    target_pt = QPointF(x, y)
                    if handle.pos() != target_pt:
                        handle.setPos(target_pt)
            finally:
                self._updating_handles = False
            return

        self._clear_vertex_handles()
        for i, (x, y) in enumerate(self._current_polygon):
            handle = VertexHandleItem(
                index=i,
                pos=QPointF(x, y),
                on_moved=lambda idx, p: self._handle_vertex_moved(index=idx, new_pos=p),
                on_committed=(
                    lambda idx, p_old, p_new: (
                        self._on_vertex_committed(self._hotspot_id, idx, (p_old.x(), p_old.y()), (p_new.x(), p_new.y()))
                        if self._on_vertex_committed
                        else None
                    )
                ),
                parent=self,
            )
            self._handles.append(handle)

    def _clear_vertex_handles(self) -> None:
        """Remove and clean up vertex handles."""
        for h in self._handles:
            sc = h.scene()
            if sc:
                sc.removeItem(h)
        self._handles.clear()

    def _handle_vertex_moved(self, *, index: int, new_pos: QPointF) -> None:
        """Handle individual vertex repositioning."""
        if self._updating_handles:
            return
        if 0 <= index < len(self._current_polygon):
            if self._current_polygon[index] == (new_pos.x(), new_pos.y()):
                return
            self._current_polygon[index] = (new_pos.x(), new_pos.y())
            poly = QPolygonF([QPointF(x, y) for x, y in self._current_polygon])
            self.setPolygon(poly)
            bounds: QRectF = poly.boundingRect()
            self._label.setPos(bounds.topLeft() + QPointF(4, 4))
            self._on_polygon_changed(self._hotspot_id, list(self._current_polygon))

    @override
    def setSelected(self, selected: bool) -> None:
        """Override setSelected to ensure visual styling, handles, and callbacks trigger."""
        super().setSelected(selected)
        if selected:
            self.setZValue(CanvasLayerZ.EDIT_PLANE)
            self.setPen(QPen(QColor(255, 100, 0, 255), 2.5))  # Orange on selection
            self._update_vertex_handles()
            self._on_selected(self._hotspot_id)
        else:
            self.setZValue(CanvasLayerZ.PASSIVE_GUIDES)
            self.setPen(QPen(QColor(0, 150, 255, 200), 1.5))
            self._clear_vertex_handles()

    @override
    def mousePressEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Record drag start origin in scene coordinates."""
        self._drag_start_pos = event.scenePos()
        self._drag_start_polygon = list(self._current_polygon)
        super().mousePressEvent(event)

    @override
    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Drag whole polygon without shifting item origin."""
        if self._drag_start_pos is not None and self._drag_start_polygon is not None:
            delta = event.scenePos() - self._drag_start_pos
            translated = [(x + delta.x(), y + delta.y()) for x, y in self._drag_start_polygon]
            self._current_polygon = translated
            poly = QPolygonF([QPointF(x, y) for x, y in translated])
            self.setPolygon(poly)
            bounds: QRectF = poly.boundingRect()
            self._label.setPos(bounds.topLeft() + QPointF(4, 4))
            for handle, (x, y) in zip(self._handles, translated, strict=False):
                handle.setPos(QPointF(x, y))
            self._on_polygon_changed(self._hotspot_id, list(translated))
            event.accept()
            return
        super().mouseMoveEvent(event)

    @override
    def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Reset drag state on mouse release and commit if moved."""
        if (
            self._drag_start_polygon is not None
            and self._on_polygon_committed is not None
            and self._current_polygon != self._drag_start_polygon
        ):
            self._on_polygon_committed(self._hotspot_id, self._drag_start_polygon, list(self._current_polygon))
        self._drag_start_pos = None
        self._drag_start_polygon = None
        super().mouseReleaseEvent(event)
