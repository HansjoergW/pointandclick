"""Movement trajectory registry managing canvas movement gizmo factories."""

import logging

from pacdesigner.canvaspane.protocols import MovementGizmo
from pacdesigner.canvaspane.trajectories import StationaryTrajectoryGuide
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.registries.registry import ComponentRegistry

logger = logging.getLogger(__name__)

# Module singleton registry for movement trajectory gizmos
movement_trajectory_registry = ComponentRegistry[BaseMovementConfig, MovementGizmo](name="movement_trajectories")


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
