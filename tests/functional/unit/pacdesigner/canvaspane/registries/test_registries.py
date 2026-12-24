"""Consolidated unit tests for PacDesigner canvaspane registries."""

import pytest

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.movement_gizmos import (
    EllipseMovementGizmo,
    PatrolMovementGizmo,
    StationaryTrajectoryGuide,
)
from pacdesigner.canvaspane.registries import reset_canvas_projector_registries
from pacdesigner.canvaspane.registries.registries import (
    create_projected_drawing,
    create_projected_movement_gizmo,
    movement_trajectory_registry,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.fixture(autouse=True)
def _ensure_canvas_projectors_registered() -> None:
    """Guarantee isolated canvas projector registries under pytest-xdist workers."""
    reset_canvas_projector_registries()


class DummyDrawingModel(DrawingBaseModel):
    """Dummy drawing model for registry testing."""


class DummyMovementConfig(BaseMovementConfig):
    """Dummy movement configuration for registry testing."""


class CustomUnregisteredDrawing(DrawingBaseModel):
    """Unregistered custom drawing model."""


class CustomUnregisteredMovement(BaseMovementConfig):
    """Unregistered custom movement configuration."""


@pytest.mark.spec("F-DSN-CANVAS-006-C-003")
def test_drawing_registry_unregistered_graceful_fallback() -> None:
    """Verifies that an unregistered drawing model gracefully returns None instead of raising."""
    context = DocumentContext()
    model = CustomUnregisteredDrawing(id="custom")
    result = create_projected_drawing(
        context=context,
        drawing_id="custom",
        model=model,
        layer_visible=True,
        scene_height=600.0,
    )
    assert result is None


def test_movement_registry_unregistered_graceful_fallback() -> None:
    """Verifies that an unregistered movement config gracefully returns StationaryTrajectoryGuide."""
    movement = CustomUnregisteredMovement()
    gizmo = create_projected_movement_gizmo(
        movement=movement,
        scene_height=600.0,
        render_y_offset=0.0,
    )
    assert isinstance(gizmo, StationaryTrajectoryGuide)


def test_movement_registry_none_returns_none() -> None:
    """Verifies that None movement returns None gizmo."""
    assert create_projected_movement_gizmo(movement=None, scene_height=600.0) is None


def test_drawing_registry_project_static_image() -> None:
    """Verifies that StaticImageDrawingModel projects to a valid DrawableElement."""
    reset_canvas_projector_registries()
    context = DocumentContext()
    model = StaticImageDrawingModel(id="barrel", image="test.png")
    element = create_projected_drawing(
        context=context,
        drawing_id="barrel",
        model=model,
        layer_visible=True,
        scene_height=600.0,
    )
    assert isinstance(element, DrawableElement)
    assert element.id == "barrel"
    assert not element.is_animated


def test_drawing_registry_project_animated_sprite() -> None:
    """Verifies that AnimatedSpriteDrawingModel projects to a valid DrawableElement."""
    reset_canvas_projector_registries()
    context = DocumentContext()
    movement = PatrolMovementConfig(waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=10)])
    model = AnimatedSpriteDrawingModel(id="torch", image="torch.json", movement=movement)
    element = create_projected_drawing(
        context=context,
        drawing_id="torch",
        model=model,
        layer_visible=True,
        scene_height=600.0,
    )
    assert isinstance(element, DrawableElement)
    assert element.id == "torch"
    assert element.is_animated


def test_patrol_movement_trajectory_projection() -> None:
    """Verifies that PatrolMovementConfig resolves to PatrolMovementGizmo."""
    reset_canvas_projector_registries()
    config = PatrolMovementConfig(waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=30, y=40)])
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
        center=PixelPoint(x=100, y=100),
        radius_x=50,
        radius_y=20,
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
    config = CustomUnregisteredMovement()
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
        config_model=CustomUnregisteredMovement,
        factory=lambda *, config, scene_height, render_y_offset=0.0, context=None, drawing_id="": CustomTrajectory(),
    )

    gizmo = create_projected_movement_gizmo(
        movement=CustomUnregisteredMovement(),
        scene_height=600.0,
    )
    assert isinstance(gizmo, CustomTrajectory)
