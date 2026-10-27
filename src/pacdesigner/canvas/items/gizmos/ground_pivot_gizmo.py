"""GroundPivotGizmo rendering anchor crosshair/marker and altitude guide on the ground plane.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from typing import override

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsSceneMouseEvent,
    QStyleOptionGraphicsItem,
    QWidget,
)


class GroundPivotGizmo(QGraphicsItem):
    """Visual gizmo indicating the ground pivot ("Nullpunkt") of an entity or drawing."""

    RADIUS: float = 6.0

    def __init__(
        self,
        *,
        pivot_pos: QPointF,
        base_pos: QPointF | None = None,
        on_offset_changed: Callable[[float], None] | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize GroundPivotGizmo.

        Args:
            pivot_pos: Position of the ground pivot in item (or parent) coordinates.
            base_pos: Optional visual base/origin position for rendering an altitude stem.
            on_offset_changed: Callback when pivot position is dragged interactively.
            parent: Optional parent graphics item.
        """
        super().__init__(parent)
        self._pivot_pos: QPointF = QPointF(pivot_pos)
        self._base_pos: QPointF | None = QPointF(base_pos) if base_pos is not None else None
        self._on_offset_changed: Callable[[float], None] | None = on_offset_changed
        self._drag_start_pos: QPointF | None = None

        self.setZValue(50.0)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, False)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)

    @property
    def pivot_pos(self) -> QPointF:
        """Return the current ground pivot position."""
        return self._pivot_pos

    def update_positions(self, *, pivot_pos: QPointF, base_pos: QPointF | None = None) -> None:
        """Update pivot and base positions.

        Args:
            pivot_pos: New ground pivot position.
            base_pos: Optional new base position for altitude stem.
        """
        self.prepareGeometryChange()
        self._pivot_pos = QPointF(pivot_pos)
        self._base_pos = QPointF(base_pos) if base_pos is not None else None
        self.update()

    @override
    def boundingRect(self) -> QRectF:
        """Calculate bounding rectangle enclosing crosshair and altitude stem."""
        r = self.RADIUS + 3.0
        rect = QRectF(self._pivot_pos.x() - r, self._pivot_pos.y() - r, 2 * r, 2 * r)
        if self._base_pos is not None:
            base_rect = QRectF(self._base_pos.x() - 2.0, self._base_pos.y() - 2.0, 4.0, 4.0)
            rect = rect.united(base_rect)
        return rect.adjusted(-2.0, -2.0, 2.0, 2.0)

    @override
    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionGraphicsItem,
        widget: QWidget | None = None,
    ) -> None:
        """Paint crosshair, anchor dot, and vertical altitude stem."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw altitude stem if base_pos exists and is vertically separated
        if self._base_pos is not None and abs(self._base_pos.y() - self._pivot_pos.y()) > 1.0:
            stem_pen = QPen(QColor(0, 230, 255, 180), 1.5, Qt.PenStyle.DashLine)
            painter.setPen(stem_pen)
            painter.drawLine(self._base_pos, self._pivot_pos)

        # Draw outer circle
        r = self.RADIUS
        outer_pen = QPen(QColor(0, 230, 255, 230), 1.5)
        painter.setPen(outer_pen)
        painter.setBrush(QBrush(QColor(0, 180, 220, 80)))
        painter.drawEllipse(self._pivot_pos, r, r)

        # Draw crosshair lines
        line_pen = QPen(QColor(255, 255, 255, 240), 1.2)
        painter.setPen(line_pen)
        painter.drawLine(
            QPointF(self._pivot_pos.x() - r - 2.0, self._pivot_pos.y()),
            QPointF(self._pivot_pos.x() + r + 2.0, self._pivot_pos.y()),
        )
        painter.drawLine(
            QPointF(self._pivot_pos.x(), self._pivot_pos.y() - r - 2.0),
            QPointF(self._pivot_pos.x(), self._pivot_pos.y() + r + 2.0),
        )

        # Draw center point
        painter.setBrush(QBrush(QColor(255, 255, 255, 255)))
        painter.drawEllipse(self._pivot_pos, 1.8, 1.8)

        painter.restore()

    @override
    def mousePressEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Record drag start position."""
        if self._on_offset_changed is not None and event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = event.pos()
            event.accept()
            return
        super().mousePressEvent(event)

    @override
    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Handle vertical dragging to calibrate ground offset."""
        if self._drag_start_pos is not None and self._on_offset_changed is not None:
            delta_y = event.pos().y() - self._drag_start_pos.y()
            self._on_offset_changed(delta_y)
            event.accept()
            return
        super().mouseMoveEvent(event)

    @override
    def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Clear drag state."""
        self._drag_start_pos = None
        super().mouseReleaseEvent(event)
