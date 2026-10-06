"""SceneGraphicsScene managing background pixmap, walkbox, and hotspot graphics items."""

from pathlib import Path

from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem
from pacdesigner.canvas.items.walkbox_item import WalkboxGraphicsItem
from pacdesigner.state.document_context import DocumentContext


class SceneGraphicsScene(QGraphicsScene):
    """Custom graphics scene synchronized with DocumentContext."""

    def __init__(self, *, context: DocumentContext) -> None:
        """Initialize scene with DocumentContext.

        Args:
            context: Document state manager.
        """
        super().__init__()
        self._context: DocumentContext = context
        self._bg_item: QGraphicsPixmapItem = QGraphicsPixmapItem()
        self._fg_item: QGraphicsPixmapItem = QGraphicsPixmapItem()
        self.addItem(self._bg_item)
        self.addItem(self._fg_item)
        self._bg_item.setZValue(0.0)
        self._fg_item.setZValue(30.0)

        self._scene_height: float = 720.0  # Default fallback height

        self._walkbox_item: WalkboxGraphicsItem | None = None
        self._hotspot_items: dict[str, HotspotGraphicsItem] = {}

        self._context.subscribe_scene_changed(callback=self.rebuild_scene_items)
        self._context.subscribe_selection_changed(callback=lambda item_id: self.sync_selection(item_id=item_id))
        self.rebuild_scene_items()

    @property
    def scene_height(self) -> float:
        """Get the reference scene height for coordinate inversion."""
        return self._scene_height

    def to_qt_coords(self, *, x: float, y: float) -> tuple[float, float]:
        """Convert game coordinates (origin bottom-left, Y up) to Qt scene (origin top-left, Y down)."""
        return x, self._scene_height - y

    def to_game_coords(self, *, x: float, y: float) -> tuple[float, float]:
        """Convert Qt scene coordinates (origin top-left, Y down) to game space (origin bottom-left, Y up)."""
        return x, self._scene_height - y

    def rebuild_scene_items(self) -> None:
        """Clear and recreate graphic items from current document scene."""
        scene_model = self._context.scene

        # Load background pixmap if path is valid
        bg_path_str = scene_model.scenery.background_image
        if bg_path_str:
            resolved_bg = self._context.resolve_asset_path(relative_path=bg_path_str)
            if resolved_bg and resolved_bg.exists():
                pix = QPixmap(str(resolved_bg))
                self._bg_item.setPixmap(pix)
                self.setSceneRect(self._bg_item.boundingRect())
                self._scene_height = float(pix.height()) if pix.height() > 0 else 720.0

        # Load foreground pixmap if present
        fg_path_str = scene_model.scenery.foreground_image
        if fg_path_str:
            resolved_fg = self._context.resolve_asset_path(relative_path=fg_path_str)
            if resolved_fg and resolved_fg.exists():
                self._fg_item.setPixmap(QPixmap(str(resolved_fg)))
            else:
                self._fg_item.setPixmap(QPixmap())
        else:
            self._fg_item.setPixmap(QPixmap())

        # Build Walkbox in Qt coordinates
        wb_coords = [self.to_qt_coords(x=v.x, y=v.y) for v in scene_model.player.walkbox.vertices]
        if self._walkbox_item is None:
            self._walkbox_item = WalkboxGraphicsItem(
                vertices=wb_coords,
                on_vertices_changed=lambda coords: self._on_walkbox_vertices_changed(vertices=coords),
            )
            self.addItem(self._walkbox_item)
        else:
            self._walkbox_item.set_vertices(vertices=wb_coords)

        # Build Hotspots in Qt coordinates
        existing_ids = set(self._hotspot_items.keys())
        current_ids = {hs.id for hs in scene_model.hotspots}

        for dead_id in existing_ids - current_ids:
            item = self._hotspot_items.pop(dead_id)
            self.removeItem(item)

        for hs in scene_model.hotspots:
            poly_coords = (
                [self.to_qt_coords(x=v.x, y=v.y) for v in hs.polygon.vertices]
                if hs.polygon and hs.polygon.vertices
                else []
            )
            if hs.id in self._hotspot_items:
                self._hotspot_items[hs.id].set_polygon(polygon=poly_coords)
            else:
                item = HotspotGraphicsItem(
                    hotspot_id=hs.id,
                    name=hs.name,
                    polygon=poly_coords,
                    on_selected=lambda h_id: self._on_hotspot_selected(hotspot_id=h_id),
                    on_polygon_changed=lambda h_id, coords: self._on_hotspot_polygon_changed(
                        hotspot_id=h_id, coords=coords
                    ),
                )
                self.addItem(item)
                self._hotspot_items[hs.id] = item

    def sync_selection(self, *, item_id: str | None) -> None:
        """Synchronize selection state from DocumentContext."""
        for hs_id, item in self._hotspot_items.items():
            item.setSelected(hs_id == item_id)

    def _on_walkbox_vertices_changed(self, *, vertices: list[tuple[float, float]]) -> None:
        """Handle walkbox vertex move, converting Qt coords back to game coords."""
        game_coords = [self.to_game_coords(x=vx, y=vy) for vx, vy in vertices]
        self._context.update_walkbox_vertices(vertices=game_coords)

    def _on_hotspot_selected(self, *, hotspot_id: str) -> None:
        """Handle hotspot click selection."""
        self._context.set_selection(item_id=hotspot_id)

    def _on_hotspot_polygon_changed(self, *, hotspot_id: str, coords: list[tuple[float, float]]) -> None:
        """Handle hotspot reposition/resize, converting Qt coords back to game coords."""
        game_coords = [self.to_game_coords(x=px, y=py) for px, py in coords]
        self._context.update_hotspot_polygon(hotspot_id=hotspot_id, polygon=game_coords)
