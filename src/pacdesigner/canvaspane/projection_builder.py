"""Projection builder coordinator mapping DocumentContext scene state to CanvasSceneModel elements."""

import logging
from typing import Any, Literal

from PySide6.QtCore import QObject
from PySide6.QtGui import QPixmap

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.elements.parallax_layer_element import ParallaxLayerElement
from pacdesigner.canvaspane.elements.perspective_horizon_element import PerspectiveHorizonElement
from pacdesigner.canvaspane.projection.drawable_projection import create_drawable_element, create_player_element
from pacdesigner.canvaspane.projection.geometry_projection import project_geometry_elements
from pacdesigner.canvaspane.protocols import EditModeElement, VertexSelectableElement
from pacdesigner.canvaspane.registries import register_default_canvas_projectors
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext

logger = logging.getLogger(__name__)


class SceneProjectionBuilder(QObject):
    """Bridges DocumentContext to CanvasSceneModel, keeping canvas elements synchronized."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        scene_model: CanvasSceneModel,
        parent: QObject | None = None,
    ) -> None:
        """Initialize SceneProjectionBuilder.

        Args:
            context: Active DocumentContext.
            scene_model: CanvasSceneModel to populate and keep synchronized.
            parent: Optional parent QObject.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._scene_model: CanvasSceneModel = scene_model

        # Ensure default projection strategies are registered
        register_default_canvas_projectors()

        # Connect DocumentContext signals
        self._context.scene_loaded.connect(self._rebuild_all)
        self._context.environment_changed.connect(self._rebuild_all)
        self._context.player_changed.connect(self._rebuild_all)
        self._context.entrances_changed.connect(self._rebuild_all)
        self._context.scene_structure_changed.connect(self._rebuild_all)
        self._context.layer_visibility_changed.connect(
            lambda layer, visible: self._on_layer_visibility_changed(layer_name=layer, visible=visible)
        )
        self._context.entity_visibility_changed.connect(
            lambda entity_id, visible: self._on_entity_visibility_changed(entity_id=entity_id, visible=visible)
        )
        self._context.item_visibility_changed.connect(
            lambda entity_id, pane, visible: self._on_item_visibility_changed(
                entity_id=entity_id, pane=pane, visible=visible
            )
        )
        self._context.drawing_changed.connect(lambda drawing_id: self._on_drawing_changed(drawing_id=drawing_id))
        self._context.walkbox_changed.connect(self._rebuild_geometry)
        self._context.hotspot_changed.connect(lambda _: self._rebuild_geometry())
        self._context.selection_changed.connect(lambda sel_id: self._on_selection_changed(item_id=sel_id))
        self._context.cutscene_changed.connect(lambda _: self._sync_cutscene_overlay())
        self._context.cutscene_step_selected.connect(lambda _cid, _path: self._sync_cutscene_overlay())
        self._context.pick_walk_target_requested.connect(
            lambda cid, path: self._on_pick_walk_target_requested(cutscene_id=cid, step_path=path)
        )
        self._preview_player: Any = None

        # Initial projection build
        self._rebuild_all()
        init_sel = self._context.selected_item_id
        self._on_selection_changed(item_id=init_sel)

    def _resolve_selection(self, *, item_id: str | None) -> tuple[str | None, str]:
        """Resolves DocumentContext item_id to (element_id, edit_mode)."""
        if item_id is None or item_id == "walkboxes":
            return None, "anchor"
        if item_id.startswith("walkbox:"):
            return item_id, "anchor"
        if ":" in item_id:
            parent_id, aspect = item_id.split(":", 1)
            if aspect == "movement":
                return parent_id, "movement"
        return item_id, "anchor"

    def _on_selection_changed(self, *, item_id: str | None) -> None:
        """Handles selection change from context, mapping subnodes to elements and edit modes."""
        elem_id, mode = self._resolve_selection(item_id=item_id)
        # Update edit mode on previous and newly selected element if DrawableElement
        prev_elem = self._scene_model.selected_element
        if isinstance(prev_elem, EditModeElement):
            prev_elem.set_edit_mode(mode="anchor")

        self._scene_model.set_selection(entity_id=elem_id)
        new_elem = self._scene_model.selected_element
        if isinstance(new_elem, EditModeElement):
            new_elem.set_edit_mode(mode=mode)

        self._sync_player_preview_for_selection(item_id=item_id)
        self._sync_cutscene_overlay()

    def _sync_cutscene_overlay(self) -> None:
        """Ensure CutsceneGizmoElement is projected for the active cutscene selection."""
        from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement

        for elem in list(self._scene_model.elements):
            if isinstance(elem, CutsceneGizmoElement):
                self._scene_model.remove_element(entity_id=elem.id)

        cid = self._context.selected_cutscene_id
        if cid is None or cid not in self._context.scene.cutscenes:
            return
        _, target_h = self._context.target_dimensions
        gizmo = CutsceneGizmoElement(
            context=self._context,
            cutscene_id=cid,
            scene_height=float(target_h),
        )
        gizmo.set_preview_player(player=self._preview_player)
        self._scene_model.add_element(element=gizmo)
        if self._context.selected_item_id == gizmo.id:
            self._scene_model.set_selection(entity_id=gizmo.id)

    def set_cutscene_preview_player(self, *, player: Any) -> None:
        """Attach CutscenePreviewPlayer so projected cutscene gizmos render live preview state.

        Args:
            player: CutscenePreviewPlayer instance or None.
        """
        from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement

        self._preview_player = player
        for elem in self._scene_model.elements:
            if isinstance(elem, CutsceneGizmoElement):
                elem.set_preview_player(player=player)

    def _on_pick_walk_target_requested(self, *, cutscene_id: str, step_path: object) -> None:
        """Activate click-to-pick mode on the active CutsceneGizmoElement."""
        from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement

        if not isinstance(step_path, tuple):
            return
        elem = self._scene_model.get_element(entity_id=f"cutscene:{cutscene_id}")
        if isinstance(elem, CutsceneGizmoElement):
            elem.set_pick_mode(step_path=step_path)
            self._scene_model.set_selection(entity_id=elem.id)

    def _sync_player_preview_for_selection(self, *, item_id: str | None) -> None:
        """Reposition player preview to selected entrance or restore to start_point."""
        if self._context.scene is None:
            return
        from PySide6.QtCore import QPointF

        from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement

        player_elem = self._scene_model.get_element(entity_id="player")
        if not isinstance(player_elem, PlayerCharacterElement):
            return

        _, target_h = self._context.target_dimensions
        scene_h = float(target_h)
        if (
            item_id is None
            or not (item_id.startswith("entrance:") or item_id.startswith("entrance_"))
            or self._context.scene.player.entrances is None
        ):
            start_pt = self._context.scene.player.start_point
            if start_pt is not None:
                player_elem.set_spawn_point(
                    spawn_point=QPointF(start_pt.x, scene_h - start_pt.y),
                    scene_ground_y=float(start_pt.y),
                )
            return

        entrance_id = item_id.removeprefix("entrance:").removeprefix("entrance_")
        entrance_model = self._context.scene.player.entrances.get(entrance_id)
        if entrance_model is None:
            return

        target_pt = entrance_model.position
        player_elem.set_spawn_point(
            spawn_point=QPointF(target_pt.x, scene_h - target_pt.y),
            scene_ground_y=float(target_pt.y),
        )

    def _rebuild_all(self) -> None:
        """Rebuilds the complete CanvasSceneModel projection from the active SceneModel."""
        self._scene_model.clear()
        scene = self._context.scene
        target_w, target_h = self._context.target_dimensions
        scene_height = float(target_h)

        # 1. Background Element
        bg_image = scene.scenery.background_image
        bg_path = self._context.resolve_asset_path(relative_path=bg_image) if bg_image else None
        bg_visible = self._context.get_layer_visible(layer="background")
        bg_element = BackgroundElement(
            element_id="background",
            image_path=bg_path,
            width=float(target_w),
            height=scene_height,
            visible=bg_visible,
        )
        self._scene_model.add_element(element=bg_element)

        # 2. Scenery Drawings
        drawings_layer_visible = self._context.get_layer_visible(layer="drawings")
        for drawing_model in scene.scenery.drawings:
            drawing_id = drawing_model.id
            if not drawing_id:
                continue
            elem = create_drawable_element(
                context=self._context,
                drawing_id=drawing_id,
                model=drawing_model,
                layer_visible=drawings_layer_visible,
                scene_height=scene_height,
            )
            if elem is not None:
                self._scene_model.add_element(element=elem)

        # 3. Player Preview Character
        if scene.player is not None:
            player_elem = create_player_element(
                context=self._context,
                scene_height=scene_height,
            )
            if player_elem is not None:
                self._scene_model.add_element(element=player_elem)

        # 4. Foreground Element (default: False visibility in GamePane)
        fg_image = scene.scenery.foreground_image
        if fg_image is not None and fg_image.strip():
            fg_path = self._context.resolve_asset_path(relative_path=fg_image)
            fg_visible = self._context.get_layer_visible(layer="foreground")
            fg_element = ForegroundElement(
                element_id="foreground",
                image_path=fg_path,
                width=float(target_w),
                height=scene_height,
                visible=fg_visible,
            )
            self._scene_model.add_element(element=fg_element)

        # 5. Parallax Layers
        for layer in scene.scenery.layers:
            layer_path = self._context.resolve_asset_path(relative_path=layer.image) if layer.image.strip() else None
            pixmap = QPixmap(str(layer_path)) if layer_path is not None else QPixmap()
            layer_visible = self._context.get_item_visible(entity_id=f"layer:{layer.id}", pane="game")
            self._scene_model.add_element(
                element=ParallaxLayerElement(
                    element_id=f"layer:{layer.id}",
                    pixmap=pixmap,
                    z_index=layer.z_index,
                    scroll_factor_x=layer.scroll_factor_x,
                    scroll_factor_y=layer.scroll_factor_y,
                    offset_x=layer.offset_x,
                    offset_y=layer.offset_y,
                    scale_x=layer.scale_x,
                    scale_y=layer.scale_y,
                    repeat_x=layer.repeat_x,
                    repeat_y=layer.repeat_y,
                    world_width=float(target_w),
                    world_height=scene_height,
                    visible=layer_visible,
                )
            )

        # 5b. Global Scene Perspective Horizon Reference Lines (GuidePane only)
        scene_ps = scene.scenery.perspective_scaling
        if scene_ps is not None:
            self._scene_model.add_element(
                element=PerspectiveHorizonElement(
                    element_id="scene_perspective_horizon",
                    y_near=scene_ps.y_near,
                    y_far=scene_ps.y_far,
                    scene_width=float(target_w),
                    scene_height=scene_height,
                    visible=True,
                )
            )

        # 5. Geometry Elements (Walkbox, Hotspots, Navigation Points for GuidePane)
        self._rebuild_geometry()

    def _rebuild_geometry(self) -> None:
        """Projects walkboxes, hotspots, and navigation points into CanvasSceneModel, preserving selection."""
        from pacdesigner.canvaspane.elements.walkbox_element import WalkboxConnectivityElement, WalkboxElement

        prev_selected_id = self._scene_model.selected_id or self._context.selected_item_id
        if prev_selected_id == "walkboxes":
            prev_selected_id = None
        prev_elem = self._scene_model.get_element(entity_id=prev_selected_id) if prev_selected_id else None
        prev_indices: set[int] = set()
        if isinstance(prev_elem, VertexSelectableElement):
            prev_indices = set(prev_elem.selected_vertex_indices)

        for existing in list(self._scene_model.elements):
            if isinstance(existing, (WalkboxElement, WalkboxConnectivityElement)):
                self._scene_model.remove_element(entity_id=existing.id)

        _, target_h = self._context.target_dimensions
        project_geometry_elements(
            context=self._context,
            scene_model=self._scene_model,
            scene_height=float(target_h),
        )
        if prev_selected_id and self._scene_model.get_element(entity_id=prev_selected_id) is not None:
            self._scene_model.set_selection(entity_id=prev_selected_id)
            if prev_indices:
                new_elem = self._scene_model.get_element(entity_id=prev_selected_id)
                if isinstance(new_elem, VertexSelectableElement):
                    new_elem.restore_selected_vertex_indices(indices=prev_indices)

    def _rebuild_walkbox_connectivity(self) -> None:
        """Refresh only the WalkboxConnectivityElement overlay without replacing WalkboxElements."""
        from pacdesigner.canvaspane.elements.walkbox_element import WalkboxConnectivityElement
        from pacdesigner.canvaspane.projection.geometry_projection import _project_walkbox_connectivity_elements

        for existing in list(self._scene_model.elements):
            if isinstance(existing, WalkboxConnectivityElement):
                self._scene_model.remove_element(entity_id=existing.id)
        _, target_h = self._context.target_dimensions
        _project_walkbox_connectivity_elements(
            context=self._context,
            scene_model=self._scene_model,
            scene_height=float(target_h),
        )

    def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:
        """Updates visibility of elements on layer visibility change."""
        if layer_name in ("background", "foreground"):
            self._update_scenery_surface_visibility(layer_name=layer_name, visible=visible)
        elif layer_name == "walkbox":
            for wb in self._context.scene.player.walkboxes:
                elem = self._scene_model.get_element(entity_id=f"walkbox:{wb.id}")
                if elem is not None:
                    elem.set_visible_in_guide_pane(visible=visible)
        elif layer_name == "hotspots":
            self._update_hotspots_layer_visibility(visible=visible)
        elif layer_name == "drawings":
            self._update_drawings_layer_visibility(visible=visible)

    def _update_scenery_surface_visibility(self, *, layer_name: str, visible: bool) -> None:
        """Updates background or foreground element visibility."""
        elem = self._scene_model.get_element(entity_id=layer_name)
        if elem is not None:
            elem.set_visible_in_game_pane(visible=visible)

    def _update_hotspots_layer_visibility(self, *, visible: bool) -> None:
        """Updates all hotspot elements visibility based on layer and entity state."""
        for hs in self._context.scene.hotspots:
            if not hs.id:
                continue
            elem = self._scene_model.get_element(entity_id=f"hotspot:{hs.id}")
            if elem is not None:
                entity_vis = self._context.get_entity_visible(entity_id=hs.id)
                elem.set_visible_in_guide_pane(visible=visible and entity_vis)

    def _update_drawings_layer_visibility(self, *, visible: bool) -> None:
        """Updates all scenery drawing elements visibility based on layer and entity state."""
        for drawing in self._context.scene.scenery.drawings:
            if not drawing.id:
                continue
            elem = self._scene_model.get_element(entity_id=drawing.id)
            if elem is not None:
                entity_vis = self._context.get_entity_visible(entity_id=drawing.id)
                elem.set_visible_in_game_pane(visible=visible and entity_vis)

    def _on_entity_visibility_changed(self, *, entity_id: str, visible: bool) -> None:
        """Updates specific entity element visibility."""
        hs_elem = self._scene_model.get_element(entity_id=f"hotspot:{entity_id}")
        if hs_elem is not None:
            layer_vis = self._context.get_layer_visible(layer="hotspots")
            hs_elem.set_visible_in_guide_pane(visible=visible and layer_vis)

        draw_elem = self._scene_model.get_element(entity_id=entity_id)
        if draw_elem is not None:
            layer_vis = self._context.get_layer_visible(layer="drawings")
            draw_elem.set_visible_in_game_pane(visible=visible and layer_vis)

    def _on_item_visibility_changed(
        self,
        *,
        entity_id: str,
        pane: Literal["game", "guide"],
        visible: bool,
    ) -> None:
        """Updates specific item visibility on target pane."""
        if entity_id.endswith(":audio") and pane == "guide":
            drawing_id = entity_id.removesuffix(":audio")
            drawing_elem = self._scene_model.get_element(entity_id=drawing_id)
            if isinstance(drawing_elem, DrawableElement):
                drawing_elem.set_audio_guide_visible(visible=visible)
            return

        if (entity_id.startswith("walkbox:") or entity_id == "walkboxes") and pane == "guide":
            if entity_id == "walkboxes":
                for wb in self._context.scene.player.walkboxes:
                    wb_elem = self._scene_model.get_element(entity_id=f"walkbox:{wb.id}")
                    if wb_elem is not None:
                        wb_elem.set_visible_in_guide_pane(visible=visible)
            else:
                wb_elem = self._scene_model.get_element(entity_id=entity_id)
                if wb_elem is not None:
                    wb_elem.set_visible_in_guide_pane(visible=visible)
            self._rebuild_walkbox_connectivity()
            return

        elem = self._scene_model.get_element(entity_id=entity_id)
        if elem is None and not entity_id.startswith("hotspot:"):
            elem = self._scene_model.get_element(entity_id=f"hotspot:{entity_id}")

        if elem is not None:
            if pane == "game":
                elem.set_visible_in_game_pane(visible=visible)
            elif pane == "guide":
                elem.set_visible_in_guide_pane(visible=visible)

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Refreshes a specific drawing element in the model when modified."""
        scene = self._context.scene
        drawing_model = next((d for d in scene.scenery.drawings if d.id == drawing_id), None)
        if drawing_model is None:
            self._scene_model.remove_element(entity_id=drawing_id)
            return

        # Preserve handle selection state if currently selected
        was_selected = self._scene_model.selected_id == drawing_id
        prev_elem = self._scene_model.get_element(entity_id=drawing_id)
        prev_indices: set[int] = set()
        prev_mode = "anchor"
        if isinstance(prev_elem, EditModeElement):
            prev_indices = set(prev_elem.selected_vertex_indices)
            prev_mode = prev_elem.edit_mode

        _, target_h = self._context.target_dimensions
        drawings_layer_visible = self._context.get_layer_visible(layer="drawings")
        elem = create_drawable_element(
            context=self._context,
            drawing_id=drawing_id,
            model=drawing_model,
            layer_visible=drawings_layer_visible,
            scene_height=float(target_h),
        )
        if elem is not None:
            self._scene_model.add_element(element=elem)
            if was_selected:
                self._scene_model.set_selection(entity_id=drawing_id)
            elem.set_edit_mode(mode=prev_mode)
            if prev_indices:
                elem.restore_selected_vertex_indices(indices=prev_indices)
