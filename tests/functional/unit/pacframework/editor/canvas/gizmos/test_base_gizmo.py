"""Unit tests for pacframework.editor.canvas.gizmos.base_gizmo."""

import pytest

from pacframework.editor.canvas.gizmos.base_gizmo import BaseGizmo
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.editor_context import EditorContext, SelectionTarget


class DummyGizmo(BaseGizmo):
    """Concrete implementation of BaseGizmo for testing abstract interface."""

    def draw(self, *, camera: EditorCamera, context: EditorContext) -> None:
        """Test draw implementation."""

    def hit_test(
        self,
        *,
        world_x: float,
        world_y: float,
        camera: EditorCamera,
        context: EditorContext,
    ) -> SelectionTarget | None:
        """Test hit_test implementation."""
        return None


def test_base_gizmo_subclass_instantiation() -> None:
    """Verifies that concrete subclasses of BaseGizmo can be instantiated and executed."""
    gizmo = DummyGizmo()
    cam = EditorCamera()
    ctx = EditorContext.create_new(scene_id="dummy_scene")

    gizmo.draw(camera=cam, context=ctx)
    hit = gizmo.hit_test(world_x=0.0, world_y=0.0, camera=cam, context=ctx)
    assert hit is None


def test_base_gizmo_abstract_enforcement() -> None:
    """Verifies that BaseGizmo cannot be instantiated directly."""
    with pytest.raises(TypeError):
        BaseGizmo()  # type: ignore[abstract]
