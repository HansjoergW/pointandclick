"""Canvas projection strategies and registries package."""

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

__all__ = [
    "DrawingProjectorCallable",
    "MovementTrajectoryProjectorCallable",
    "create_projected_drawing",
    "create_projected_movement_gizmo",
    "drawing_projector_registry",
    "movement_trajectory_registry",
]
