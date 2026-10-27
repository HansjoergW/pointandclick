"""AddVertexTool allowing inserting vertices on walkbox and hotspot polygon edges.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

import math
from typing import TYPE_CHECKING, override

from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem
from pacdesigner.canvas.items.walkbox_item import WalkboxGraphicsItem
from pacdesigner.canvas.tools.base_tool import CanvasTool

if TYPE_CHECKING:
    from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
    from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene


class AddVertexTool(CanvasTool):
    """Tool that detects edge proximity on active or clicked polygons and inserts a vertex."""

    DETECTION_THRESHOLD: float = 12.0  # pixels in scene coordinates

    @override
    def tool_id(self) -> str:
        """Return the unique string identifier for the vertex insertion tool."""
        return "add_vertex"

    @override
    def activate(self, *, view: "SceneCanvasView", scene: "SceneGraphicsScene") -> None:
        """Set crosshair cursor on tool activation."""
        super().activate(view=view, scene=scene)
        view.setCursor(Qt.CursorShape.CrossCursor)

    @override
    def mouse_press(self, *, event: QMouseEvent) -> bool:
        """Find closest polygon edge and insert vertex at projected point."""
        if not self._view or not self._scene or event.button() != Qt.MouseButton.LeftButton:
            return False

        scene_pos = self._view.mapToScene(event.position().toPoint())
        click_pt = (scene_pos.x(), scene_pos.y())

        # Check walkbox first if selected or visible
        selected_id = self._scene.context.selected_item_id

        if (
            selected_id == "walkbox"
            and self._scene.walkbox_item
            and self._try_insert_on_polygon(
                item=self._scene.walkbox_item,
                click_pt=click_pt,
            )
        ):
            event.accept()
            return True

        # Check currently selected hotspot if any
        if selected_id and selected_id in self._scene.hotspot_items:
            hs_item = self._scene.hotspot_items[selected_id]
            if self._try_insert_on_polygon(
                item=hs_item,
                click_pt=click_pt,
            ):
                event.accept()
                return True

        # If not selected or missed selected item, try all hotspots
        for hs_item in self._scene.hotspot_items.values():
            if self._try_insert_on_polygon(
                item=hs_item,
                click_pt=click_pt,
            ):
                self._scene.context.set_selection(item_id=hs_item.hotspot_id)
                event.accept()
                return True

        # Finally try walkbox if not already checked
        if (
            selected_id != "walkbox"
            and self._scene.walkbox_item
            and self._try_insert_on_polygon(
                item=self._scene.walkbox_item,
                click_pt=click_pt,
            )
        ):
            self._scene.context.set_selection(item_id="walkbox")
            event.accept()
            return True

        return False

    def _try_insert_on_polygon(
        self,
        *,
        item: WalkboxGraphicsItem | HotspotGraphicsItem,
        click_pt: tuple[float, float],
    ) -> bool:
        """Check distance to each edge of item polygon, insert vertex if within threshold."""
        if not self._scene:
            return False

        vertices = item.current_vertices if isinstance(item, WalkboxGraphicsItem) else item.current_polygon
        if len(vertices) < 3:
            return False

        best_dist = float("inf")
        best_index = -1
        best_proj = (0.0, 0.0)

        n = len(vertices)
        for i in range(n):
            p1 = vertices[i]
            p2 = vertices[(i + 1) % n]
            dist, proj = self._point_to_segment_distance(pt=click_pt, seg_start=p1, seg_end=p2)
            if dist < best_dist:
                best_dist = dist
                best_index = i
                best_proj = proj

        if best_dist <= self.DETECTION_THRESHOLD and best_index >= 0:
            new_vertices = list(vertices)
            new_vertices.insert(best_index + 1, best_proj)

            game_coords = [self._scene.to_game_coords(x=x, y=y) for x, y in new_vertices]
            if isinstance(item, WalkboxGraphicsItem):
                self._scene.context.update_walkbox_vertices(vertices=game_coords)
            else:
                self._scene.context.update_hotspot_polygon(hotspot_id=item.hotspot_id, polygon=game_coords)
            return True

        return False

    @staticmethod
    def _point_to_segment_distance(
        *,
        pt: tuple[float, float],
        seg_start: tuple[float, float],
        seg_end: tuple[float, float],
    ) -> tuple[float, tuple[float, float]]:
        """Calculate minimum distance from pt to line segment [seg_start, seg_end] and projected point."""
        px, py = pt
        x1, y1 = seg_start
        x2, y2 = seg_end

        dx = x2 - x1
        dy = y2 - y1
        length_sq = dx * dx + dy * dy

        if length_sq == 0.0:
            dist = math.hypot(px - x1, py - y1)
            return dist, (x1, y1)

        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length_sq))
        proj_x = x1 + t * dx
        proj_y = y1 + t * dy
        dist = math.hypot(px - proj_x, py - proj_y)
        return dist, (proj_x, proj_y)
