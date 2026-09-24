"""Arcade GUI Element Adapter — Adapts arcade.gui.UIManager to UIElementProtocol."""

import logging

import arcade.gui
from arcade.gui.events import (
    UIKeyPressEvent,
    UIMouseMovementEvent,
    UIMousePressEvent,
    UIMouseReleaseEvent,
)

from pacframework.presentation.ui.protocols import UIElementProtocol

logger = logging.getLogger(__name__)


class ArcadeGUIElement(UIElementProtocol):
    """Adapter bridging arcade.gui.UIManager with the framework's UIElementProtocol."""

    def __init__(
        self,
        *,
        ui_manager: arcade.gui.UIManager | None = None,
        priority: int = 100,
        is_modal: bool = False,
        is_visible: bool = True,
        pauses_gameplay: bool = False,
    ) -> None:
        """Initialize the ArcadeGUIElement adapter.

        Args:
            ui_manager: Optional arcade.gui.UIManager instance.
            priority: Layer Z-order priority.
            is_modal: Whether this element acts as a modal overlay.
            is_visible: Initial visibility state.
            pauses_gameplay: Whether this element pauses underlying gameplay updates when visible.
        """
        self._ui_manager = ui_manager or arcade.gui.UIManager()
        self._priority = priority
        self._is_modal = is_modal
        self._is_visible = is_visible
        self._pauses_gameplay = pauses_gameplay
        if self._is_visible:
            self._ui_manager.enable()
        else:
            self._ui_manager.disable()

    @property
    def ui_manager(self) -> arcade.gui.UIManager:
        """Return encapsulated arcade.gui.UIManager."""
        return self._ui_manager

    @property
    def priority(self) -> int:
        """Return layer priority."""
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set layer priority."""
        self._priority = value

    @property
    def is_visible(self) -> bool:
        """Return visibility status."""
        return self._is_visible

    @is_visible.setter
    def is_visible(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set visibility status and sync UIManager enabled state."""
        self._is_visible = value
        if value:
            self._ui_manager.enable()
        else:
            self._ui_manager.disable()

    @property
    def is_modal(self) -> bool:
        """Return modal status."""
        return self._is_modal

    @is_modal.setter
    def is_modal(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set modal status."""
        self._is_modal = value

    @property
    def pauses_gameplay(self) -> bool:
        """Return whether element pauses gameplay updates."""
        return self._pauses_gameplay

    @pauses_gameplay.setter
    def pauses_gameplay(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set whether element pauses gameplay updates."""
        self._pauses_gameplay = value

    def add_widget(self, *, widget: arcade.gui.UIWidget) -> None:
        """Add a widget to the underlying arcade.gui manager.

        Args:
            widget: UIWidget to add.
        """
        self._ui_manager.add(widget)

    def clear(self) -> None:
        """Clear all widgets from the underlying arcade.gui manager."""
        self._ui_manager.clear()

    def update(self, *, delta_time: float) -> None:
        """Update element logic over time.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        # arcade.gui UIManager doesn't require explicit update tick, but hook exists
        pass

    def on_draw(self) -> None:
        """Draw the arcade.gui widget tree."""
        if self._is_visible:
            self._ui_manager.draw()

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Dispatch mouse press event to arcade.gui manager.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button pressed.
            modifiers: Active modifier keys.

        Returns:
            True if event was consumed by a widget.
        """
        if not self._is_visible:
            return False
        event = UIMousePressEvent(self._ui_manager, x=int(x), y=int(y), button=button, modifiers=modifiers)
        return bool(self._ui_manager.dispatch_ui_event(event))

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Dispatch mouse release event to arcade.gui manager.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button pressed.
            modifiers: Active modifier keys.

        Returns:
            True if event was consumed by a widget.
        """
        if not self._is_visible:
            return False
        event = UIMouseReleaseEvent(self._ui_manager, x=int(x), y=int(y), button=button, modifiers=modifiers)
        return bool(self._ui_manager.dispatch_ui_event(event))

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Dispatch mouse motion event to arcade.gui manager.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            dx: Movement delta X.
            dy: Movement delta Y.

        Returns:
            True if event was consumed by a widget.
        """
        if not self._is_visible:
            return False
        event = UIMouseMovementEvent(self._ui_manager, x=int(x), y=int(y), dx=int(dx), dy=int(dy))
        return bool(self._ui_manager.dispatch_ui_event(event))

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Dispatch key press event to arcade.gui manager.

        Args:
            symbol: Pressed key symbol.
            modifiers: Active modifier keys.

        Returns:
            True if event was consumed by a widget.
        """
        if not self._is_visible:
            return False
        event = UIKeyPressEvent(self._ui_manager, symbol=symbol, modifiers=modifiers)
        return bool(self._ui_manager.dispatch_ui_event(event))
