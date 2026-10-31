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
