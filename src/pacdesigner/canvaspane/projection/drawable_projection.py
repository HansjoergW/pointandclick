"""Drawable projection functions for static images, animated sprites, and player preview."""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.drawing.animated_drawing import AnimatedDrawing
from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.protocols import MovementGizmo
from pacdesigner.canvaspane.trajectories import EllipseTrajectoryGuide, PatrolTrajectoryGuide
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import BoundingBox, create_ground_obstacle
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.layout import calculate_drawbox_rect, project_bottom_left_to_top_left


def _calculate_obstacle_polygon(
    *,
    model: DrawingBaseModel,
    drawbox: BoundingBox | None,
    drawbox_rect: QRectF | None,
    pivot: QPointF,
    scene_ground_y: float,
    scene_height: float,
) -> QPolygonF | None:
    """Computes canonical obstacle polygon if drawing blocks movement."""
    if not model.blocks_movement:
        return None

    depth_y = float(model.obstacle_depth_y)
    width = float(model.obstacle_width) if model.obstacle_width is not None else None

    if drawbox is not None:
        ground_offset = float(model.ground_offset)
        ground_pivot_y = float(drawbox.bottom_left.y + ground_offset)
        poly = drawbox.to_obstacle_polygon(ground_pivot_y=ground_pivot_y, depth_y=depth_y, width=width)
        return QPolygonF([QPointF(float(p.x), scene_height - float(p.y)) for p in poly.vertices])

    center_x = pivot.x()
    eff_w = width if width is not None else (drawbox_rect.width() if drawbox_rect is not None else 32.0)
    poly = create_ground_obstacle(
        center_x=center_x,
        ground_pivot_y=scene_ground_y,
        width=eff_w,
        depth_y=depth_y,
    )
    return QPolygonF([QPointF(float(p.x), scene_height - float(p.y)) for p in poly.vertices])


def _resolve_movement_gizmo(
    *,
    model: AnimatedSpriteDrawingModel,
    scene_height: float,
) -> MovementGizmo | None:
    """Resolves and instantiates movement trajectory guide strategy."""
    if isinstance(model.movement, PatrolMovementConfig):
        return PatrolTrajectoryGuide(
            config=model.movement,
            scene_height=scene_height,
        )
    if isinstance(model.movement, EllipseMovementConfig):
        return EllipseTrajectoryGuide(
            config=model.movement,
            scene_height=scene_height,
            render_y_offset=float(model.effective_render_y_offset),
        )
    return None


def _create_static_image_element(
    *,
    context: DocumentContext,
    drawing_id: str,
    model: StaticImageDrawingModel,
    scene_height: float,
    is_visible: bool,
) -> DrawableElement:
    """Creates a DrawableElement from a StaticImageDrawingModel."""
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
    obstacle_poly = _calculate_obstacle_polygon(
        model=model,
        drawbox=drawbox,
        drawbox_rect=drawbox_rect,
        pivot=pivot,
        scene_ground_y=scene_ground_y,
        scene_height=scene_height,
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
        obstacle_polygon=obstacle_poly,
        is_animated=False,
        visible=is_visible,
    )


def _create_animated_sprite_element(
    *,
    context: DocumentContext,
    drawing_id: str,
    model: AnimatedSpriteDrawingModel,
    scene_height: float,
    is_visible: bool,
) -> DrawableElement:
    """Creates a DrawableElement from an AnimatedSpriteDrawingModel."""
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
    movement_gizmo = _resolve_movement_gizmo(model=model, scene_height=scene_height)
    obstacle_poly = _calculate_obstacle_polygon(
        model=model,
        drawbox=drawbox,
        drawbox_rect=drawbox_rect,
        pivot=pivot,
        scene_ground_y=scene_ground_y,
        scene_height=scene_height,
    )
    return DrawableElement(
        element_id=drawing_id,
        drawing=animated_drawing,
        movement=movement_gizmo,
        ground_y=ground_y,
        z_index=0,
        pivot=pivot,
        drawbox_rect=drawbox_rect,
        base_scale=float(model.scale),
        perspective_scaling=model.perspective_scaling,
        scene_ground_y=scene_ground_y,
        blocks_movement=model.blocks_movement,
        obstacle_polygon=obstacle_poly,
        is_animated=True,
        visible=is_visible,
    )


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
        return _create_static_image_element(
            context=context,
            drawing_id=drawing_id,
            model=model,
            scene_height=scene_height,
            is_visible=is_visible,
        )

    if isinstance(model, AnimatedSpriteDrawingModel):
        return _create_animated_sprite_element(
            context=context,
            drawing_id=drawing_id,
            model=model,
            scene_height=scene_height,
            is_visible=is_visible,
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
