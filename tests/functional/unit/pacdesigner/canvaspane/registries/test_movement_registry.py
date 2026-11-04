"""Tests for canvas movement trajectory registry strategies and fallback handling."""

from pacdesigner.canvaspane.movement_gizmos import EllipseMovementGizmo, PatrolMovementGizmo
from pacdesigner.canvaspane.registries.bootstrap import reset_canvas_projector_registries
from pacdesigner.canvaspane.registries.movement_registry import (
    create_projected_movement_gizmo,
    movement_trajectory_registry,
)
from pacdesigner.canvaspane.trajectories import (
    StationaryTrajectoryGuide,
)
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point


class CustomUnknownMovement(BaseMovementConfig):
    """Custom movement without registered trajectory projector."""


def test_patrol_movement_trajectory_projection() -> None:
    """Verifies that PatrolMovementConfig resolves to PatrolMovementGizmo."""
    reset_canvas_projector_registries()
    config = PatrolMovementConfig(waypoints=[Point(x=10.0, y=20.0), Point(x=30.0, y=40.0)])
    gizmo = create_projected_movement_gizmo(
        movement=config,
        scene_height=600.0,
        render_y_offset=0.0,
    )
    assert isinstance(gizmo, PatrolMovementGizmo)


def test_ellipse_movement_trajectory_projection() -> None:
    """Verifies that EllipseMovementConfig resolves to EllipseMovementGizmo."""
    reset_canvas_projector_registries()
    config = EllipseMovementConfig(
        center=Point(x=100.0, y=100.0),
        radius_x=50.0,
        radius_y=20.0,
    )
    gizmo = create_projected_movement_gizmo(
        movement=config,
        scene_height=600.0,
        render_y_offset=10.0,
    )
    assert isinstance(gizmo, EllipseMovementGizmo)


def test_custom_unknown_movement_trajectory_fallback() -> None:
    """Verifies that unregistered movement configs gracefully fall back to StationaryTrajectoryGuide."""
    reset_canvas_projector_registries()
    config = CustomUnknownMovement()
    gizmo = create_projected_movement_gizmo(
        movement=config,
        scene_height=600.0,
        render_y_offset=0.0,
    )
    assert isinstance(gizmo, StationaryTrajectoryGuide)


def test_custom_movement_registration() -> None:
    """Verifies that third-party / external movement types can be dynamically registered."""
    reset_canvas_projector_registries()

    class CustomTrajectory(StationaryTrajectoryGuide):
        pass

    movement_trajectory_registry.register(
        type_name="custom_movement",
        config_model=CustomUnknownMovement,
        factory=lambda *, config, scene_height, render_y_offset=0.0, context=None, drawing_id="": CustomTrajectory(),
    )

    gizmo = create_projected_movement_gizmo(
        movement=CustomUnknownMovement(),
        scene_height=600.0,
    )
    assert isinstance(gizmo, CustomTrajectory)
