"""Drawable projection functions for static images, animated sprites, and player preview."""

from PySide6.QtCore import QPointF, QRectF

from pacdesigner.canvaspane.drawing.animated_drawing import AnimatedDrawing
from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.layout import calculate_drawbox_rect, project_bottom_left_to_top_left


def create_drawable_element(
    *,
    context: DocumentContext,
    drawing_id: str,
    model: DrawingBaseModel,
    layer_visible: bool,
    scene_height: float,
) -> DrawableElement | None:
    """Instantiates a DrawableElement from a DrawingBaseModel with inverted-Y coordinates.

    Args:
        context: Active DocumentContext used for resolving asset paths and entity visibility.
        drawing_id: Unique drawing identifier.
        model: DrawingBaseModel configuration (static image or animated sprite).
        layer_visible: Whether the drawings layer is currently visible.
        scene_height: Scene height for inverted-Y coordinate translation.

    Returns:
        DrawableElement instance, or None if drawing model is unrecognized.
    """
    entity_visible = context.get_entity_visible(entity_id=drawing_id)
    is_visible = layer_visible and entity_visible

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

        resolved_img = context.resolve_asset_path(relative_path=model.image)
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

        resolved_manifest = context.resolve_asset_path(relative_path=model.image)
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


def create_player_element(
    *,
    context: DocumentContext,
    scene_height: float,
) -> PlayerCharacterElement | None:
    """Instantiates PlayerCharacterElement for preview at spawn position.

    Args:
        context: Active DocumentContext containing player configuration.
        scene_height: Scene height for inverted-Y coordinate translation.

    Returns:
        PlayerCharacterElement instance, or None if player configuration is missing.
    """
    scene = context.scene
    player_config = scene.player
    if player_config is None or player_config.start_point is None:
        return None

    player_manifest = context.resolve_asset_path(relative_path="assets/sprites/player/player.yaml")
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
