"""Default drawing projection strategies registered in the canvas registry."""

import logging
from pathlib import Path
from typing import Any

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.drawing import AnimatedDrawing, StaticDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.registries.registries import create_projected_movement_gizmo
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.drawings import DrawingBaseModel, PerspectiveScalingModel, resolve_perspective_scaling
from pacframework.exceptions import EngineError
from pacframework.rendering.animation.models import (
    load_sprite_manifest_defaults,
    resolve_sprite_visuals,
)
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.object_sheet import resolve_object_sheet_region

logger = logging.getLogger(__name__)


def _calculate_obstacle_polygon(
    *,
    model: DrawingBaseModel,
    pivot: QPointF,
    scene_ground_y: float,
    scene_height: float,
) -> QPolygonF | None:
    """Calculates pathfinding obstacle footprint polygon coordinates if blocking is enabled."""
    if not model.blocks_movement:
        return None

    if model.obstacle_width is not None:
        effective_width = float(model.obstacle_width)
    elif model.width is not None:
        effective_width = float(model.width)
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
    movement_gizmo: Any = None
    perspective_scaling: PerspectiveScalingModel | None = None
    draw_shadow = False
    elevation = float(config.elevation if config.elevation is not None else 0)
    anchor_offset_y = float(config.anchor_offset_y if config.anchor_offset_y is not None else 0)

    if isinstance(config, MovingImageDrawingModel):
        perspective_scaling = resolve_perspective_scaling(
            entity_scaling=config.perspective_scaling,
            is_inheriting_scene_scaling=config.is_inheriting_perspective,
            scene_scaling=context.scene.scenery.perspective_scaling,
        )
        draw_shadow = config.draw_shadow
        spawn = (
            config.movement.get_initial_spawn_position()
            if isinstance(config.movement, BaseMovementConfig)
            else Point(x=0.0, y=0.0)
        )
        movement_gizmo = (
            create_projected_movement_gizmo(
                movement=config.movement,
                scene_height=scene_height,
                elevation=elevation,
                context=context,
                drawing_id=drawing_id,
            )
            if config.movement is not None
            else None
        )
        ground_pos = spawn
    else:
        ground_pos = Point(x=float(config.position.x), y=float(config.position.y))

    scene_ground_y = float(ground_pos.y)
    ground_y = scene_height - scene_ground_y
    pivot = QPointF(float(ground_pos.x), ground_y)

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
        position=ground_pos,
        width=config.width,
        height=config.height,
        draw_shadow=draw_shadow,
        anchor_offset_y=anchor_offset_y,
        elevation=elevation,
        flip_x=config.is_flipped_x,
        flip_y=config.is_flipped_y,
    )
    obstacle_poly = _calculate_obstacle_polygon(
        model=config,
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
        base_width=config.width,
        base_height=config.height,
        base_scale=1.0,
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

    if isinstance(config.movement, BaseMovementConfig):
        spawn = config.movement.get_initial_spawn_position()
    else:
        spawn = Point(x=0.0, y=0.0)

    scene_ground_y = float(spawn.y)
    ground_y = scene_height - scene_ground_y
    pivot = QPointF(float(spawn.x), ground_y)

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
        position=spawn,
        width=config.width,
        height=config.height,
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
        base_width=config.width,
        base_height=config.height,
        base_scale=1.0,
        perspective_scaling=effective_scaling,
        scene_ground_y=scene_ground_y,
        blocks_movement=config.blocks_movement,
        obstacle_polygon=obstacle_poly,
        is_animated=True,
        visible=is_visible,
        context=context,
        scene_height=scene_height,
    )
