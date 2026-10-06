"""SceneCanvasView providing smooth middle-drag panning and cursor-centered wheel zoom."""

from typing import override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QMouseEvent, QPainter, QWheelEvent
from PySide6.QtWidgets import QGraphicsView, QWidget

from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene


class SceneCanvasView(QGraphicsView):
    """Interactive viewport canvas for 2D Point & Click scene editing."""

    ZOOM_FACTOR: float = 1.15
    MIN_ZOOM: float = 0.2
    MAX_ZOOM: float = 10.0

    def __init__(self, *, scene: SceneGraphicsScene, parent: QWidget | None = None) -> None:
        """Initialize SceneCanvasView.

        Args:
            scene: SceneGraphicsScene instance.
            parent: Parent QWidget.
        """
        super().__init__(scene, parent)
        self._current_zoom: float = 1.0
        self._is_panning: bool = False
        self._last_pan_pos: QPointF = QPointF()

        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    @property
    def current_zoom(self) -> float:
        """Get current zoom level."""
        return self._current_zoom

    def zoom_to_fit(self) -> None:
        """Fit scene rectangle completely inside viewport while preserving aspect ratio."""
        rect = self.scene().sceneRect()
        if not rect.isEmpty():
            self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
            # Synchronize internal zoom factor approximation
            current_transform = self.transform()
            self._current_zoom = current_transform.m11()

    @override
    def wheelEvent(self, event: QWheelEvent) -> None:
        """Handle zoom centered on cursor."""
        angle_delta = event.angleDelta().y()
        if angle_delta == 0:
            return

        factor = self.ZOOM_FACTOR if angle_delta > 0 else 1.0 / self.ZOOM_FACTOR
        new_zoom = self._current_zoom * factor

        if self.MIN_ZOOM <= new_zoom <= self.MAX_ZOOM:
            self._current_zoom = new_zoom
            self.scale(factor, factor)

        event.accept()

    @override
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Handle middle or right click to start panning."""
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton):
            self._is_panning = True
            self._last_pan_pos = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    @override
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """Handle middle or right drag panning."""
        if self._is_panning:
            delta = event.position() - self._last_pan_pos
            self._last_pan_pos = event.position()
            h_bar = self.horizontalScrollBar()
            v_bar = self.verticalScrollBar()
            if h_bar and v_bar:
                h_bar.setValue(int(h_bar.value() - delta.x()))
                v_bar.setValue(int(v_bar.value() - delta.y()))
            event.accept()
            return
        super().mouseMoveEvent(event)

    @override
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """Handle mouse release to stop panning."""
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton) and self._is_panning:
            self._is_panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)
