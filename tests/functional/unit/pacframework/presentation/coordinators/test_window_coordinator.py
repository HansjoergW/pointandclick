"""Tests for WindowLifecycleCoordinator."""

from unittest.mock import MagicMock

import pytest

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


@pytest.fixture
def coordinator_deps() -> dict[str, MagicMock]:
    return {
        "ui_manager": MagicMock(),
        "input_action_registry": MagicMock(),
        "viewport_coordinator": MagicMock(),
        "window": MagicMock(),
    }


@pytest.mark.constraint("F-FW-UI-HUD-006-C-002", hash="79bc1")
def test_window_lifecycle_coordinator_pause_toggle_open(coordinator_deps: dict[str, MagicMock]) -> None:
    event_bus = EventBus()
    pause_modal = MagicMock(spec=PauseModalUI)
    pause_modal.is_open = False
    coordinator_deps["ui_manager"].get_element_by_type.return_value = pause_modal

    coordinator = WindowLifecycleCoordinator(
        ui_manager=coordinator_deps["ui_manager"],
        input_action_registry=coordinator_deps["input_action_registry"],
        event_bus=event_bus,
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        window=coordinator_deps["window"],
    )

    published_events = []
    event_bus.subscribe(event_type=PauseStateChangedEvent, handler=lambda ev: published_events.append(ev))

    coordinator.handle_toggle_pause(event=TogglePauseRequestedEvent())

    pause_modal.open.assert_called_once()
    coordinator_deps["ui_manager"].push_modal.assert_called_once_with(modal=pause_modal)
    assert len(published_events) == 1
    assert published_events[0].is_paused is True


def test_window_lifecycle_coordinator_pause_toggle_close(coordinator_deps: dict[str, MagicMock]) -> None:
    event_bus = EventBus()
    pause_modal = MagicMock(spec=PauseModalUI)
    pause_modal.is_open = True
    coordinator_deps["ui_manager"].get_element_by_type.return_value = pause_modal

    coordinator = WindowLifecycleCoordinator(
        ui_manager=coordinator_deps["ui_manager"],
        input_action_registry=coordinator_deps["input_action_registry"],
        event_bus=event_bus,
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        window=coordinator_deps["window"],
    )

    published_events = []
    event_bus.subscribe(event_type=PauseStateChangedEvent, handler=lambda ev: published_events.append(ev))

    coordinator.handle_toggle_pause(event=TogglePauseRequestedEvent())

    pause_modal.close.assert_called_once()
    assert len(published_events) == 1
    assert published_events[0].is_paused is False


def test_window_lifecycle_coordinator_fullscreen(coordinator_deps: dict[str, MagicMock]) -> None:
    event_bus = EventBus()
    coordinator_deps["window"].fullscreen = False

    coordinator = WindowLifecycleCoordinator(
        ui_manager=coordinator_deps["ui_manager"],
        input_action_registry=coordinator_deps["input_action_registry"],
        event_bus=event_bus,
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        window=coordinator_deps["window"],
    )
    coordinator.handle_toggle_fullscreen(event=ToggleFullscreenRequestedEvent())

    coordinator_deps["window"].set_fullscreen.assert_called_once_with(True)
    coordinator_deps["viewport_coordinator"].setup_cameras.assert_called_once()


def test_window_lifecycle_coordinator_quit(coordinator_deps: dict[str, MagicMock]) -> None:
    event_bus = EventBus()

    coordinator = WindowLifecycleCoordinator(
        ui_manager=coordinator_deps["ui_manager"],
        input_action_registry=coordinator_deps["input_action_registry"],
        event_bus=event_bus,
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        window=coordinator_deps["window"],
    )
    coordinator.handle_quit_game(event=QuitGameRequestedEvent())

    coordinator_deps["window"].close.assert_called_once()


def test_window_lifecycle_coordinator_open_dialog(coordinator_deps: dict[str, MagicMock]) -> None:
    event_bus = EventBus()
    pause_modal = MagicMock(spec=PauseModalUI)
    pause_modal.is_open = False
    coordinator_deps["ui_manager"].get_element_by_type.return_value = pause_modal

    coordinator = WindowLifecycleCoordinator(
        ui_manager=coordinator_deps["ui_manager"],
        input_action_registry=coordinator_deps["input_action_registry"],
        event_bus=event_bus,
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        window=coordinator_deps["window"],
    )
    coordinator.handle_open_dialog(event=OpenDialogRequestedEvent(dialog_type=DialogType.PAUSE))

    pause_modal.open.assert_called_once()
