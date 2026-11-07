"""Selection-exclusive interactive workspace canvas pane (Z=3)."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import ZoomAwareElement
from pacdesigner.canvaspane.scene_model import CanvasSceneModel


class EditorPane:
    """Renders interactive handles and handles mouse manipulation for selected entity.

    Stacking order: Z = 3.
    Rendering: Strictly selection-exclusive (renders nothing if selected_element is None).
    Decoupled from Guide Lines: Renders handles regardless of GuidePane active state.
    Mouse handling: Consumes events only when the selected element handles them.
    """

    def __init__(self, *, model: CanvasSceneModel, active: bool = True) -> None:
        """Initializes EditorPane with a reference to the shared scene model.

        Args:
            model: The shared CanvasSceneModel instance.
            active: Initial active state (default: True).
        """
        self._model = model
        self._active = active
        self._zoom: float = 1.0

    @property
    def zoom(self) -> float:
        """Active viewport zoom factor."""
        return self._zoom

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom and propagate to selected element.

        Args:
            zoom: Viewport zoom scale factor.
        """
        self._zoom = float(zoom)
        selected = self._model.selected_element
        if isinstance(selected, ZoomAwareElement):
            selected.set_zoom(zoom=self._zoom)

    @property
    def name(self) -> str:
        """Returns the unique name identifier of the pane."""
        return "editor_pane"

    @property
    def z_index(self) -> int:
        """Returns the stacking depth order (Z=3)."""
        return 3

    @property
    def is_active(self) -> bool:
        """Indicates whether the editor pane is active."""
        return self._active

    def set_active(self, *, active: bool) -> None:
        """Activates or deactivates the editor pane.

        Args:
            active: True to enable the editor pane, False to disable.
        """
        self._active = active

    def draw(self, *, painter: QPainter) -> None:
        """Renders interactive manipulation handles exclusively for the selected entity.

        Args:
            painter: The QPainter instance to draw into.
        """
        selected = self._model.selected_element
        if selected is not None and selected.is_editable:
            if isinstance(selected, ZoomAwareElement):
                selected.set_zoom(zoom=self._zoom)
            selected.draw_edit_pane(painter=painter)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Routes mouse press to selected element if editable.

        Args:
            event: The mouse event.

        Returns:
            True if consumed by the element, else False.
        """
        selected = self._model.selected_element
        if selected is not None and selected.is_editable:
            return selected.on_edit_mouse_press(event=event)
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Routes mouse move/drag to selected element if editable.

        Args:
            event: The mouse event.

        Returns:
            True if consumed by the element, else False.
        """
        selected = self._model.selected_element
        if selected is not None and selected.is_editable:
            return selected.on_edit_mouse_move(event=event)
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Routes mouse release to selected element if editable.

        Args:
            event: The mouse event.

        Returns:
            True if consumed by the element, else False.
        """
        selected = self._model.selected_element
        if selected is not None and selected.is_editable:
            return selected.on_edit_mouse_release(event=event)
        return False

    def nudge_selected(self, *, dx: float, dy: float) -> bool:
        """Nudge active handles on the selected element by (dx, dy).

        Args:
            dx: Horizontal scene displacement.
            dy: Vertical scene displacement.

        Returns:
            True if consumed by the element, else False.
        """
        selected = self._model.selected_element
        if selected is not None and selected.is_editable:
            return selected.nudge(dx=dx, dy=dy)
        return False
