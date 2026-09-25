"""Coordinator for window lifecycle, fullscreen toggling, and dialog opening."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pacframework.core.events import (
    DialogType,
    EventBus,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    SaveGameRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.presentation.ui.pause_dialog import PauseModalUI

if TYPE_CHECKING:
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class WindowLifecycleCoordinator:
    """Orchestrates window-level actions like fullscreen toggles, pause dialogs, and exit requests."""

    def __init__(self, *, view: PACGameplayView, event_bus: EventBus) -> None:
        """Initialize the WindowLifecycleCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: The central EventBus for pub/sub subscription.
        """
        self.view = view
        self.event_bus = event_bus
        self._subscribe_events()

    def _subscribe_events(self) -> None:
        """Register window lifecycle event handlers on the event bus."""
        self.event_bus.subscribe(event_type=TogglePauseRequestedEvent, handler=self.handle_toggle_pause)
        self.event_bus.subscribe(event_type=ToggleFullscreenRequestedEvent, handler=self.handle_toggle_fullscreen)
        self.event_bus.subscribe(event_type=QuitGameRequestedEvent, handler=self.handle_quit_game)
        self.event_bus.subscribe(event_type=OpenDialogRequestedEvent, handler=self.handle_open_dialog)

        # Wire input action shortcuts to publish events via EventBus
        reg = self.view.input_action_registry
        bus = self.event_bus
        reg.register(
            action_name="toggle_pause",
            handler=lambda *, action_name, context: bus.publish(event=TogglePauseRequestedEvent()),
            default_binding="P",
        )
        reg.register(
            action_name="toggle_fullscreen",
            handler=lambda *, action_name, context: bus.publish(event=ToggleFullscreenRequestedEvent()),
            default_binding="F11",
        )
        reg.register(
            action_name="quick_save",
            handler=lambda *, action_name, context: bus.publish(event=SaveGameRequestedEvent(slot_id="quicksave")),
            default_binding="F5",
        )
        reg.register(
            action_name="quick_load",
            handler=lambda *, action_name, context: bus.publish(event=LoadGameRequestedEvent(slot_id="quicksave")),
            default_binding="F9",
        )

    def handle_toggle_pause(self, *, event: TogglePauseRequestedEvent) -> None:
        """Toggle the in-game pause dialog modal overlay.

        Args:
            event: The TogglePauseRequestedEvent.
        """
        pause_dialog = self.view.ui_manager.get_element_by_type(element_type=PauseModalUI)
        if pause_dialog is None:
            return
        if pause_dialog.is_open:
            pause_dialog.close()
            self.event_bus.publish(event=PauseStateChangedEvent(is_paused=False))
        else:
            pause_dialog.open()
            self.view.ui_manager.push_modal(modal=pause_dialog)
            self.event_bus.publish(event=PauseStateChangedEvent(is_paused=True))

    def handle_toggle_fullscreen(self, *, event: ToggleFullscreenRequestedEvent) -> None:
        """Toggle window fullscreen mode and update camera viewports.

        Args:
            event: The ToggleFullscreenRequestedEvent.
        """
        if self.view.window is not None:
            self.view.window.set_fullscreen(not self.view.window.fullscreen)
            self.view.viewport_coordinator.setup_cameras()

    def handle_quit_game(self, *, event: QuitGameRequestedEvent) -> None:
        """Close the window and terminate the game loop.

        Args:
            event: The QuitGameRequestedEvent.
        """
        if self.view.window is not None:
            self.view.window.close()

    def handle_open_dialog(self, *, event: OpenDialogRequestedEvent) -> None:
        """Handle request to open a specific dialog type.

        Args:
            event: The OpenDialogRequestedEvent.
        """
        if event.dialog_type == DialogType.PAUSE:
            self.handle_toggle_pause(event=TogglePauseRequestedEvent())
