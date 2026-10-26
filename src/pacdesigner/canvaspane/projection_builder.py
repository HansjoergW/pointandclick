"""Projection builder coordinator mapping DocumentContext scene state to CanvasSceneModel elements."""

import logging
from typing import Literal

from PySide6.QtCore import QObject

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.projection.drawable_projection import (
    create_drawable_element,
    create_player_element,
)
from pacdesigner.canvaspane.projection.geometry_projection import project_geometry_elements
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

        # Connect DocumentContext signals
        self._context.scene_loaded.connect(self._rebuild_all)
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

        # Initial projection build
        self._rebuild_all()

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

        # 5. Geometry Elements (Walkbox, Hotspots, Navigation Points for GuidePane)
        project_geometry_elements(
            context=self._context,
            scene_model=self._scene_model,
            scene_height=scene_height,
        )

    def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:
        """Updates visibility of elements on layer visibility change."""
        if layer_name in ("background", "foreground"):
            self._update_scenery_surface_visibility(layer_name=layer_name, visible=visible)
        elif layer_name == "walkbox":
            wb = self._scene_model.get_element(entity_id="walkbox_main")
            if isinstance(wb, WalkboxElement):
                wb.set_visible_in_guide_pane(visible=visible)
        elif layer_name == "hotspots":
            self._update_hotspots_layer_visibility(visible=visible)
        elif layer_name == "drawings":
            self._update_drawings_layer_visibility(visible=visible)

    def _update_scenery_surface_visibility(self, *, layer_name: str, visible: bool) -> None:
        """Updates background or foreground element visibility."""
        elem = self._scene_model.get_element(entity_id=layer_name)
        if isinstance(elem, (BackgroundElement, ForegroundElement)):
            elem.set_visible_in_game_pane(visible=visible)

    def _update_hotspots_layer_visibility(self, *, visible: bool) -> None:
        """Updates all hotspot elements visibility based on layer and entity state."""
        for hs in self._context.scene.hotspots:
            if not hs.id:
                continue
            elem = self._scene_model.get_element(entity_id=f"hotspot:{hs.id}")
            if isinstance(elem, HotspotElement):
                entity_vis = self._context.get_entity_visible(entity_id=hs.id)
                elem.set_visible_in_guide_pane(visible=visible and entity_vis)

    def _update_drawings_layer_visibility(self, *, visible: bool) -> None:
        """Updates all scenery drawing elements visibility based on layer and entity state."""
        for drawing in self._context.scene.scenery.drawings:
            if not drawing.id:
                continue
            elem = self._scene_model.get_element(entity_id=drawing.id)
            if isinstance(elem, DrawableElement):
                entity_vis = self._context.get_entity_visible(entity_id=drawing.id)
                elem.set_visible_in_game_pane(visible=visible and entity_vis)

    def _on_entity_visibility_changed(self, *, entity_id: str, visible: bool) -> None:
        """Updates specific entity element visibility."""
        hs_elem = self._scene_model.get_element(entity_id=f"hotspot:{entity_id}")
        if isinstance(hs_elem, HotspotElement):
            layer_vis = self._context.get_layer_visible(layer="hotspots")
            hs_elem.set_visible_in_guide_pane(visible=visible and layer_vis)

        draw_elem = self._scene_model.get_element(entity_id=entity_id)
        if isinstance(draw_elem, DrawableElement):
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
        elem = self._scene_model.get_element(entity_id=entity_id)
        if elem is None and not entity_id.startswith("hotspot:"):
            elem = self._scene_model.get_element(entity_id=f"hotspot:{entity_id}")

        if isinstance(elem, DrawableElement):
            if pane == "game":
                elem.set_visible_in_game_pane(visible=visible)
            elif pane == "guide":
                elem.set_visible_in_guide_pane(visible=visible)
        elif isinstance(elem, HotspotElement) and pane == "guide":
            elem.set_visible_in_guide_pane(visible=visible)

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Refreshes a specific drawing element in the model when modified."""
        scene = self._context.scene
        drawing_model = next((d for d in scene.scenery.drawings if d.id == drawing_id), None)
        if drawing_model is None:
            self._scene_model.remove_element(entity_id=drawing_id)
            return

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
