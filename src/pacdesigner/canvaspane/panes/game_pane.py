"""Passive game world canvas pane (Z=1)."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.scene_model import CanvasSceneModel


class GamePane:
    """Renders passive visual elements of the game world (background, drawables, foreground).

    Stacking order: Z = 1.
    Mouse handling: 0% interactive. All mouse event handlers unconditionally return False.
    """

    def __init__(self, *, model: CanvasSceneModel, active: bool = True) -> None:
        """Initializes GamePane with a reference to the shared scene model.

        Args:
            model: The shared CanvasSceneModel instance.
            active: Initial active state (default: True).
        """
        self._model = model
        self._active = active

    @property
    def name(self) -> str:
        """Returns the unique name identifier of the pane."""
        return "game_pane"

    @property
    def z_index(self) -> int:
        """Returns the stacking depth order (Z=1)."""
        return 1

    @property
    def is_active(self) -> bool:
        """Indicates whether this pane is active and rendered."""
        return self._active

    def set_active(self, *, active: bool) -> None:
        """Activates or deactivates rendering for this pane.

        Args:
            active: True to enable rendering, False to disable.
        """
        self._active = active

    def draw(self, *, painter: QPainter) -> None:
        """Renders passive game world visuals for visible elements.

        Args:
            painter: The QPainter instance to draw into.
        """
        for element in self._model.elements:
            if element.is_visible_in_game_pane:
                element.draw_game_pane(painter=painter)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press. Unconditionally returns False (passive)."""
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse move. Unconditionally returns False (passive)."""
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse release. Unconditionally returns False (passive)."""
        return False
