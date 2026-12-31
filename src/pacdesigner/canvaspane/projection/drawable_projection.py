"""Drawable projection functions for static images, animated sprites, and player character."""

from PySide6.QtCore import QPointF

from pacdesigner.canvaspane.drawing import AnimatedDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.registries import create_projected_drawing
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.drawings import DrawingBaseModel, resolve_perspective_scaling
from pacframework.rendering.animation.models import (
    load_sprite_manifest_defaults,
    resolve_sprite_visuals,
)


def create_drawable_element(
    *,
    context: DocumentContext,
    drawing_id: str,
    model: DrawingBaseModel,
    layer_visible: bool,
    scene_height: float,
) -> DrawableElement | None:
    """Instantiates a DrawableElement from a DrawingBaseModel via the drawing projection registry.

    Args:
        context: Active DocumentContext used for resolving asset paths and entity visibility.
        drawing_id: Unique drawing identifier.
        model: DrawingBaseModel configuration.
        layer_visible: Whether the drawings layer is currently visible.
        scene_height: Scene height for inverted-Y coordinate translation.

    Returns:
        DrawableElement instance, or None if drawing model is unrecognized or projection fails.
    """
    elem = create_projected_drawing(
        context=context,
        drawing_id=drawing_id,
        model=model,
        layer_visible=layer_visible,
        scene_height=scene_height,
    )
    if elem is not None:
        emitter = context.get_drawing_audio_emitter(drawing_id=drawing_id)
        audio_guide_visible = context.get_item_visible(entity_id=f"{drawing_id}:audio", pane="guide")
        elem.set_audio_emitter(emitter=emitter, guide_visible=audio_guide_visible)
    return elem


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

    player_manifest = context.resolve_asset_path(relative_path="shared/sprites/player/player.yaml")
    manifest_defaults = (
        load_sprite_manifest_defaults(manifest_path=player_manifest) if player_manifest is not None else None
    )
    resolved_visuals = resolve_sprite_visuals(
        draw_shadow=player_config.draw_shadow,
        anchor_offset_y=player_config.anchor_offset_y,
        elevation=player_config.elevation,
        manifest_defaults=manifest_defaults,
    )
    drawing = AnimatedDrawing(
        manifest_path=player_manifest,
        draw_shadow=resolved_visuals.draw_shadow,
        anchor_offset_y=float(resolved_visuals.anchor_offset_y),
        elevation=float(resolved_visuals.elevation),
    )
    scene_start_y = float(player_config.start_point.y)
    spawn_point = QPointF(float(player_config.start_point.x), scene_height - scene_start_y)
    effective_scaling = resolve_perspective_scaling(
        entity_scaling=player_config.perspective_scaling,
        is_inheriting_scene_scaling=player_config.is_inheriting_perspective,
        scene_scaling=scene.scenery.perspective_scaling,
    )
    return PlayerCharacterElement(
        element_id="player",
        drawing=drawing,
        spawn_point=spawn_point,
        base_scale=1.5,
        perspective_scaling=effective_scaling,
        scene_ground_y=scene_start_y,
        visible=True,
        context=context,
        scene_height=scene_height,
    )
