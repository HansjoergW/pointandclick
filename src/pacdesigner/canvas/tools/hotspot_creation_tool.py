"""HotspotCreationTool for drawing new hotspot polygons directly on the canvas.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from typing import TYPE_CHECKING, override

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsPolygonItem

from pacdesigner.canvas.tools.base_tool import CanvasTool
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import HotspotModel

if TYPE_CHECKING:
    from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
    from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene


class HotspotCreationTool(CanvasTool):
    """Tool allowing the user to click points on the canvas to outline a new hotspot."""

    def __init__(self) -> None:
        """Initialize HotspotCreationTool."""
        super().__init__()
        self._points: list[tuple[float, float]] = []
        self._preview_item: QGraphicsPolygonItem | None = None

    @override
    def tool_id(self) -> str:
        """Return the unique string identifier for the hotspot creation tool."""
        return "create_hotspot"

    @property
    def current_points(self) -> list[tuple[float, float]]:
        """Get current in-flight polygon vertices in Qt coordinates."""
        return list(self._points)

    @override
    def activate(self, *, view: "SceneCanvasView", scene: "SceneGraphicsScene") -> None:
        """Set crosshair cursor on tool activation."""
        super().activate(view=view, scene=scene)
        view.setCursor(Qt.CursorShape.CrossCursor)
        self._init_preview_item()

    @override
    def deactivate(self) -> None:
        """Clean up in-flight points and preview item adhering to CDE-QT6-006."""
        self._cleanup_preview()
        super().deactivate()

    @override
    def mouse_press(self, *, event: QMouseEvent) -> bool:
        """Append vertex point or finalize polygon on double-click."""
        if not self._view or not self._scene:
            return False

        if event.button() == Qt.MouseButton.LeftButton:
            scene_pos = self._view.mapToScene(event.position().toPoint())
            pt = (scene_pos.x(), scene_pos.y())
            self._points.append(pt)
            self._update_preview()
            event.accept()
            return True

        if event.button() == Qt.MouseButton.RightButton:
            # Cancel current creation
            self.reset()
            event.accept()
            return True

        return False

    @override
    def mouse_move(self, *, event: QMouseEvent) -> bool:
        """Update rubberband preview line to current cursor position."""
        if not self._view or not self._scene or not self._points:
            return False

        scene_pos = self._view.mapToScene(event.position().toPoint())
        preview_coords = [*self._points, (scene_pos.x(), scene_pos.y())]
        self._update_preview_coords(coords=preview_coords)
        return True

    @override
    def key_press(self, *, event: QKeyEvent) -> bool:
        """Finalize on Enter/Return, or cancel on Escape."""
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if len(self._points) >= 3:
                self._finalize_hotspot()
                return True
        elif event.key() == Qt.Key.Key_Escape:
            self.reset()
            return True
        return False

    def reset(self) -> None:
        """Reset currently collected points and clear preview overlay."""
        self._points.clear()
        if self._preview_item:
            self._preview_item.setPolygon(QPolygonF())

    def _init_preview_item(self) -> None:
        """Initialize temporary non-persistent preview item in graphics scene."""
        if not self._scene:
            return
        if self._preview_item is None:
            self._preview_item = QGraphicsPolygonItem()
            pen = QPen(QColor(255, 165, 0, 240), 2.0, Qt.PenStyle.DashLine)
            self._preview_item.setPen(pen)
            self._preview_item.setZValue(40.0)
            self._scene.addItem(self._preview_item)

    def _update_preview(self) -> None:
        """Update preview item geometry with currently collected points."""
        self._update_preview_coords(coords=self._points)

    def _update_preview_coords(self, *, coords: list[tuple[float, float]]) -> None:
        """Set polygon coordinates on preview item."""
        if self._preview_item:
            poly = QPolygonF([QPointF(x, y) for x, y in coords])
            self._preview_item.setPolygon(poly)

    def _cleanup_preview(self) -> None:
        """Remove preview graphics item from scene."""
        self._points.clear()
        if self._preview_item and self._scene:
            self._scene.removeItem(self._preview_item)
            self._preview_item = None

    def _finalize_hotspot(self) -> None:
        """Create new HotspotModel in DocumentContext and reset tool state."""
        if not self._scene or len(self._points) < 3:
            return

        game_coords = [self._scene.to_game_coords(x=x, y=y) for x, y in self._points]
        points = [Point(x=x, y=y) for x, y in game_coords]

        # Generate a unique hotspot ID
        existing_ids = {hs.id for hs in self._scene.context.scene.hotspots}
        idx = 1
        new_id = f"hotspot_{idx}"
        while new_id in existing_ids:
            idx += 1
            new_id = f"hotspot_{idx}"

        new_hotspot = HotspotModel(
            id=new_id,
            name=f"New Hotspot {idx}",
            polygon=Polygon(vertices=points),
            actions={},
        )
        self._scene.context.add_hotspot(hotspot=new_hotspot)
        self._scene.context.set_selection(item_id=new_id)
        self.reset()
