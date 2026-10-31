"""Tests for canvas drawing projector registry and movement trajectory registry."""

from pacdesigner.canvaspane.registries.drawing_registry import (
    create_projected_drawing,
)
from pacdesigner.canvaspane.registries.movement_registry import (
    create_projected_movement_gizmo,
)
from pacdesigner.canvaspane.trajectories import StationaryTrajectoryGuide
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.scene.drawings import DrawingBaseModel


class DummyDrawingModel(DrawingBaseModel):
    """Dummy drawing model for registry testing."""


class DummyMovementConfig(BaseMovementConfig):
    """Dummy movement configuration for registry testing."""


class CustomUnregisteredDrawing(DrawingBaseModel):
    """Unregistered custom drawing model."""


class CustomUnregisteredMovement(BaseMovementConfig):
    """Unregistered custom movement configuration."""


def test_drawing_registry_unregistered_graceful_fallback() -> None:
    """Verifies that an unregistered drawing model gracefully returns None instead of raising."""
    from pacdesigner.state.document_context import DocumentContext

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
    from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
    from pacdesigner.canvaspane.registries.bootstrap import reset_canvas_projector_registries
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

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
    from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
    from pacdesigner.canvaspane.registries.bootstrap import reset_canvas_projector_registries
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
    from pacframework.core.navigation.geometry import Point
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    reset_canvas_projector_registries()
    context = DocumentContext()
    movement = PatrolMovementConfig(waypoints=[Point(x=0.0, y=0.0), Point(x=10.0, y=10.0)])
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
