"""Default drawing projection strategies registered in the canvas registry."""

import logging
from pathlib import Path
from typing import Any

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.drawing import AnimatedDrawing, StaticDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.perspective_scaling import calculate_perspective_scale
from pacdesigner.canvaspane.registries.registries import create_projected_movement_gizmo
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.drawings import DrawingBaseModel, PerspectiveScalingModel, resolve_perspective_scaling
from pacframework.exceptions import EngineError
from pacframework.rendering.animation.models import (
    load_sprite_manifest_defaults,
    resolve_sprite_visuals,
)
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.layout import calculate_drawbox_rect, project_bottom_left_to_top_left
from pacframework.rendering.object_sheet import resolve_object_sheet_region

logger = logging.getLogger(__name__)


def _calculate_obstacle_polygon(
    *,
    model: DrawingBaseModel,
    drawbox: PixelBoundingBox | None,
    drawbox_rect: QRectF | None,
    pivot: QPointF,
    scene_ground_y: float,
    scene_height: float,
) -> QPolygonF | None:
    """Calculates pathfinding obstacle footprint polygon coordinates if blocking is enabled."""
    if not model.blocks_movement:
        return None

    if model.obstacle_width is not None:
        effective_width = float(model.obstacle_width)
    elif drawbox is not None and drawbox_rect is not None:
        effective_width = float(drawbox_rect.width())
    else:
        effective_width = 40.0

    half_w = effective_width / 2.0
    half_d = float(model.obstacle_depth_y) / 2.0
    px = pivot.x()
    bot_y = scene_ground_y - half_d
    top_y = scene_ground_y + half_d

    canvas_top = scene_height - top_y
    canvas_bottom = scene_height - bot_y

    return QPolygonF(
        [
            QPointF(px - half_w, canvas_top),
            QPointF(px + half_w, canvas_top),
            QPointF(px + half_w, canvas_bottom),
            QPointF(px - half_w, canvas_bottom),
        ]
    )


def _resolve_moving_image_projection(
    *,
    config: MovingImageDrawingModel,
    context: DocumentContext,
    drawing_id: str,
    scene_height: float,
) -> tuple[PixelBoundingBox, object | None, float, PerspectiveScalingModel | None, bool, Point]:
    """Compute projected drawbox, movement gizmo, scaling, and spawn point for a MovingImageDrawingModel."""
    from pacframework.rendering.layout import calculate_entity_sprite_rect

    base_scale = config.scale
    perspective_scaling = resolve_perspective_scaling(
        entity_scaling=config.perspective_scaling,
        is_inheriting_scene_scaling=config.is_inheriting_perspective,
        scene_scaling=context.scene.scenery.perspective_scaling,
    )
    spawn = (
        config.movement.get_initial_spawn_position()
        if isinstance(config.movement, BaseMovementConfig)
        else Point(x=0.0, y=0.0)
    )
    effective_scale = calculate_perspective_scale(
        ground_y=spawn.y,
        base_scale=base_scale,
        perspective=perspective_scaling,
    )
    effective_anchor_offset_y = float(config.anchor_offset_y if config.anchor_offset_y is not None else 0)
    effective_elevation = float(config.elevation if config.elevation is not None else 0)
    draw_x, draw_y, scaled_w, scaled_h = calculate_entity_sprite_rect(
        x=spawn.x,
        y=spawn.y,
        frame_width=float(config.width),
        frame_height=float(config.height),
        scale=effective_scale,
        anchor_offset_y=effective_anchor_offset_y,
        elevation=effective_elevation,
    )
    drawbox = PixelBoundingBox(
        bottom_left=PixelPoint(x=round(draw_x), y=round(draw_y)),
        top_right=PixelPoint(x=round(draw_x + scaled_w), y=round(draw_y + scaled_h)),
    )
    movement_gizmo = (
        create_projected_movement_gizmo(
            movement=config.movement,
            scene_height=scene_height,
            elevation=effective_elevation,
            context=context,
            drawing_id=drawing_id,
        )
        if config.movement is not None
        else None
    )
    return drawbox, movement_gizmo, base_scale, perspective_scaling, config.draw_shadow, spawn


