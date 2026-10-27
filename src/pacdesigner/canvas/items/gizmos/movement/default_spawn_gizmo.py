"""Default fallback spawn gizmo rendered for movement configs without custom editor guides.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from typing import override

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget

from pacframework.core.navigation.controllers.base import BaseMovementConfig


class DefaultSpawnGizmo(QGraphicsItem):
    """Fallback gizmo rendering a simple crosshair and spawn indicator."""

    def __init__(
        self,
        *,
        drawing_id: str,
        config: BaseMovementConfig,
        scene_height: float,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize default spawn fallback gizmo.

        Args:
            drawing_id: Identifier of the owner drawing entity.
            config: Movement configuration instance.
            scene_height: Scene height for inverted-Y coordinate translation.
            parent: Optional parent graphics item.
        """
        super().__init__(parent)
        self.drawing_id = drawing_id
        self._config = config
        self._scene_height = scene_height
        self._is_selected = True
        self._is_ghost_visible = False
        self._spawn_pos_qt = QPointF(0, 0)
        self.setZValue(30.0)
        self.update_geometry()

    def update_geometry(self) -> None:
        """Recalculate spawn position in Qt coordinates."""
        self.prepareGeometryChange()
        init_pos = self._config.get_initial_spawn_position()
        self._spawn_pos_qt = QPointF(init_pos.x, self._scene_height - init_pos.y)
        self.update()

    def set_selected(self, *, selected: bool) -> None:
        """Set whether gizmo is selected."""
        self._is_selected = selected
        self.setVisible(self._is_selected or self._is_ghost_visible)
        self.update()

    def set_ghost_visible(self, *, visible: bool) -> None:
        """Set ghost path visibility."""
        self._is_ghost_visible = visible
        self.setVisible(self._is_selected or self._is_ghost_visible)
        self.update()

    def translate_trajectory(self, *, delta_x: float, delta_y: float) -> None:
        """Translate trajectory (no-op or update if applicable)."""
        self.update_geometry()

    def as_graphics_item(self) -> QGraphicsItem:
        """Return self as QGraphicsItem."""
        return self

    def boundingRect(self) -> QRectF:
        """Return bounding rect around spawn position."""
        size = 24.0
        return QRectF(
            self._spawn_pos_qt.x() - size / 2.0,
            self._spawn_pos_qt.y() - size / 2.0,
            size,
            size,
        )

    @override  # type: ignore[misc]
    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionGraphicsItem,
        widget: QWidget | None = None,
    ) -> None:
        """Paint spawn crosshair and circle.

        Args:
            painter: Active QPainter instance.
            option: Style options.
            widget: Host widget.
        """
        del option, widget
        painter.save()
        color = QColor(255, 180, 50, 220) if self._is_selected else QColor(255, 180, 50, 90)
        pen = QPen(color, 1.5, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        x = self._spawn_pos_qt.x()
        y = self._spawn_pos_qt.y()
        radius = 8.0
        painter.drawEllipse(QPointF(x, y), radius, radius)
        painter.drawLine(QPointF(x - 12.0, y), QPointF(x + 12.0, y))
        painter.drawLine(QPointF(x, y - 12.0), QPointF(x, y + 12.0))
        painter.restore()
