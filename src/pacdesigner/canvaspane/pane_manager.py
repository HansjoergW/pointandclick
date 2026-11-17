"""Coordinator managing deterministic canvas pane render ordering and top-down event dispatch."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.protocols import CanvasPane
from pacframework.core.navigation.geometry import Dimension, Point


class CanvasPaneManager:
    """Manages the lifecycle, Z-sorted rendering, and top-down event dispatch of CanvasPanes.

    Render pipeline executes bottom-up (ascending Z-order: 1 -> 2 -> 3).
    Mouse event dispatch executes top-down (descending Z-order: 3 -> 2 -> 1)
    and short-circuits as soon as an active pane consumes the event (returns True).
    """

    def __init__(self, *, panes: list[CanvasPane] | None = None) -> None:
        """Initializes CanvasPaneManager with an optional initial list of panes.

        Args:
            panes: Optional list of CanvasPane instances.
        """
        self._panes: list[CanvasPane] = []
        if panes is not None:
            for pane in panes:
                self.register_pane(pane=pane)

    @property
    def panes(self) -> list[CanvasPane]:
        """Returns the registered panes sorted by ascending z_index."""
        return list(self._panes)

    def register_pane(self, *, pane: CanvasPane) -> None:
        """Registers a pane and maintains ascending Z-order sorting.

        Args:
            pane: The CanvasPane to register.
        """
        if pane not in self._panes:
            self._panes.append(pane)
            self._panes.sort(key=lambda p: p.z_index)

    def unregister_pane(self, *, pane: CanvasPane) -> None:
        """Removes a registered pane.

        Args:
            pane: The CanvasPane to remove.
        """
        if pane in self._panes:
            self._panes.remove(pane)

    def get_pane(self, *, name: str) -> CanvasPane | None:
        """Retrieves a registered pane by name.

        Args:
            name: The pane name identifier.

        Returns:
            The CanvasPane if found, else None.
        """
        for pane in self._panes:
            if pane.name == name:
                return pane
        return None

    def set_pane_active(self, *, name: str, active: bool) -> None:
        """Sets the active/visible state of a pane by name.

        Args:
            name: The pane name identifier.
            active: Whether the pane is active and rendered.
        """
        pane = self.get_pane(name=name)
        if pane is not None:
            pane.set_active(active=active)

    def set_game_pane_visible(self, *, visible: bool) -> None:
        """Convenience method to set GamePane active state."""
        self.set_pane_active(name="game_pane", active=visible)

    def set_guide_pane_visible(self, *, visible: bool) -> None:
        """Convenience method to set GuidePane active state."""
        self.set_pane_active(name="guide_pane", active=visible)

    def set_edit_pane_visible(self, *, visible: bool) -> None:
        """Convenience method to set EditorPane active state."""
        self.set_pane_active(name="editor_pane", active=visible)

    def set_viewport_size(self, *, size: Dimension) -> None:
        """Sets the active viewport dimensions on GamePane if registered."""
        pane = self.get_pane(name="game_pane")
        if isinstance(pane, GamePane):
            pane.set_viewport_size(size=size)

    def set_camera_offset(self, *, offset: Point) -> None:
        """Sets the virtual camera offset on GamePane if registered."""
        pane = self.get_pane(name="game_pane")
        if isinstance(pane, GamePane):
            pane.set_camera_offset(offset=offset)

    def is_pane_active(self, *, name: str) -> bool:
        """Returns whether a pane is currently active.

        Args:
            name: The pane name identifier.

        Returns:
            True if the pane exists and is active, else False.
        """
        pane = self.get_pane(name=name)
        return pane.is_active if pane is not None else False

    def render(self, *, painter: QPainter) -> None:
        """Renders all active panes bottom-up (ascending Z-order).

        Args:
            painter: The QPainter instance to draw into.
        """
        for pane in self._panes:
            if pane.is_active:
                pane.draw(painter=painter)

    def dispatch_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Dispatches mouse press top-down (descending Z-order).

        Args:
            event: The mouse event.

        Returns:
            True if any active pane consumed the event, else False.
        """
        return any(pane.is_active and pane.on_mouse_press(event=event) for pane in reversed(self._panes))

    def dispatch_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Dispatches mouse move top-down (descending Z-order).

        Args:
            event: The mouse event.

        Returns:
            True if any active pane consumed the event, else False.
        """
        return any(pane.is_active and pane.on_mouse_move(event=event) for pane in reversed(self._panes))

    def dispatch_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Dispatches mouse release top-down (descending Z-order).

        Args:
            event: The mouse event.

        Returns:
            True if any active pane consumed the event, else False.
        """
        return any(pane.is_active and pane.on_mouse_release(event=event) for pane in reversed(self._panes))