def project_static_image_drawing(
    *,
    config: DrawingBaseModel,
    context: DocumentContext,
    drawing_id: str,
    scene_height: float,
    layer_visible: bool,
) -> DrawableElement:
    """Projects a StaticImageDrawingModel or MovingImageDrawingModel into a DrawableElement."""
    assert isinstance(config, (StaticImageDrawingModel, MovingImageDrawingModel))
    entity_visible = context.get_entity_visible(entity_id=drawing_id)
    is_visible = layer_visible and entity_visible

    is_moving = isinstance(config, MovingImageDrawingModel)
    drawbox: PixelBoundingBox | None = config.drawbox
    movement_gizmo: Any = None
    base_scale = 1.0
    perspective_scaling = None
    draw_shadow = False
    elevation = float(config.elevation if config.elevation is not None else 0)
    anchor_offset_y = float(config.anchor_offset_y if config.anchor_offset_y is not None else 0)
    moving_spawn: Point | None = None

    if isinstance(config, MovingImageDrawingModel):
        drawbox, movement_gizmo, base_scale, perspective_scaling, draw_shadow, moving_spawn = (
            _resolve_moving_image_projection(
                config=config,
                context=context,
                drawing_id=drawing_id,
                scene_height=scene_height,
            )
        )

    drawbox_rect: QRectF | None = None
    if drawbox is not None:
        bx, by, bw, bh, pivot_x, pivot_y = calculate_drawbox_rect(
            bottom_left_x=float(drawbox.bottom_left.x),
            bottom_left_y=float(drawbox.bottom_left.y),
            top_right_x=float(drawbox.top_right.x),
            top_right_y=float(drawbox.top_right.y),
            anchor_offset_y=0.0 if moving_spawn is not None else anchor_offset_y,
            elevation=0.0 if moving_spawn is not None else elevation,
        )
        top_left_x, top_left_y, _, _ = project_bottom_left_to_top_left(
            x=bx,
            y=by,
            width=bw,
            height=bh,
            scene_height=scene_height,
        )
        drawbox_rect = QRectF(top_left_x, top_left_y, bw, bh)
        if moving_spawn is not None:
            scene_ground_y = float(moving_spawn.y)
            ground_y = scene_height - scene_ground_y
            pivot = QPointF(float(moving_spawn.x), ground_y)
        else:
            scene_ground_y = float(pivot_y)
            ground_y = scene_height - scene_ground_y
            pivot = QPointF(pivot_x, ground_y)
    else:
        ground_y = 0.0
        scene_ground_y = 0.0
        pivot = QPointF(0.0, 0.0)

    resolved_img: Path | None = context.resolve_asset_path(relative_path=config.image)
    source_rect: tuple[int, int, int, int] | None = None
    if config.object_id is not None and resolved_img is not None:
        assets_path = (context.project_root / "assets") if context.project_root is not None else None
        try:
            backing_image, region = resolve_object_sheet_region(
                manifest_path=resolved_img,
                object_id=config.object_id,
                assets_path=assets_path,
            )
            resolved_img = backing_image
            source_rect = (region.x, region.y, region.width, region.height)
        except EngineError as exc:
            logger.warning(
                "Failed to resolve Object-Sheet region '%s' in '%s': %s",
                config.object_id,
                config.image,
                exc,
            )
            resolved_img = None
            source_rect = None

    static_drawing = StaticDrawing(
        image_path=resolved_img,
        source_rect=source_rect,
        drawbox=drawbox,
        draw_shadow=draw_shadow,
        anchor_offset_y=anchor_offset_y,
        elevation=elevation,
        flip_x=config.is_flipped_x,
        flip_y=config.is_flipped_y,
    )
    obstacle_poly = _calculate_obstacle_polygon(
        model=config,
        drawbox=drawbox,
        drawbox_rect=drawbox_rect,
        pivot=pivot,
        scene_ground_y=scene_ground_y,
        scene_height=scene_height,
    )
    return DrawableElement(
        element_id=drawing_id,
        drawing=static_drawing,
        movement=movement_gizmo,
        ground_y=ground_y,
        z_index=0,
        pivot=pivot,
        drawbox_rect=drawbox_rect,
        base_scale=base_scale,
        perspective_scaling=perspective_scaling,
        scene_ground_y=scene_ground_y,
        blocks_movement=config.blocks_movement,
        obstacle_polygon=obstacle_poly,
        is_animated=is_moving and movement_gizmo is not None,
        visible=is_visible,
        context=context,
        scene_height=scene_height,
    )


