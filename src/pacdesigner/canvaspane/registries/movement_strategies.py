"""Default movement trajectory projection strategies registered in the canvas registry."""

from pacdesigner.canvaspane.protocols import MovementGizmo
from pacdesigner.canvaspane.trajectories import (
    EllipseTrajectoryGuide,
    PatrolTrajectoryGuide,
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
) -> MovementGizmo:
    """Projects PatrolMovementConfig into PatrolTrajectoryGuide."""
    del render_y_offset
    assert isinstance(config, PatrolMovementConfig)
    return PatrolTrajectoryGuide(
        config=config,
        scene_height=scene_height,
    )


def project_ellipse_trajectory(
    *,
    config: BaseMovementConfig,
    scene_height: float,
    render_y_offset: float = 0.0,
) -> MovementGizmo:
    """Projects EllipseMovementConfig into EllipseTrajectoryGuide."""
    assert isinstance(config, EllipseMovementConfig)
    return EllipseTrajectoryGuide(
        config=config,
        scene_height=scene_height,
        render_y_offset=render_y_offset,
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
