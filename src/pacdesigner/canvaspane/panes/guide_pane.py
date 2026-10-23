"""Neutral reference guides canvas pane (Z=2)."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.scene_model import CanvasSceneModel


class GuidePane:
    """Renders neutral reference lines, walkboxes, hotspot outlines, and trajectories.

    Stacking order: Z = 2.
    Visibility: Toggleable globally (e.g. Toolbar "Show Guides").
    Mouse handling: 0% interactive. All mouse event handlers unconditionally return False.
    """

    def __init__(self, *, model: CanvasSceneModel, active: bool = True) -> None:
        """Initializes GuidePane with a reference to the shared scene model.

        Args:
            model: The shared CanvasSceneModel instance.
            active: Initial active state (default: True).
        """
        self._model = model
        self._active = active

    @property
    def name(self) -> str:
        """Returns the unique name identifier of the pane."""
        return "guide_pane"

    @property
    def z_index(self) -> int:
        """Returns the stacking depth order (Z=2)."""
        return 2

    @property
    def is_active(self) -> bool:
        """Indicates whether reference guides are active and rendered."""
        return self._active

    def set_active(self, *, active: bool) -> None:
        """Toggles rendering of the reference guides overlay.

        Args:
            active: True to enable reference guide lines, False to hide.
        """
        self._active = active

    def draw(self, *, painter: QPainter) -> None:
        """Renders neutral reference outlines and gizmos for visible elements.

        Args:
            painter: The QPainter instance to draw into.
        """
        for element in self._model.elements:
            if element.is_visible_in_guide_pane:
                element.draw_guide_pane(painter=painter)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press. Unconditionally returns False (passive overlay)."""
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse move. Unconditionally returns False (passive overlay)."""
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse release. Unconditionally returns False (passive overlay)."""
        return False
