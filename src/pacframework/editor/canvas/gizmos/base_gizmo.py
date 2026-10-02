"""Base gizmo protocol and hit-testing primitives for interactive canvas tools."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.editor.canvas.viewport_camera import EditorCamera
    from pacframework.editor.state.editor_context import EditorContext, SelectionTarget


class BaseGizmo(ABC):
    """Abstract base class for all interactive editor manipulation gizmos."""

    @abstractmethod
    def draw(self, *, camera: "EditorCamera", context: "EditorContext") -> None:
        """Render the gizmo elements using Arcade drawing primitives.

        Args:
            camera: Active EditorCamera for world-to-screen coordinate mapping.
            context: Active EditorContext with scene data and selection states.
        """

    @abstractmethod
    def hit_test(
        self,
        *,
        world_x: float,
        world_y: float,
        camera: "EditorCamera",
        context: "EditorContext",
    ) -> "SelectionTarget | None":
        """Test if a given world coordinate hits an interactive handle or polygon on this gizmo.

        Args:
            world_x: Target world horizontal coordinate.
            world_y: Target world vertical coordinate.
            camera: Active EditorCamera for handle size calculations.
            context: Active EditorContext.

        Returns:
            SelectionTarget identifying what was clicked/hovered, or None if missed.
        """
