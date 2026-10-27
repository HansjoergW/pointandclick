"""ObstacleGizmo rendering hatched/colored collision footprint polygon.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from typing import override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsPolygonItem,
    QStyleOptionGraphicsItem,
    QWidget,
)


class ObstacleGizmo(QGraphicsPolygonItem):
    """Visual gizmo indicating the blocking footprint of an obstacle prop."""

    def __init__(
        self,
        *,
        polygon: list[tuple[float, float]],
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize ObstacleGizmo.

        Args:
            polygon: Polygon vertices in item coordinates.
            parent: Optional parent graphics item.
        """
        super().__init__(parent)
        self.setZValue(15.0)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, False)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
        self.set_polygon(polygon=polygon)

    def set_polygon(self, *, polygon: list[tuple[float, float]]) -> None:
        """Update obstacle polygon coordinates.

        Args:
            polygon: List of (x, y) coordinates.
        """
        qpoly = QPolygonF([QPointF(x, y) for x, y in polygon])
        self.setPolygon(qpoly)

        # Style: Semi-transparent orange/amber with diagonal hatching
        fill_color = QColor(255, 140, 0, 90)
        self.setBrush(QBrush(fill_color, Qt.BrushStyle.BDiagPattern))
        self.setPen(QPen(QColor(255, 140, 0, 220), 1.5, Qt.PenStyle.DashLine))

    @override
    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionGraphicsItem,
        widget: QWidget | None = None,
    ) -> None:
        """Paint hatched obstacle polygon with anti-aliasing."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        super().paint(painter, option, widget)
        painter.restore()
