"""Canvas projection strategies and registries package."""

from pacdesigner.canvaspane.registries.bootstrap import (
    register_default_canvas_projectors,
    reset_canvas_projector_registries,
)
from pacdesigner.canvaspane.registries.drawing_registry import (
    create_projected_drawing,
    drawing_projector_registry,
)
from pacdesigner.canvaspane.registries.movement_registry import (
    create_projected_movement_gizmo,
    movement_trajectory_registry,
)
from pacdesigner.canvaspane.registries.protocols import (
    DrawingProjectorCallable,
    MovementTrajectoryProjectorCallable,
)

# Auto-register defaults on package import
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
