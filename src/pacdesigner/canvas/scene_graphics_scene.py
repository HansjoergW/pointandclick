"""SceneGraphicsScene managing walkbox and hotspot graphics items and delegating layers/commands.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene

from pacdesigner.canvas.canvas_command_dispatcher import CanvasCommandDispatcher
from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem
from pacdesigner.canvas.items.walkbox_item import VertexHandleItem, WalkboxGraphicsItem
from pacdesigner.canvas.scene_drawing_manager import SceneDrawingManager
from pacdesigner.canvas.scene_layer_manager import SceneLayerManager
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
        self._layer_manager: SceneLayerManager = SceneLayerManager(scene=self)
        self._drawing_manager: SceneDrawingManager = SceneDrawingManager(scene=self, context=self._context)
        self._dispatcher: CanvasCommandDispatcher = CanvasCommandDispatcher(
            context=self._context,
            converter=self,
        )

        self._scene_height: float = 720.0  # Default fallback height

        self._walkbox_item: WalkboxGraphicsItem | None = None
        self._hotspot_items: dict[str, HotspotGraphicsItem] = {}

        self._context.scene_loaded.connect(self.rebuild_scene_items)
        self._context.selection_changed.connect(lambda item_id: self.sync_selection(item_id=item_id))
        self._context.layer_visibility_changed.connect(
            lambda layer, visible: self.set_layer_visible(layer=layer, visible=visible)
        )
        self._context.entity_visibility_changed.connect(
            lambda entity_id, visible: self.set_entity_visible(entity_id=entity_id, visible=visible)
        )
        self._context.pane_visibility_changed.connect(
            lambda pane, visible: self.set_guide_lines_visible(visible=visible) if pane == "guide" else None
        )
        self._context.walkbox_changed.connect(self._on_context_walkbox_changed)
        self._context.hotspot_changed.connect(lambda hs_id: self._on_context_hotspot_changed(hotspot_id=hs_id))
        self._context.drawing_changed.connect(
            lambda _: self._drawing_manager.update_drawings(scene_height=self._scene_height)
        )
        self.rebuild_scene_items()

    @property
    def context(self) -> DocumentContext:
        """Get the bound DocumentContext."""
        return self._context

    @property
    def bg_item(self) -> QGraphicsPixmapItem:
        """Get the background pixmap item."""
        return self._layer_manager.bg_item

    @property
    def fg_item(self) -> QGraphicsPixmapItem:
        """Get the foreground pixmap item."""
        return self._layer_manager.fg_item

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

        bg_path = (
            self._context.resolve_asset_path(relative_path=scene_model.scenery.background_image)
            if scene_model.scenery.background_image
            else None
        )
        self._layer_manager.load_background(path=bg_path, target_w=target_w, target_h=target_h)

        fg_path = (
            self._context.resolve_asset_path(relative_path=scene_model.scenery.foreground_image)
            if scene_model.scenery.foreground_image
            else None
        )
        self._layer_manager.load_foreground(path=fg_path, target_w=target_w, target_h=target_h)

        self._update_walkbox_item(scene_model=scene_model)
        self._update_hotspot_items(scene_model=scene_model)
        self._drawing_manager.update_drawings(scene_height=self._scene_height)
        self._sync_all_layer_visibilities()

    def _sync_all_layer_visibilities(self) -> None:
        """Apply current visibility states from DocumentContext to all layers."""
        self.set_layer_visible(layer="background", visible=self._context.get_layer_visible(layer="background"))
        self.set_layer_visible(layer="foreground", visible=self._context.get_layer_visible(layer="foreground"))
        self.set_layer_visible(layer="walkbox", visible=self._context.get_layer_visible(layer="walkbox"))
        self.set_layer_visible(layer="hotspots", visible=self._context.get_layer_visible(layer="hotspots"))
        self.set_layer_visible(layer="drawings", visible=self._context.get_layer_visible(layer="drawings"))

    def set_layer_visible(self, *, layer: str, visible: bool) -> None:
        """Toggle visibility of a scene layer.

        Args:
            layer: Name of layer ('background', 'foreground', 'walkbox', 'hotspots', 'drawings').
            visible: Whether the layer is visible.
        """
        if self._layer_manager.set_layer_visible(layer=layer, visible=visible):
            return

        canonical_layer = layer.lower()
        if canonical_layer == "walkbox":
            if self._walkbox_item is not None:
                self._walkbox_item.setVisible(visible)
        elif canonical_layer in ("hotspots", "hotspots_group"):
            for item in self._hotspot_items.values():
                item.setVisible(visible)
        elif canonical_layer == "drawings":
            self._drawing_manager.set_visible(visible=visible)

    def set_entity_visible(self, *, entity_id: str, visible: bool) -> None:
        """Toggle visibility for an individual scene entity."""
        if entity_id == "walkbox":
            if self._walkbox_item is not None:
                layer_vis = self._context.get_layer_visible(layer="walkbox")
                self._walkbox_item.setVisible(layer_vis and visible)
        elif entity_id in self._hotspot_items:
            layer_vis = self._context.get_layer_visible(layer="hotspots")
            self._hotspot_items[entity_id].setVisible(layer_vis and visible)
        else:
            self._drawing_manager.set_entity_visible(entity_id=entity_id, visible=visible)

    def set_guide_lines_visible(self, *, visible: bool) -> None:
        """Toggle global passive guide lines visibility while preserving active selected handles."""
        selected_id = self._context.selected_item_id
        # Walkbox passive outline toggle
        if self._walkbox_item is not None:
            if selected_id == "walkbox":
                self._walkbox_item.setVisible(True)
            else:
                layer_vis = self._context.get_layer_visible(layer="walkbox")
                ent_vis = self._context.get_entity_visible(entity_id="walkbox")
                self._walkbox_item.setVisible(visible and layer_vis and ent_vis)

        # Hotspots passive outlines toggle
        for hs_id, hs_item in self._hotspot_items.items():
            if hs_id == selected_id:
                hs_item.setVisible(True)
            else:
                layer_vis = self._context.get_layer_visible(layer="hotspots")
                ent_vis = self._context.get_entity_visible(entity_id=hs_id)
                hs_item.setVisible(visible and layer_vis and ent_vis)

        # Drawings & movement gizmos
        self._drawing_manager.set_guide_lines_visible(visible=visible)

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
        if self._walkbox_item is not None:
            self._walkbox_item.setSelected(item_id == "walkbox")
        for hs_id, item in self._hotspot_items.items():
            item.setSelected(hs_id == item_id)
        self._drawing_manager.sync_selection(item_id=item_id)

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
        """Delegate reversible walkbox command dispatching."""
        selected_handles = [h for h in self.selectedItems() if isinstance(h, VertexHandleItem)]
        self._dispatcher.commit_walkbox_vertex(
            index=index,
            old_qt=old_qt,
            new_qt=new_qt,
            selected_handles=selected_handles,
        )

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
        """Delegate reversible hotspot polygon command dispatching."""
        self._dispatcher.commit_hotspot_polygon(
            hotspot_id=hotspot_id,
            old_qt=old_qt,
            new_qt=new_qt,
        )

    def _on_hotspot_vertex_committed(
        self,
        *,
        hotspot_id: str,
        index: int,
        old_qt: tuple[float, float],
        new_qt: tuple[float, float],
    ) -> None:
        """Delegate reversible hotspot vertex command dispatching."""
        selected_handles = [h for h in self.selectedItems() if isinstance(h, VertexHandleItem)]
        self._dispatcher.commit_hotspot_vertex(
            hotspot_id=hotspot_id,
            index=index,
            old_qt=old_qt,
            new_qt=new_qt,
            selected_handles=selected_handles,
        )

    def _on_context_walkbox_changed(self) -> None:
        """Handle walkbox changes from context fine-grained."""
        self._update_walkbox_item(scene_model=self._context.scene)

    def _on_context_hotspot_changed(self, *, hotspot_id: str) -> None:
        """Handle hotspot property or polygon change fine-grained."""
        hs = self._context.get_hotspot(hotspot_id=hotspot_id)
        if not hs:
            self._update_hotspot_items(scene_model=self._context.scene)
            return

        poly_coords = (
            [self.to_qt_coords(x=v.x, y=v.y) for v in hs.polygon.vertices] if hs.polygon and hs.polygon.vertices else []
        )
        if hotspot_id in self._hotspot_items:
            self._hotspot_items[hotspot_id].set_polygon(polygon=poly_coords)
        else:
            self._update_hotspot_items(scene_model=self._context.scene)
