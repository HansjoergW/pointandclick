"""SceneCanvasView providing smooth middle-drag panning and cursor-centered wheel zoom.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from typing import override

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent, QPainter, QWheelEvent
from PySide6.QtWidgets import QGraphicsView, QWidget

from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.canvas.tools.hotspot_creation_tool import HotspotCreationTool
from pacdesigner.canvas.tools.select_tool import SelectTool
from pacdesigner.canvas.tools.tool_manager import ToolManager
from pacdesigner.canvas.tools.vertex_tool import AddVertexTool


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

        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Initialize ToolManager and default tools
        self._tool_manager = ToolManager(view=self, scene=scene)
        self._tool_manager.register_tool(tool=SelectTool())
        self._tool_manager.register_tool(tool=AddVertexTool())
        self._tool_manager.register_tool(tool=HotspotCreationTool())
        self._tool_manager.set_active_tool(tool_id="select")

    @property
    def is_panning(self) -> bool:
        """Return True if active SelectTool is currently panning."""
        active = self._tool_manager.active_tool
        if isinstance(active, SelectTool):
            return active.is_panning
        return False

    @property
    def tool_manager(self) -> ToolManager:
        """Get the ToolManager instance."""
        return self._tool_manager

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
        """Forward mouse press to active tool before falling back to default view handling."""
        if self._tool_manager.handle_mouse_press(event=event):
            return
        super().mousePressEvent(event)

    @override
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """Forward mouse move to active tool before falling back to default view handling."""
        if self._tool_manager.handle_mouse_move(event=event):
            return
        super().mouseMoveEvent(event)

    @override
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """Forward mouse release to active tool before falling back to default view handling."""
        if self._tool_manager.handle_mouse_release(event=event):
            return
        super().mouseReleaseEvent(event)

    @override
    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Forward key press to active tool before falling back to default view handling."""
        if self._tool_manager.handle_key_press(event=event):
            return
        super().keyPressEvent(event)
