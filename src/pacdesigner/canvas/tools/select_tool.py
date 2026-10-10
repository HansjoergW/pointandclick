"""SelectTool providing standard selection, vertex dragging, and deletion."""

from typing import TYPE_CHECKING, override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem
from pacdesigner.canvas.items.walkbox_item import VertexHandleItem, WalkboxGraphicsItem
from pacdesigner.canvas.tools.base_tool import CanvasTool

if TYPE_CHECKING:
    from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
    from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene


class SelectTool(CanvasTool):
    """Tool handling item selection, vertex manipulation, panning, and vertex deletion."""

    def __init__(self) -> None:
        """Initialize SelectTool."""
        super().__init__()
        self._is_panning: bool = False
        self._last_pan_pos: QPointF = QPointF()

    @override
    def tool_id(self) -> str:
        """Return tool identifier."""
        return "select"

    @property
    def is_panning(self) -> bool:
        """Return True if panning gesture is currently active."""
        return self._is_panning

    @override
    def activate(self, *, view: "SceneCanvasView", scene: "SceneGraphicsScene") -> None:
        """Activate tool and set default arrow cursor."""
        super().activate(view=view, scene=scene)
        view.setCursor(Qt.CursorShape.ArrowCursor)

    @override
    def deactivate(self) -> None:
        """Deactivate tool and reset pan state."""
        self._is_panning = False
        super().deactivate()

    @override
    def mouse_press(self, *, event: QMouseEvent) -> bool:
        """Handle middle/right drag panning or fall back to view selection."""
        if not self._view or not self._scene:
            return False

        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton):
            self._is_panning = True
            self._last_pan_pos = event.position()
            self._view.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return True

        # Left click: check item hit and update DocumentContext selection
        scene_pos = self._view.mapToScene(event.position().toPoint())
        item = self._scene.itemAt(scene_pos, self._view.transform())

        # If clicked directly on a hotspot
        if isinstance(item, HotspotGraphicsItem):
            self._scene.context.set_selection(item_id=item.hotspot_id)
        elif isinstance(item, VertexHandleItem):
            parent = item.parentItem()
            if isinstance(parent, HotspotGraphicsItem):
                self._scene.context.set_selection(item_id=parent.hotspot_id)
            elif isinstance(parent, WalkboxGraphicsItem):
                self._scene.context.set_selection(item_id="walkbox")
        elif isinstance(item, WalkboxGraphicsItem):
            self._scene.context.set_selection(item_id="walkbox")
        elif item is None or item.zValue() <= 20.0:  # Background / Foreground pixmap or empty
            self._scene.context.set_selection(item_id=None)

        return False  # Let standard QGraphicsView dispatch handle dragging/selection

    @override
    def mouse_move(self, *, event: QMouseEvent) -> bool:
        """Handle viewport panning if active."""
        if self._is_panning and self._view:
            delta = event.position() - self._last_pan_pos
            self._last_pan_pos = event.position()
            h_bar = self._view.horizontalScrollBar()
            v_bar = self._view.verticalScrollBar()
            if h_bar and v_bar:
                h_bar.setValue(int(h_bar.value() - delta.x()))
                v_bar.setValue(int(v_bar.value() - delta.y()))
            event.accept()
            return True
        return False

    @override
    def mouse_release(self, *, event: QMouseEvent) -> bool:
        """Stop panning if middle/right mouse was released."""
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton) and self._is_panning:
            self._is_panning = False
            if self._view:
                self._view.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return True
        return False

    @override
    def key_press(self, *, event: QKeyEvent) -> bool:
        """Handle vertex deletion on Delete / Backspace key."""
        if not self._scene:
            return False

        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            return self._delete_selected_vertex()
        return False

    def _delete_selected_vertex(self) -> bool:
        """Delete vertex handle if currently selected, maintaining minimum 3 vertices."""
        if not self._scene:
            return False

        selected_items = self._scene.selectedItems()
        for item in selected_items:
            if isinstance(item, VertexHandleItem):
                parent = item.parentItem()
                idx = item.vertex_index
                if isinstance(parent, WalkboxGraphicsItem):
                    verts = parent.current_vertices
                    if len(verts) > 3:
                        verts.pop(idx)
                        game_coords = [self._scene.to_game_coords(x=vx, y=vy) for vx, vy in verts]
                        self._scene.context.update_walkbox_vertices(vertices=game_coords)
                        return True
                elif isinstance(parent, HotspotGraphicsItem):
                    verts = parent.current_polygon
                    if len(verts) > 3:
                        verts.pop(idx)
                        game_coords = [self._scene.to_game_coords(x=vx, y=vy) for vx, vy in verts]
                        self._scene.context.update_hotspot_polygon(hotspot_id=parent.hotspot_id, polygon=game_coords)
                        return True
        return False
