"""HotspotGraphicsItem rendering polygon boundary, ID label, and drag manipulation."""

from collections.abc import Callable
from typing import override

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QBrush, QColor, QFont, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsItem, QGraphicsPolygonItem, QGraphicsSimpleTextItem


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
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize HotspotGraphicsItem.

        Args:
            hotspot_id: Hotspot identifier.
            name: Display name.
            polygon: Polygon coordinates.
            on_selected: Callback when hotspot is selected.
            on_polygon_changed: Callback when hotspot geometry moves.
            parent: Parent graphics item.
        """
        super().__init__(parent)
        self._hotspot_id: str = hotspot_id
        self._name: str | None = name
        self._on_selected: Callable[[str], None] = on_selected
        self._on_polygon_changed: Callable[[str, list[tuple[float, float]]], None] = on_polygon_changed

        self.setBrush(QBrush(QColor(0, 150, 255, 40)))  # Semi-transparent blue
        self.setPen(QPen(QColor(0, 150, 255, 200), 1.5))
        self.setZValue(15.0)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsScenePositionChanges, True)

        self._label = QGraphicsSimpleTextItem(f"[{hotspot_id}]", self)
        font = QFont("Arial", 9)
        font.setBold(True)
        self._label.setFont(font)
        self._label.setBrush(QBrush(QColor(255, 255, 255, 230)))
        self._label.setZValue(16.0)

        self.set_polygon(polygon=polygon)

    @property
    def hotspot_id(self) -> str:
        """Get the hotspot identifier."""
        return self._hotspot_id

    def set_polygon(self, *, polygon: list[tuple[float, float]]) -> None:
        """Update polygon geometry.

        Args:
            polygon: Coordinate pairs.
        """
        self._current_polygon: list[tuple[float, float]] = list(polygon)
        poly = QPolygonF([QPointF(x, y) for x, y in polygon])
        self.setPolygon(poly)
        bounds: QRectF = poly.boundingRect()
        self._label.setPos(bounds.topLeft() + QPointF(4, 4))

    @override
    def setSelected(self, selected: bool) -> None:
        """Override setSelected to ensure visual styling and selection callbacks trigger."""
        super().setSelected(selected)
        if selected:
            self.setPen(QPen(QColor(255, 100, 0, 255), 2.5))  # Orange on selection
            self._on_selected(self._hotspot_id)
        else:
            self.setPen(QPen(QColor(0, 150, 255, 200), 1.5))

    @override
    def itemChange(
        self,
        change: QGraphicsItem.GraphicsItemChange,
        value: object,
    ) -> object:
        """Handle selection and position changes."""
        if change in (
            QGraphicsItem.GraphicsItemChange.ItemSelectedChange,
            QGraphicsItem.GraphicsItemChange.ItemSelectedHasChanged,
        ) and isinstance(value, (bool, int)):
            if bool(value):
                self.setPen(QPen(QColor(255, 100, 0, 255), 2.5))
                self._on_selected(self._hotspot_id)
            else:
                self.setPen(QPen(QColor(0, 150, 255, 200), 1.5))

        if change in (
            QGraphicsItem.GraphicsItemChange.ItemPositionChange,
            QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged,
        ) and isinstance(value, QPointF):
            offset = value if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange else self.pos()
            coords = [(x + offset.x(), y + offset.y()) for x, y in self._current_polygon]
            self._on_polygon_changed(self._hotspot_id, coords)

        return super().itemChange(change, value)
