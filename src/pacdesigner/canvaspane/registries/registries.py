"""Unified canvas projection strategies and registries module for PacDesigner.

Consolidates projector registries, strategy protocols, bootstrap setup,
and projection factory functions into a cohesive subsystem.
"""

import logging
from typing import Any, Protocol

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.protocols import MovementGizmo
from pacdesigner.canvaspane.trajectories import StationaryTrajectoryGuide
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.registries.registry import ComponentRegistry
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Protocols
# ---------------------------------------------------------------------------


class DrawingProjectorCallable(Protocol):
    """Protocol for callables projecting a DrawingBaseModel into a DrawableElement."""

    def __call__(
        self,
        *,
        config: Any,
        context: DocumentContext,
        drawing_id: str,
        scene_height: float,
        layer_visible: bool,
    ) -> DrawableElement | None:
        """Projects a drawing model into a canvas element."""
        ...


class MovementTrajectoryProjectorCallable(Protocol):
    """Protocol for callables projecting a BaseMovementConfig into a MovementGizmo."""

    def __call__(
        self,
        *,
        config: Any,
        scene_height: float,
        render_y_offset: float = ...,
    ) -> MovementGizmo | None:
        """Projects a movement configuration into a movement trajectory gizmo."""
        ...


# ---------------------------------------------------------------------------
# Registries Singletons
# ---------------------------------------------------------------------------

drawing_projector_registry = ComponentRegistry[DrawingBaseModel, DrawableElement](name="drawing_projectors")
movement_trajectory_registry = ComponentRegistry[BaseMovementConfig, MovementGizmo](name="movement_trajectories")


# ---------------------------------------------------------------------------
# Factory Functions
# ---------------------------------------------------------------------------


def create_projected_drawing(
    *,
    context: DocumentContext,
    drawing_id: str,
    model: DrawingBaseModel,
    layer_visible: bool,
    scene_height: float,
) -> DrawableElement | None:
    """Projects a DrawingBaseModel into a DrawableElement via the registry with graceful fallback.

    Args:
        context: DocumentContext for assets and entity visibility.
        drawing_id: Unique drawing identifier.
        model: Concrete DrawingBaseModel.
        layer_visible: Master visibility of the drawings layer.
        scene_height: Scene height for inverted-Y calculations.

    Returns:
        Projected DrawableElement, or None if projection fails or type is unregistered.
    """
    try:
        factory = drawing_projector_registry.create(
            config=model,
            context=context,
            drawing_id=drawing_id,
            scene_height=scene_height,
            layer_visible=layer_visible,
        )
        return factory  # type: ignore[no-any-return]
    except ValueError:
        logger.warning(
            "Unregistered drawing model type '%s' for drawing '%s'. Gracefully ignoring.",
            type(model),
            drawing_id,
        )
        return None


def create_projected_movement_gizmo(
    *,
    movement: BaseMovementConfig | None,
    scene_height: float,
    render_y_offset: float = 0.0,
    context: object | None = None,
    drawing_id: str = "",
) -> MovementGizmo | None:
    """Projects a BaseMovementConfig into a MovementGizmo with graceful fallback.

    Args:
        movement: Concrete movement configuration model, or None.
        scene_height: Scene height for inverted-Y coordinate translation.
        render_y_offset: Vertical rendering offset for trajectory alignment.
        context: Optional DocumentContext for command history dispatch.
        drawing_id: Unique identifier of owner drawing.

    Returns:
        MovementGizmo instance, falling back to StationaryTrajectoryGuide if movement is unrecognized.
    """
    if movement is None:
        return None

    try:
        return movement_trajectory_registry.create(
            config=movement,
            scene_height=scene_height,
            render_y_offset=render_y_offset,
            context=context,
            drawing_id=drawing_id,
        )
    except ValueError:
        logger.info(
            "Unregistered movement type '%s'. Falling back to StationaryTrajectoryGuide.",
            type(movement),
        )
        return StationaryTrajectoryGuide()


# ---------------------------------------------------------------------------
# Bootstrap & Reset Routines
# ---------------------------------------------------------------------------


def register_default_canvas_projectors() -> None:
    """Registers built-in drawing and movement trajectory projection strategies into canvas registries."""
    from pacdesigner.canvaspane.registries.drawing_strategies import (
        project_animated_sprite_drawing,
        project_static_image_drawing,
    )
    from pacdesigner.canvaspane.registries.movement_strategies import (
        project_ellipse_trajectory,
        project_patrol_trajectory,
    )

    if not drawing_projector_registry.has(type_name="static_image"):
        drawing_projector_registry.register(
            type_name="static_image",
            config_model=StaticImageDrawingModel,
            factory=project_static_image_drawing,
        )

    if not drawing_projector_registry.has(type_name="animated_sprite"):
        drawing_projector_registry.register(
            type_name="animated_sprite",
            config_model=AnimatedSpriteDrawingModel,
            factory=project_animated_sprite_drawing,
        )

    if not movement_trajectory_registry.has(type_name="patrol"):
        movement_trajectory_registry.register(
            type_name="patrol",
            config_model=PatrolMovementConfig,
            factory=project_patrol_trajectory,
        )

    if not movement_trajectory_registry.has(type_name="ellipse"):
        movement_trajectory_registry.register(
            type_name="ellipse",
            config_model=EllipseMovementConfig,
            factory=project_ellipse_trajectory,
        )


def reset_canvas_projector_registries() -> None:
    """Clears and re-registers default canvas projectors (useful for clean unit test fixtures)."""
    drawing_projector_registry._registry.clear()
    movement_trajectory_registry._registry.clear()
    register_default_canvas_projectors()


__all__ = [
    "DrawingProjectorCallable",
    "MovementTrajectoryProjectorCallable",
    "create_projected_drawing",
    "create_projected_movement_gizmo",
    "drawing_projector_registry",
    "movement_trajectory_registry",
    "register_default_canvas_projectors",
    "reset_canvas_projector_registries",
]
