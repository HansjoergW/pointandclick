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

        if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down):
            return self._nudge_selected_vertices(event=event)

        return False

    def _calculate_nudge_delta(self, *, event: QKeyEvent) -> tuple[float, float]:
        """Calculate (dx, dy) in Qt scene coordinates from arrow key event."""
        step = 10.0 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else 1.0
        raw_key = event.key()
        delta_map: dict[int, tuple[float, float]] = {
            int(Qt.Key.Key_Left): (-step, 0.0),
            int(Qt.Key.Key_Right): (step, 0.0),
            int(Qt.Key.Key_Up): (0.0, -step),
            int(Qt.Key.Key_Down): (0.0, step),
        }
        return delta_map.get(raw_key, (0.0, 0.0))

    def _nudge_handles(
        self,
        *,
        handles: list[VertexHandleItem],
        dx: float,
        dy: float,
        target_type: str,
        target_id: str | None = None,
    ) -> None:
        """Apply nudge offset to a group of vertex handles and push command."""
        if not self._scene or not handles:
            return

        from pacdesigner.commands.vertex_commands import MoveMultipleVerticesCommand

        displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
        for h in handles:
            cur_pos = h.pos()
            new_pos = QPointF(cur_pos.x() + dx, cur_pos.y() + dy)
            og = self._scene.to_game_coords(x=cur_pos.x(), y=cur_pos.y())
            ng = self._scene.to_game_coords(x=new_pos.x(), y=new_pos.y())
            displacements.append((h.vertex_index, og, ng))
            h.setPos(new_pos)

        text = "Nudge Walkbox Vertices" if target_type == "walkbox" else f"Nudge Hotspot {target_id} Vertices"
        cmd = MoveMultipleVerticesCommand(
            context=self._scene.context,
            target_type=target_type,
            target_id=target_id,
            displacements=displacements,
            text=text,
        )
        self._scene.context.push_command(command=cmd)

    def _nudge_selected_vertices(self, *, event: QKeyEvent) -> bool:
        """Nudge selected vertex handles by 1.0 (or 10.0 with Shift) in scene coordinates."""
        if not self._scene:
            return False

        selected_handles = [h for h in self._scene.selectedItems() if isinstance(h, VertexHandleItem)]
        if not selected_handles:
            return False

        dx, dy = self._calculate_nudge_delta(event=event)
        if dx == 0.0 and dy == 0.0:
            return False

        # Group handles by target type/id
        walkbox_handles: list[VertexHandleItem] = []
        hotspot_handles: dict[str, list[VertexHandleItem]] = {}

        for h in selected_handles:
            parent = h.parentItem()
            if isinstance(parent, WalkboxGraphicsItem):
                walkbox_handles.append(h)
            elif isinstance(parent, HotspotGraphicsItem):
                hotspot_handles.setdefault(parent.hotspot_id, []).append(h)

        if walkbox_handles:
            self._nudge_handles(handles=walkbox_handles, dx=dx, dy=dy, target_type="walkbox")

        for hs_id, handles in hotspot_handles.items():
            self._nudge_handles(handles=handles, dx=dx, dy=dy, target_type="hotspot", target_id=hs_id)

        return True

    def _delete_selected_vertex(self) -> bool:
        """Delete vertex handle if currently selected, maintaining minimum 3 vertices."""
        if not self._scene:
            return False

        from pacdesigner.commands.vertex_commands import DeleteVertexCommand

        selected_items = self._scene.selectedItems()
        for item in selected_items:
            if isinstance(item, VertexHandleItem):
                parent = item.parentItem()
                idx = item.vertex_index
                if isinstance(parent, WalkboxGraphicsItem):
                    verts = parent.current_vertices
                    if len(verts) > 3:
                        del_qt = verts[idx]
                        del_game = self._scene.to_game_coords(x=del_qt[0], y=del_qt[1])
                        cmd = DeleteVertexCommand(
                            context=self._scene.context,
                            target_type="walkbox",
                            index=idx,
                            deleted_coord=del_game,
                        )
                        self._scene.context.push_command(command=cmd)
                        return True
                elif isinstance(parent, HotspotGraphicsItem):
                    verts = parent.current_polygon
                    if len(verts) > 3:
                        del_qt = verts[idx]
                        del_game = self._scene.to_game_coords(x=del_qt[0], y=del_qt[1])
                        cmd = DeleteVertexCommand(
                            context=self._scene.context,
                            target_type="hotspot",
                            target_id=parent.hotspot_id,
                            index=idx,
                            deleted_coord=del_game,
                        )
                        self._scene.context.push_command(command=cmd)
                        return True
        return False
