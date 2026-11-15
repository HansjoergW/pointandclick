"""Canvas projection strategies and registries package."""

from pacdesigner.canvaspane.registries.drawing_strategies import (
    project_animated_sprite_drawing,
    project_static_image_drawing,
)
from pacdesigner.canvaspane.registries.movement_strategies import (
    project_ellipse_trajectory,
    project_patrol_trajectory,
)
from pacdesigner.canvaspane.registries.registries import (
    DrawingProjectorCallable,
    MovementTrajectoryProjectorCallable,
    create_projected_drawing,
    create_projected_movement_gizmo,
    drawing_projector_registry,
    movement_trajectory_registry,
)
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def register_default_canvas_projectors() -> None:
    """Registers built-in drawing and movement trajectory projection strategies into canvas registries."""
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

    if not drawing_projector_registry.has(type_name="moving_image"):
        drawing_projector_registry.register(
            type_name="moving_image",
            config_model=MovingImageDrawingModel,
            factory=project_static_image_drawing,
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
