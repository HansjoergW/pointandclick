"""Base interface and protocol for canvas interaction tools.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from PySide6.QtGui import QKeyEvent, QMouseEvent

if TYPE_CHECKING:
    from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
    from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene


class CanvasTool(ABC):
    """Abstract base class defining lifecycle and event handlers for canvas tools."""

    def __init__(self) -> None:
        """Initialize base CanvasTool."""
        self._view: SceneCanvasView | None = None
        self._scene: SceneGraphicsScene | None = None

    @abstractmethod
    def tool_id(self) -> str:
        """Return unique tool identifier."""
        ...

    def activate(self, *, view: "SceneCanvasView", scene: "SceneGraphicsScene") -> None:
        """Activate tool and bind to canvas view and graphics scene.

        Args:
            view: Active SceneCanvasView instance.
            scene: Active SceneGraphicsScene instance.
        """
        self._view = view
        self._scene = scene

    def deactivate(self) -> None:
        """Deactivate tool, clear temporary previews, and reset canvas viewport cursor."""
        if self._view is not None:
            self._view.unsetCursor()
        self._view = None
        self._scene = None

    def mouse_press(self, *, event: QMouseEvent) -> bool:
        """Handle mouse press event. Return True if event was handled and consumed."""
        return False

    def mouse_move(self, *, event: QMouseEvent) -> bool:
        """Handle mouse move event. Return True if event was handled and consumed."""
        return False

    def mouse_release(self, *, event: QMouseEvent) -> bool:
        """Handle mouse release event. Return True if event was handled and consumed."""
        return False

    def key_press(self, *, event: QKeyEvent) -> bool:
        """Handle key press event. Return True if event was handled and consumed."""
        return False
