"""Projection builder mapping DocumentContext scene state to CanvasSceneModel elements."""

import logging

from PySide6.QtCore import QObject, QPointF, QRectF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.drawing.animated_drawing import AnimatedDrawing
from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.layout import calculate_drawbox_rect, project_bottom_left_to_top_left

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
        self._context.drawing_changed.connect(lambda drawing_id: self._on_drawing_changed(drawing_id=drawing_id))

        # Initial projection build
        self._rebuild_all()

    def _rebuild_all(self) -> None:
        """Rebuilds the complete CanvasSceneModel projection from the active SceneModel."""
        self._scene_model.clear()
        scene = self._context.scene

        target_w, target_h = self._context.target_dimensions

        # 1. Background Element
        bg_image = scene.scenery.background_image
        bg_path = self._context.resolve_asset_path(relative_path=bg_image) if bg_image else None
        bg_visible = self._context.get_layer_visible(layer="background")
        bg_element = BackgroundElement(
            element_id="background",
            image_path=bg_path,
            width=float(target_w),
            height=float(target_h),
            visible=bg_visible,
        )
        self._scene_model.add_element(element=bg_element)

        # 2. Scenery Drawings
        drawings_layer_visible = self._context.get_layer_visible(layer="drawings")
        for drawing_model in scene.scenery.drawings:
            drawing_id = drawing_model.id
            if not drawing_id:
                continue
            elem = self._create_drawable_element(
                drawing_id=drawing_id,
                model=drawing_model,
                layer_visible=drawings_layer_visible,
            )
            if elem is not None:
                self._scene_model.add_element(element=elem)

        # 3. Player Preview Character
        if scene.player is not None:
            player_elem = self._create_player_element()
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
                height=float(target_h),
                visible=fg_visible,
            )
            self._scene_model.add_element(element=fg_element)

        # 5. Geometry Elements (Walkbox, Hotspots, Navigation Points for GuidePane)
        self._populate_geometry_elements(scene_height=float(target_h))

    def _populate_geometry_elements(self, *, scene_height: float) -> None:
        """Projects walkbox, hotspots, entrances, and spawn point into CanvasSceneModel."""
        scene = self._context.scene

        # Walkbox
        if scene.player is not None and scene.player.walkbox is not None:
            walkbox_visible = self._context.get_layer_visible(layer="walkbox")
            points = [QPointF(float(p.x), scene_height - float(p.y)) for p in scene.player.walkbox.vertices]
            wb_elem = WalkboxElement(
                element_id="walkbox_main",
                polygon=QPolygonF(points),
                name="Walkbox",
                visible=walkbox_visible,
            )
            self._scene_model.add_element(element=wb_elem)

        # Hotspots
        hotspots_visible = self._context.get_layer_visible(layer="hotspots")
        for hs in scene.hotspots:
            hs_id = hs.id
            if not hs_id or hs.polygon is None:
                continue
            entity_vis = self._context.get_entity_visible(entity_id=hs_id)
            points = [QPointF(float(p.x), scene_height - float(p.y)) for p in hs.polygon.vertices]
            walk_to_pt = None
            if hs.walk_to is not None:
                walk_to_pt = QPointF(float(hs.walk_to.x), scene_height - float(hs.walk_to.y))
            # Check if hotspot represents an exit (e.g. action "exit" in actions)
            is_exit = "exit" in hs.actions or (hs.actions.get("walk_to", "").startswith("exit_"))
            hs_elem = HotspotElement(
                element_id=hs_id,
                polygon=QPolygonF(points),
                name=hs.name or hs_id,
                is_exit=is_exit,
                walk_to=walk_to_pt,
                visible=hotspots_visible and entity_vis,
            )
            self._scene_model.add_element(element=hs_elem)

        # Navigation Points (Player Spawn and Entrances)
        if scene.player is not None:
            if scene.player.start_point is not None:
                spawn_y = scene_height - float(scene.player.start_point.y)
                spawn_elem = NavigationPointElement(
                    element_id="spawn_start_point",
                    position=QPointF(float(scene.player.start_point.x), spawn_y),
                    name="Start Point",
                    is_spawn=True,
                    visible=True,
                )
                self._scene_model.add_element(element=spawn_elem)

            if scene.player.entrances:
                for entrance_id, entrance in scene.player.entrances.items():
                    ent_y = scene_height - float(entrance.position.y)
                    direction = entrance.direction or "down"
                    ent_elem = NavigationPointElement(
                        element_id=f"entrance_{entrance_id}",
                        position=QPointF(float(entrance.position.x), ent_y),
                        name=f"Entrance: {entrance_id}",
                        direction=direction,
                        is_spawn=False,
                        visible=True,
                    )
                    self._scene_model.add_element(element=ent_elem)

    def _create_drawable_element(
        self,
        *,
        drawing_id: str,
        model: DrawingBaseModel,
        layer_visible: bool,
    ) -> DrawableElement | None:
        """Instantiates a DrawableElement from a DrawingBaseModel with inverted-Y coordinates."""
        entity_visible = self._context.get_entity_visible(entity_id=drawing_id)
        is_visible = layer_visible and entity_visible
        _, target_h = self._context.target_dimensions
        scene_height = float(target_h)

        if isinstance(model, StaticImageDrawingModel):
            drawbox = model.drawbox
            drawbox_rect: QRectF | None = None
            if drawbox is not None:
                bx, by, bw, bh, pivot_x, pivot_y = calculate_drawbox_rect(
                    bottom_left_x=float(drawbox.bottom_left.x),
                    bottom_left_y=float(drawbox.bottom_left.y),
                    top_right_x=float(drawbox.top_right.x),
                    top_right_y=float(drawbox.top_right.y),
                )
                top_left_x, top_left_y, _, _ = project_bottom_left_to_top_left(
                    x=bx,
                    y=by,
                    width=bw,
                    height=bh,
                    scene_height=scene_height,
                )
                drawbox_rect = QRectF(top_left_x, top_left_y, bw, bh)
                ground_y = scene_height - pivot_y
                scene_ground_y = pivot_y
                pivot = QPointF(pivot_x, ground_y)
            else:
                ground_y = 0.0
                scene_ground_y = 0.0
                pivot = QPointF(0.0, 0.0)

            resolved_img = self._context.resolve_asset_path(relative_path=model.image)
            static_drawing = StaticDrawing(
                image_path=resolved_img,
                drawbox=model.drawbox,
                draw_shadow=False,
                render_y_offset=0.0,
                ground_offset=float(model.ground_offset),
            )
            return DrawableElement(
                element_id=drawing_id,
                drawing=static_drawing,
                ground_y=ground_y,
                z_index=0,
                pivot=pivot,
                drawbox_rect=drawbox_rect,
                base_scale=1.0,
                perspective_scaling=None,
                scene_ground_y=scene_ground_y,
                blocks_movement=model.blocks_movement,
                is_animated=False,
                visible=is_visible,
            )

        if isinstance(model, AnimatedSpriteDrawingModel):
            drawbox = model.drawbox
            drawbox_rect = None
            if drawbox is not None:
                bx, by, bw, bh, pivot_x, pivot_y = calculate_drawbox_rect(
                    bottom_left_x=float(drawbox.bottom_left.x),
                    bottom_left_y=float(drawbox.bottom_left.y),
                    top_right_x=float(drawbox.top_right.x),
                    top_right_y=float(drawbox.top_right.y),
                )
                top_left_x, top_left_y, _, _ = project_bottom_left_to_top_left(
                    x=bx,
                    y=by,
                    width=bw,
                    height=bh,
                    scene_height=scene_height,
                )
                drawbox_rect = QRectF(top_left_x, top_left_y, bw, bh)
                ground_y = scene_height - pivot_y
                scene_ground_y = pivot_y
                pivot = QPointF(pivot_x, ground_y)
            elif isinstance(model.movement, BaseMovementConfig):
                spawn = model.movement.get_initial_spawn_position()
                pivot_x = float(spawn.x)
                scene_ground_y = float(spawn.y)
                ground_y = scene_height - scene_ground_y
                pivot = QPointF(pivot_x, ground_y)
            else:
                ground_y = 0.0
                scene_ground_y = 0.0
                pivot = QPointF(0.0, 0.0)

            resolved_manifest = self._context.resolve_asset_path(relative_path=model.image)
            animated_drawing = AnimatedDrawing(
                manifest_path=resolved_manifest,
                drawbox=model.drawbox,
                draw_shadow=model.draw_shadow,
                render_y_offset=float(model.effective_render_y_offset),
                ground_offset=float(model.ground_offset),
                frame_index=0,
            )
            return DrawableElement(
                element_id=drawing_id,
                drawing=animated_drawing,
                ground_y=ground_y,
                z_index=0,
                pivot=pivot,
                drawbox_rect=drawbox_rect,
                base_scale=float(model.scale),
                perspective_scaling=model.perspective_scaling,
                scene_ground_y=scene_ground_y,
                blocks_movement=model.blocks_movement,
                is_animated=True,
                visible=is_visible,
            )

        return None

    def _create_player_element(self) -> PlayerCharacterElement | None:
        """Instantiates PlayerCharacterElement for preview at spawn position."""
        scene = self._context.scene
        player_config = scene.player
        if player_config is None or player_config.start_point is None:
            return None

        _, target_h = self._context.target_dimensions
        scene_height = float(target_h)

        # Resolve player sprite manifest (default demo game standard: assets/sprites/player/player.yaml)
        player_manifest = self._context.resolve_asset_path(relative_path="assets/sprites/player/player.yaml")
        drawing = AnimatedDrawing(
            manifest_path=player_manifest,
            draw_shadow=True,
        )
        scene_start_y = float(player_config.start_point.y)
        spawn_point = QPointF(float(player_config.start_point.x), scene_height - scene_start_y)
        return PlayerCharacterElement(
            element_id="player",
            drawing=drawing,
            spawn_point=spawn_point,
            base_scale=1.0,
            perspective_scaling=player_config.perspective_scaling,
            scene_ground_y=scene_start_y,
            visible=True,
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
            elem = self._scene_model.get_element(entity_id=hs.id)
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
        """Updates visibility of an individual entity."""
        elem = self._scene_model.get_element(entity_id=entity_id)
        if isinstance(elem, DrawableElement):
            layer_vis = self._context.get_layer_visible(layer="drawings")
            elem.set_visible_in_game_pane(visible=layer_vis and visible)
        elif isinstance(elem, HotspotElement):
            layer_vis = self._context.get_layer_visible(layer="hotspots")
            elem.set_visible_in_guide_pane(visible=layer_vis and visible)

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Updates or re-creates a single modified drawing element."""
        drawing_model = self._context.get_drawing(drawing_id=drawing_id)
        if drawing_model is None:
            self._scene_model.remove_element(entity_id=drawing_id)
            return

        drawings_layer_visible = self._context.get_layer_visible(layer="drawings")
        elem = self._create_drawable_element(
            drawing_id=drawing_id,
            model=drawing_model,
            layer_visible=drawings_layer_visible,
        )
        if elem is not None:
            self._scene_model.add_element(element=elem)
