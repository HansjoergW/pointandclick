"""Tests for WindowLifecycleCoordinator."""

from unittest.mock import MagicMock

from pacframework.core.events import (
    DialogType,
    EventBus,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.presentation.coordinators.window_coordinator import WindowLifecycleCoordinator
from pacframework.presentation.ui.pause_dialog import PauseModalUI


def test_window_lifecycle_coordinator_pause_toggle_open() -> None:
    event_bus = EventBus()
    view = MagicMock()
    pause_modal = MagicMock(spec=PauseModalUI)
    pause_modal.is_open = False
    view.ui_manager.get_element_by_type.return_value = pause_modal

    coordinator = WindowLifecycleCoordinator(view=view, event_bus=event_bus)

    published_events = []
    event_bus.subscribe(event_type=PauseStateChangedEvent, handler=lambda ev: published_events.append(ev))

    coordinator.handle_toggle_pause(event=TogglePauseRequestedEvent())

    pause_modal.open.assert_called_once()
    view.ui_manager.push_modal.assert_called_once_with(modal=pause_modal)
    assert len(published_events) == 1
    assert published_events[0].is_paused is True


def test_window_lifecycle_coordinator_pause_toggle_close() -> None:
    event_bus = EventBus()
    view = MagicMock()
    pause_modal = MagicMock(spec=PauseModalUI)
    pause_modal.is_open = True
    view.ui_manager.get_element_by_type.return_value = pause_modal

    coordinator = WindowLifecycleCoordinator(view=view, event_bus=event_bus)

    published_events = []
    event_bus.subscribe(event_type=PauseStateChangedEvent, handler=lambda ev: published_events.append(ev))

    coordinator.handle_toggle_pause(event=TogglePauseRequestedEvent())

    pause_modal.close.assert_called_once()
    assert len(published_events) == 1
    assert published_events[0].is_paused is False


def test_window_lifecycle_coordinator_fullscreen() -> None:
    event_bus = EventBus()
    view = MagicMock()
    view.window.fullscreen = False

    coordinator = WindowLifecycleCoordinator(view=view, event_bus=event_bus)
    coordinator.handle_toggle_fullscreen(event=ToggleFullscreenRequestedEvent())

    view.window.set_fullscreen.assert_called_once_with(True)
    view.viewport_coordinator.setup_cameras.assert_called_once()


def test_window_lifecycle_coordinator_quit() -> None:
    event_bus = EventBus()
    view = MagicMock()

    coordinator = WindowLifecycleCoordinator(view=view, event_bus=event_bus)
    coordinator.handle_quit_game(event=QuitGameRequestedEvent())

    view.window.close.assert_called_once()


def test_window_lifecycle_coordinator_open_dialog() -> None:
    event_bus = EventBus()
    view = MagicMock()
    pause_modal = MagicMock(spec=PauseModalUI)
    pause_modal.is_open = False
    view.ui_manager.get_element_by_type.return_value = pause_modal

    coordinator = WindowLifecycleCoordinator(view=view, event_bus=event_bus)
    coordinator.handle_open_dialog(event=OpenDialogRequestedEvent(dialog_type=DialogType.PAUSE))

    pause_modal.open.assert_called_once()
