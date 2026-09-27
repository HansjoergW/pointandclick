"""Coordinator for window lifecycle, fullscreen toggling, and dialog opening."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import arcade

from pacframework.core.events import (
    CloseDialogRequestedEvent,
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
    from pacframework.core.registries.input import InputActionRegistry
    from pacframework.presentation.coordinators.viewport_coordinator import GameplayViewportCoordinator
    from pacframework.presentation.ui.manager import PriorityUIManager

logger = logging.getLogger(__name__)


class WindowLifecycleCoordinator:
    """Orchestrates window-level actions like fullscreen toggles, pause dialogs, and exit requests."""

    def __init__(
        self,
        *,
        ui_manager: PriorityUIManager,
        input_action_registry: InputActionRegistry,
        event_bus: EventBus,
        viewport_coordinator: GameplayViewportCoordinator,
        window: arcade.Window | None,
    ) -> None:
        """Initialize the WindowLifecycleCoordinator.

        Args:
            ui_manager: PriorityUIManager for modal overlay management.
            input_action_registry: InputActionRegistry for wiring shortcut keys.
            event_bus: The central EventBus for pub/sub subscription.
            viewport_coordinator: GameplayViewportCoordinator for camera re-setup upon resize.
            window: Target arcade.Window instance or None if running headless.
        """
        self.ui_manager = ui_manager
        self.input_action_registry = input_action_registry
        self.event_bus = event_bus
        self.viewport_coordinator = viewport_coordinator
        self.window = window
        self._subscribe_events()

    def _subscribe_events(self) -> None:
        """Register window lifecycle event handlers on the event bus."""
        self.event_bus.subscribe(event_type=TogglePauseRequestedEvent, handler=self.handle_toggle_pause)
        self.event_bus.subscribe(event_type=ToggleFullscreenRequestedEvent, handler=self.handle_toggle_fullscreen)
        self.event_bus.subscribe(event_type=QuitGameRequestedEvent, handler=self.handle_quit_game)
        self.event_bus.subscribe(event_type=OpenDialogRequestedEvent, handler=self.handle_open_dialog)
        self.event_bus.subscribe(event_type=CloseDialogRequestedEvent, handler=self.handle_close_dialog)

        # Wire input action shortcuts to publish events via EventBus
        reg = self.input_action_registry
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
        pause_dialog = self.ui_manager.get_element_by_type(element_type=PauseModalUI)
        if pause_dialog is None:
            return
        if pause_dialog.is_open:
            pause_dialog.close()
            self.event_bus.publish(event=PauseStateChangedEvent(is_paused=False))
        else:
            pause_dialog.open()
            self.ui_manager.push_modal(modal=pause_dialog)
            self.event_bus.publish(event=PauseStateChangedEvent(is_paused=True))

    def handle_toggle_fullscreen(self, *, event: ToggleFullscreenRequestedEvent) -> None:
        """Toggle window fullscreen mode and update camera viewports.

        Args:
            event: The ToggleFullscreenRequestedEvent.
        """
        if self.window is not None:
            self.window.set_fullscreen(not self.window.fullscreen)
            self.viewport_coordinator.setup_cameras()

    def handle_quit_game(self, *, event: QuitGameRequestedEvent) -> None:
        """Close the window and terminate the game loop.

        Args:
            event: The QuitGameRequestedEvent.
        """
        if self.window is not None:
            self.window.close()

    def handle_open_dialog(self, *, event: OpenDialogRequestedEvent) -> None:
        """Handle request to open a specific dialog type.

        Args:
            event: The OpenDialogRequestedEvent.
        """
        if event.dialog_type == DialogType.PAUSE:
            self.handle_toggle_pause(event=TogglePauseRequestedEvent())

    def handle_close_dialog(self, *, event: CloseDialogRequestedEvent) -> None:
        """Handle request to close active modal dialog.

        Args:
            event: The CloseDialogRequestedEvent.
        """
        if self.ui_manager.has_active_modal():
            self.ui_manager.pop_modal()
