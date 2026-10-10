"""SceneGraphicsScene managing background pixmap, walkbox, and hotspot graphics items."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem
from pacdesigner.canvas.items.walkbox_item import WalkboxGraphicsItem
from pacdesigner.commands.vertex_commands import (
    MoveHotspotVertexCommand,
    MovePolygonCommand,
    MoveWalkboxVertexCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneModel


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
        self._fg_item.setZValue(20.0)

        self._scene_height: float = 720.0  # Default fallback height

        self._walkbox_item: WalkboxGraphicsItem | None = None
        self._hotspot_items: dict[str, HotspotGraphicsItem] = {}

        self._context.scene_loaded.connect(self.rebuild_scene_items)
        self._context.selection_changed.connect(lambda item_id: self.sync_selection(item_id=item_id))
        self._context.layer_visibility_changed.connect(
            lambda layer, visible: self.set_layer_visible(layer=layer, visible=visible)
        )
        self._context.walkbox_changed.connect(self._on_context_walkbox_changed)
        self._context.hotspot_changed.connect(lambda hs_id: self._on_context_hotspot_changed(hotspot_id=hs_id))
        self.rebuild_scene_items()

    @property
    def context(self) -> DocumentContext:
        """Get the bound DocumentContext."""
        return self._context

    @property
    def walkbox_item(self) -> WalkboxGraphicsItem | None:
        """Get the WalkboxGraphicsItem if present."""
        return self._walkbox_item

    @property
    def hotspot_items(self) -> dict[str, HotspotGraphicsItem]:
        """Get the active HotspotGraphicsItem map."""
        return self._hotspot_items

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
        target_w, target_h = self._context.target_dimensions
        self._scene_height = float(target_h)

        self._load_background_layer(path_str=scene_model.scenery.background_image, target_w=target_w, target_h=target_h)
        self._load_foreground_layer(path_str=scene_model.scenery.foreground_image, target_w=target_w, target_h=target_h)
        self._update_walkbox_item(scene_model=scene_model)
        self._update_hotspot_items(scene_model=scene_model)
        self._sync_all_layer_visibilities()

    def _sync_all_layer_visibilities(self) -> None:
        """Apply current visibility states from DocumentContext to all layers."""
        self.set_layer_visible(layer="background", visible=self._context.get_layer_visible(layer="background"))
        self.set_layer_visible(layer="foreground", visible=self._context.get_layer_visible(layer="foreground"))
        self.set_layer_visible(layer="walkbox", visible=self._context.get_layer_visible(layer="walkbox"))
        self.set_layer_visible(layer="hotspots", visible=self._context.get_layer_visible(layer="hotspots"))

    def set_layer_visible(self, *, layer: str, visible: bool) -> None:
        """Toggle visibility of a scene layer.

        Args:
            layer: Name of layer ('background', 'foreground', 'walkbox', 'hotspots').
            visible: Whether the layer is visible.
        """
        canonical_layer = layer.lower()
        if canonical_layer == "background":
            self._bg_item.setVisible(visible)
        elif canonical_layer == "foreground":
            self._fg_item.setVisible(visible)
        elif canonical_layer == "walkbox":
            if self._walkbox_item is not None:
                self._walkbox_item.setVisible(visible)
        elif canonical_layer in ("hotspots", "hotspots_group"):
            for item in self._hotspot_items.values():
                item.setVisible(visible)

    def _resolve_scaled_pixmap(self, *, path_str: str | None, target_w: int, target_h: int) -> QPixmap:
        """Resolve and scale an image asset to the target dimensions."""
        if not path_str:
            return QPixmap()
        resolved_path = self._context.resolve_asset_path(relative_path=path_str)
        if not resolved_path or not resolved_path.exists():
            return QPixmap()
        pix = QPixmap(str(resolved_path))
        if pix.isNull():
            return pix
        return pix.scaled(
            target_w,
            target_h,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _load_background_layer(self, *, path_str: str | None, target_w: int, target_h: int) -> None:
        """Load and scale the background layer."""
        pixmap = self._resolve_scaled_pixmap(path_str=path_str, target_w=target_w, target_h=target_h)
        self._bg_item.setPixmap(pixmap)
        self.setSceneRect(0, 0, target_w, target_h)

    def _load_foreground_layer(self, *, path_str: str | None, target_w: int, target_h: int) -> None:
        """Load and scale the foreground layer."""
        pixmap = self._resolve_scaled_pixmap(path_str=path_str, target_w=target_w, target_h=target_h)
        self._fg_item.setPixmap(pixmap)

    def _update_walkbox_item(self, *, scene_model: SceneModel) -> None:
        """Update or create walkbox item with Qt coordinates."""
        wb_coords = [self.to_qt_coords(x=v.x, y=v.y) for v in scene_model.player.walkbox.vertices]
        if self._walkbox_item is None:
            self._walkbox_item = WalkboxGraphicsItem(
                vertices=wb_coords,
                on_vertices_changed=lambda coords: self._on_walkbox_vertices_changed(vertices=coords),
                on_vertex_committed=lambda idx, p_old, p_new: self._on_walkbox_vertex_committed(
                    index=idx, old_qt=p_old, new_qt=p_new
                ),
            )
            self.addItem(self._walkbox_item)
        else:
            self._walkbox_item.set_vertices(vertices=wb_coords)

    def _update_hotspot_items(self, *, scene_model: SceneModel) -> None:
        """Update or create hotspot items with Qt coordinates."""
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
                    on_polygon_committed=lambda h_id, old_c, new_c: self._on_hotspot_polygon_committed(
                        hotspot_id=h_id, old_qt=old_c, new_qt=new_c
                    ),
                    on_vertex_committed=lambda h_id, idx, old_p, new_p: self._on_hotspot_vertex_committed(
                        hotspot_id=h_id, index=idx, old_qt=old_p, new_qt=new_p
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

    def _on_walkbox_vertex_committed(
        self,
        *,
        index: int,
        old_qt: tuple[float, float],
        new_qt: tuple[float, float],
    ) -> None:
        """Push reversible MoveWalkboxVertexCommand or MoveMultipleVerticesCommand on mouse release."""
        from pacdesigner.canvas.items.walkbox_item import VertexHandleItem
        from pacdesigner.commands.vertex_commands import MoveMultipleVerticesCommand

        # Check if multiple walkbox handles were moved together
        selected_handles = [h for h in self.selectedItems() if isinstance(h, VertexHandleItem)]
        moved_handles = [h for h in selected_handles if h._drag_start_pos is not None and h.pos() != h._drag_start_pos]

        if len(moved_handles) > 1:
            displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
            for h in moved_handles:
                start_p = h._drag_start_pos
                if start_p is not None:
                    og = self.to_game_coords(x=start_p.x(), y=start_p.y())
                    ng = self.to_game_coords(x=h.pos().x(), y=h.pos().y())
                    displacements.append((h.vertex_index, og, ng))
                    h._drag_start_pos = None  # Consume to prevent duplicate commands
            cmd = MoveMultipleVerticesCommand(
                context=self._context,
                target_type="walkbox",
                displacements=displacements,
            )
            self._context.push_command(command=cmd)
            return

        old_game = self.to_game_coords(x=old_qt[0], y=old_qt[1])
        new_game = self.to_game_coords(x=new_qt[0], y=new_qt[1])
        cmd = MoveWalkboxVertexCommand(
            context=self._context,
            index=index,
            old_coord=old_game,
            new_coord=new_game,
        )
        self._context.push_command(command=cmd)

    def _on_hotspot_selected(self, *, hotspot_id: str) -> None:
        """Handle hotspot click selection."""
        self._context.set_selection(item_id=hotspot_id)

    def _on_hotspot_polygon_changed(self, *, hotspot_id: str, coords: list[tuple[float, float]]) -> None:
        """Handle hotspot reposition/resize, converting Qt coords back to game coords."""
        game_coords = [self.to_game_coords(x=px, y=py) for px, py in coords]
        self._context.update_hotspot_polygon(hotspot_id=hotspot_id, polygon=game_coords)

    def _on_hotspot_polygon_committed(
        self,
        *,
        hotspot_id: str,
        old_qt: list[tuple[float, float]],
        new_qt: list[tuple[float, float]],
    ) -> None:
        """Push reversible MovePolygonCommand for hotspot translation on mouse release."""
        old_game = [self.to_game_coords(x=x, y=y) for x, y in old_qt]
        new_game = [self.to_game_coords(x=x, y=y) for x, y in new_qt]
        cmd = MovePolygonCommand(
            context=self._context,
            target_type="hotspot",
            target_id=hotspot_id,
            old_polygon=old_game,
            new_polygon=new_game,
        )
        self._context.push_command(command=cmd)

    def _on_hotspot_vertex_committed(
        self,
        *,
        hotspot_id: str,
        index: int,
        old_qt: tuple[float, float],
        new_qt: tuple[float, float],
    ) -> None:
        """Push reversible MoveHotspotVertexCommand or MoveMultipleVerticesCommand on mouse release."""
        from pacdesigner.canvas.items.walkbox_item import VertexHandleItem
        from pacdesigner.commands.vertex_commands import MoveMultipleVerticesCommand

        selected_handles = [h for h in self.selectedItems() if isinstance(h, VertexHandleItem)]
        moved_handles = [h for h in selected_handles if h._drag_start_pos is not None and h.pos() != h._drag_start_pos]

        if len(moved_handles) > 1:
            displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
            for h in moved_handles:
                start_p = h._drag_start_pos
                if start_p is not None:
                    og = self.to_game_coords(x=start_p.x(), y=start_p.y())
                    ng = self.to_game_coords(x=h.pos().x(), y=h.pos().y())
                    displacements.append((h.vertex_index, og, ng))
                    h._drag_start_pos = None  # Consume to prevent duplicate commands
            cmd = MoveMultipleVerticesCommand(
                context=self._context,
                target_type="hotspot",
                target_id=hotspot_id,
                displacements=displacements,
            )
            self._context.push_command(command=cmd)
            return

        old_game = self.to_game_coords(x=old_qt[0], y=old_qt[1])
        new_game = self.to_game_coords(x=new_qt[0], y=new_qt[1])
        cmd = MoveHotspotVertexCommand(
            context=self._context,
            hotspot_id=hotspot_id,
            index=index,
            old_coord=old_game,
            new_coord=new_game,
        )
        self._context.push_command(command=cmd)

    def _on_context_walkbox_changed(self) -> None:
        """Handle walkbox changes from context fine-grained."""
        self._update_walkbox_item(scene_model=self._context.scene)

    def _on_context_hotspot_changed(self, *, hotspot_id: str) -> None:
        """Handle hotspot property or polygon change fine-grained."""
        hs = self._context.get_hotspot(hotspot_id=hotspot_id)
        if not hs:
            # Hotspot removed or not found, update full collection
            self._update_hotspot_items(scene_model=self._context.scene)
            return

        poly_coords = (
            [self.to_qt_coords(x=v.x, y=v.y) for v in hs.polygon.vertices] if hs.polygon and hs.polygon.vertices else []
        )
        if hotspot_id in self._hotspot_items:
            self._hotspot_items[hotspot_id].set_polygon(polygon=poly_coords)
        else:
            self._update_hotspot_items(scene_model=self._context.scene)