def project_animated_sprite_drawing(
    *,
    config: DrawingBaseModel,
    context: DocumentContext,
    drawing_id: str,
    scene_height: float,
    layer_visible: bool,
) -> DrawableElement:
    """Projects an AnimatedSpriteDrawingModel into a DrawableElement."""
    assert isinstance(config, AnimatedSpriteDrawingModel)
    entity_visible = context.get_entity_visible(entity_id=drawing_id)
    is_visible = layer_visible and entity_visible

    drawbox = config.drawbox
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
    elif isinstance(config.movement, BaseMovementConfig):
        spawn = config.movement.get_initial_spawn_position()
        pivot_x = float(spawn.x)
        scene_ground_y = float(spawn.y)
        ground_y = scene_height - scene_ground_y
        pivot = QPointF(pivot_x, ground_y)
    else:
        ground_y = 0.0
        scene_ground_y = 0.0
        pivot = QPointF(0.0, 0.0)

    resolved_manifest = context.resolve_asset_path(relative_path=config.image)
    manifest_defaults = (
        load_sprite_manifest_defaults(manifest_path=resolved_manifest) if resolved_manifest is not None else None
    )
    resolved_visuals = resolve_sprite_visuals(
        draw_shadow=config.draw_shadow,
        anchor_offset_y=config.anchor_offset_y,
        elevation=config.elevation,
        manifest_defaults=manifest_defaults,
    )
    animated_drawing = AnimatedDrawing(
        manifest_path=resolved_manifest,
        drawbox=config.drawbox,
        draw_shadow=resolved_visuals.draw_shadow,
        anchor_offset_y=float(resolved_visuals.anchor_offset_y),
        elevation=float(resolved_visuals.elevation),
        frame_index=0,
    )
    movement_gizmo = create_projected_movement_gizmo(
        movement=config.movement,
        scene_height=scene_height,
        elevation=float(resolved_visuals.elevation),
        context=context,
        drawing_id=drawing_id,
    )
    obstacle_poly = _calculate_obstacle_polygon(
        model=config,
        drawbox=drawbox,
        drawbox_rect=drawbox_rect,
        pivot=pivot,
        scene_ground_y=scene_ground_y,
        scene_height=scene_height,
    )
    effective_scaling = resolve_perspective_scaling(
        entity_scaling=config.perspective_scaling,
        is_inheriting_scene_scaling=config.is_inheriting_perspective,
        scene_scaling=context.scene.scenery.perspective_scaling,
    )
    return DrawableElement(
        element_id=drawing_id,
        drawing=animated_drawing,
        movement=movement_gizmo,
        ground_y=ground_y,
        z_index=0,
        pivot=pivot,
        drawbox_rect=drawbox_rect,
        base_scale=float(config.scale),
        perspective_scaling=effective_scaling,
        scene_ground_y=scene_ground_y,
        blocks_movement=config.blocks_movement,
        obstacle_polygon=obstacle_poly,
        is_animated=True,
        visible=is_visible,
        context=context,
        scene_height=scene_height,
    )
