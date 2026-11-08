"""Drawable projection functions for static images, animated sprites, and player character."""

from PySide6.QtCore import QPointF

from pacdesigner.canvaspane.drawing import AnimatedDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.registries.drawing_registry import create_projected_drawing
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.drawings import DrawingBaseModel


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
    return create_projected_drawing(
        context=context,
        drawing_id=drawing_id,
        model=model,
        layer_visible=layer_visible,
        scene_height=scene_height,
    )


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
        base_scale=1.5,
        perspective_scaling=player_config.perspective_scaling,
        scene_ground_y=scene_start_y,
        visible=True,
        context=context,
        scene_height=scene_height,
    )
