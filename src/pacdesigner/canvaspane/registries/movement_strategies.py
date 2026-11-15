"""Default movement trajectory projection strategies registered in the canvas registry."""

from pacdesigner.canvaspane.movement_gizmos import EllipseMovementGizmo, PatrolMovementGizmo
from pacdesigner.canvaspane.protocols import MovementGizmo
from pacdesigner.canvaspane.movement_gizmos import (
    StationaryTrajectoryGuide,
)
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig


def project_patrol_trajectory(
    *,
    config: BaseMovementConfig,
    scene_height: float,
    render_y_offset: float = 0.0,
    context: object | None = None,
    drawing_id: str = "",
) -> MovementGizmo:
    """Projects PatrolMovementConfig into PatrolMovementGizmo."""
    del render_y_offset
    assert isinstance(config, PatrolMovementConfig)
    from pacdesigner.state.document_context import DocumentContext

    ctx = context if isinstance(context, DocumentContext) else None
    return PatrolMovementGizmo(
        config=config,
        scene_height=scene_height,
        context=ctx,
        drawing_id=drawing_id,
    )


def project_ellipse_trajectory(
    *,
    config: BaseMovementConfig,
    scene_height: float,
    render_y_offset: float = 0.0,
    context: object | None = None,
    drawing_id: str = "",
) -> MovementGizmo:
    """Projects EllipseMovementConfig into EllipseMovementGizmo."""
    assert isinstance(config, EllipseMovementConfig)
    from pacdesigner.state.document_context import DocumentContext

    ctx = context if isinstance(context, DocumentContext) else None
    return EllipseMovementGizmo(
        config=config,
        scene_height=scene_height,
        render_y_offset=render_y_offset,
        context=ctx,
        drawing_id=drawing_id,
    )


def project_stationary_trajectory(
    *,
    config: BaseMovementConfig,
    scene_height: float,
    render_y_offset: float = 0.0,
) -> MovementGizmo:
    """Projects fallback stationary trajectory guide."""
    del config, scene_height, render_y_offset
    return StationaryTrajectoryGuide()
