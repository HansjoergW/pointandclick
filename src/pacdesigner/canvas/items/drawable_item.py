"""DrawableGraphicsItem for static and stationary drawings with gizmos and drag interaction.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from pathlib import Path
from typing import override

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsSceneMouseEvent,
    QGraphicsSimpleTextItem,
    QStyleOptionGraphicsItem,
    QWidget,
)

from pacdesigner.canvas.items.gizmos.ground_pivot_gizmo import GroundPivotGizmo
from pacdesigner.canvas.items.gizmos.obstacle_gizmo import ObstacleGizmo


class DrawableGraphicsItem(QGraphicsRectItem):
    """Interactive visual representation of a scenery drawing in pacdesigner."""

    def __init__(
        self,
        *,
        drawing_id: str,
        draw_type: str,
        rect: QRectF,
        ground_pivot_pos: QPointF,
        base_pos: QPointF | None = None,
        image_path: Path | None = None,
        blocks_movement: bool = False,
        obstacle_polygon: list[tuple[float, float]] | None = None,
        on_selected: Callable[[str], None] | None = None,
        on_moved: Callable[[str, float, float], None] | None = None,
        on_committed: Callable[[str, float, float], None] | None = None,
        parent: QGraphicsItem | None = None,
    ) -> None:
        """Initialize DrawableGraphicsItem.

        Args:
            drawing_id: Unique drawing identifier.
            draw_type: Type of drawing (e.g. 'static_img_object', 'animated_sprite').
            rect: Bounding drawbox in scene coordinates.
            ground_pivot_pos: Ground pivot point in scene coordinates.
            base_pos: Visual base coordinate in scene coordinates.
            image_path: Optional resolved local path to image file.
            blocks_movement: Whether this drawing blocks character movement.
            obstacle_polygon: Polygon footprint in scene coordinates if blocking.
            on_selected: Callback when item is selected.
            on_moved: Callback when item is dragged (delta_x, delta_y).
            on_committed: Callback when drag finishes on mouse release.
            parent: Optional parent graphics item.
        """
        super().__init__(rect, parent)
        self._drawing_id: str = drawing_id
        self._draw_type: str = draw_type
        self._on_selected: Callable[[str], None] | None = on_selected
        self._on_moved: Callable[[str, float, float], None] | None = on_moved
        self._on_committed: Callable[[str, float, float], None] | None = on_committed

        self._pixmap: QPixmap | None = None
        if image_path is not None and image_path.exists():
            self._pixmap = QPixmap(str(image_path))

        self._blocks_movement: bool = blocks_movement
        self._drag_start_pos: QPointF | None = None
        self._total_delta: QPointF = QPointF(0.0, 0.0)

        # Visual styling for bounding drawbox
        self.setZValue(10.0)
        self.setPen(QPen(QColor(100, 180, 255, 180), 1.2, Qt.PenStyle.DashLine))
        self.setBrush(QBrush(QColor(100, 180, 255, 30)))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # ID label
        self._label = QGraphicsSimpleTextItem(f"[{drawing_id}]", self)
        font = QFont("sans-serif", 8)
        font.setBold(True)
        self._label.setFont(font)
        self._label.setBrush(QBrush(QColor(240, 240, 240, 230)))
        self._label.setPos(rect.topLeft() + QPointF(4.0, 2.0))
        self._label.setZValue(12.0)

        # Child gizmos
        self._ground_pivot_gizmo = GroundPivotGizmo(
            pivot_pos=ground_pivot_pos,
            base_pos=base_pos,
            parent=self,
        )

        self._obstacle_gizmo: ObstacleGizmo | None = None
        if self._blocks_movement and obstacle_polygon is not None:
            self._obstacle_gizmo = ObstacleGizmo(polygon=obstacle_polygon, parent=self)

    @property
    def drawing_id(self) -> str:
        """Return drawing identifier."""
        return self._drawing_id

    @property
    def draw_type(self) -> str:
        """Return drawing type string."""
        return self._draw_type

    @property
    def ground_pivot_gizmo(self) -> GroundPivotGizmo:
        """Return child ground pivot gizmo."""
        return self._ground_pivot_gizmo

    @property
    def obstacle_gizmo(self) -> ObstacleGizmo | None:
        """Return child obstacle gizmo."""
        return self._obstacle_gizmo

    def update_geometry_and_gizmos(
        self,
        *,
        rect: QRectF,
        ground_pivot_pos: QPointF,
        base_pos: QPointF | None = None,
        blocks_movement: bool = False,
        obstacle_polygon: list[tuple[float, float]] | None = None,
    ) -> None:
        """Update bounding rect, labels, and child gizmo coordinates.

        Args:
            rect: New bounding drawbox rect.
            ground_pivot_pos: New ground pivot position.
            base_pos: New base position.
            blocks_movement: Movement blocking flag.
            obstacle_polygon: Obstacle polygon coordinates if blocking.
        """
        self.prepareGeometryChange()
        self.setRect(rect)
        self._label.setPos(rect.topLeft() + QPointF(4.0, 2.0))
        self._ground_pivot_gizmo.update_positions(pivot_pos=ground_pivot_pos, base_pos=base_pos)

        self._blocks_movement = blocks_movement
        if self._blocks_movement and obstacle_polygon is not None:
            if self._obstacle_gizmo is None:
                self._obstacle_gizmo = ObstacleGizmo(polygon=obstacle_polygon, parent=self)
            else:
                self._obstacle_gizmo.set_polygon(polygon=obstacle_polygon)
                self._obstacle_gizmo.setVisible(True)
        elif self._obstacle_gizmo is not None:
            self._obstacle_gizmo.setVisible(False)
        self.update()

    @override
    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionGraphicsItem,
        widget: QWidget | None = None,
    ) -> None:
        """Paint pixmap inside rect and draw outline box."""
        painter.save()
        r = self.rect()

        # Render image texture if available
        if self._pixmap is not None and not self._pixmap.isNull():
            painter.drawPixmap(r.toRect(), self._pixmap)

        # Highlight outline when selected
        if self.isSelected():
            painter.setPen(QPen(QColor(255, 200, 0, 240), 2.0, Qt.PenStyle.SolidLine))
            painter.setBrush(QBrush(QColor(255, 200, 0, 40)))
        else:
            painter.setPen(self.pen())
            painter.setBrush(self.brush())

        painter.drawRect(r)
        painter.restore()

    @override
    def setSelected(self, selected: bool) -> None:
        """Handle selection change and notify callback."""
        super().setSelected(selected)
        if selected and self._on_selected is not None:
            self._on_selected(self._drawing_id)

    @override
    def mousePressEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Record drag start position if already selected via hierarchy tree."""
        if event.button() == Qt.MouseButton.LeftButton and self.isSelected():
            self._drag_start_pos = event.scenePos()
            self._total_delta = QPointF(0.0, 0.0)
            event.accept()
            return
        super().mousePressEvent(event)

    @override
    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Propagate movement delta during drag."""
        if self._drag_start_pos is not None:
            current_pos = event.scenePos()
            delta = current_pos - self._drag_start_pos
            self._total_delta += delta
            self._drag_start_pos = current_pos
            if self._on_moved is not None:
                self._on_moved(self._drawing_id, delta.x(), delta.y())
            event.accept()
            return
        super().mouseMoveEvent(event)

    @override
    def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        """Commit total delta on mouse release."""
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start_pos is not None:
            self._drag_start_pos = None
            if self._on_committed is not None and (self._total_delta.x() != 0.0 or self._total_delta.y() != 0.0):
                self._on_committed(self._drawing_id, self._total_delta.x(), self._total_delta.y())
            self._total_delta = QPointF(0.0, 0.0)
            event.accept()
            return
        super().mouseReleaseEvent(event)
