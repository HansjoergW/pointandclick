"""Unit tests for SaveLoadCoordinator."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.core.events import EventBus, GameLoadedEvent, SceneChangeRequestedEvent
from pacframework.core.navigation.geometry import Point
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
from pacframework.presentation.ui.save_load_dialog import SaveLoadMode


@pytest.fixture
def coordinator_deps() -> dict[str, MagicMock]:
    context = MagicMock()
    context.scene_manager.current_scene_id = "street"
    context.config.starting_scene = "street"
    context.player.position = Point(x=50.0, y=80.0)
    context.player.current_direction = "down"
    context.inventory.items = ["key", "coin"]
    context.ink_runner.story = True
    context.ink_runner.export_state.return_value = '{"ink":"state"}'
    context.save_manager.save_slot.return_value = Path("/saves/slot_1.json")

    mock_ui_manager = MagicMock()
    mock_dialog = MagicMock()

    return {
        "context": context,
        "ui_manager": mock_ui_manager,
        "dialog": mock_dialog,
    }


def test_save_load_coordinator_save_game(coordinator_deps: dict[str, MagicMock]) -> None:
    bus = EventBus()
    coord = SaveLoadCoordinator(
        context=coordinator_deps["context"],
        event_bus=bus,
        save_load_dialog=coordinator_deps["dialog"],
        ui_manager=coordinator_deps["ui_manager"],
        playtime_provider=lambda: 120.0,
    )
    path = coord.save_game(slot_id="slot_1")

    assert path == Path("/saves/slot_1.json")
    coordinator_deps["context"].save_manager.save_slot.assert_called_once()
    call_args = coordinator_deps["context"].save_manager.save_slot.call_args[1]
    assert call_args["slot_id"] == "slot_1"
    assert call_args["game_state"].metadata.slot_id == "slot_1"
    assert call_args["game_state"].scene_id == "street"
    assert call_args["game_state"].inventory == ["key", "coin"]


def test_save_load_coordinator_load_game(coordinator_deps: dict[str, MagicMock]) -> None:
    mock_state = SaveGameDataModel(
        metadata=SaveMetadataModel(slot_id="slot_1", playtime_seconds=300.0, scene_title="alley", scene_id="alley"),
        scene_id="alley",
        player_position=(150.0, 200.0),
        player_facing="left",
        inventory=["flashlight"],
        ink_state='{"ink":"restored"}',
    )
    coordinator_deps["context"].save_manager.load_slot.return_value = mock_state

    bus = EventBus()
    scene_events = []
    loaded_events = []
    bus.subscribe(
        event_type=SceneChangeRequestedEvent,
        handler=lambda e: scene_events.append(e),
    )
    bus.subscribe(
        event_type=GameLoadedEvent,
        handler=lambda e: loaded_events.append(e),
    )
    coord_with_bus = SaveLoadCoordinator(
        context=coordinator_deps["context"],
        event_bus=bus,
        save_load_dialog=coordinator_deps["dialog"],
        ui_manager=coordinator_deps["ui_manager"],
        playtime_provider=lambda: 120.0,
    )
    coord_with_bus.load_game(slot_id="slot_1")

    assert len(scene_events) == 1
    assert scene_events[0].target_scene == "alley"
    assert scene_events[0].player_pos == Point(x=150.0, y=200.0)

    assert len(loaded_events) == 1
    assert loaded_events[0].slot_id == "slot_1"
    assert loaded_events[0].state == mock_state

    # Verify SaveLoadCoordinator decoupled from direct narrative/inventory mutation
    coordinator_deps["context"].inventory.set_items.assert_not_called()
    coordinator_deps["context"].ink_runner.import_state.assert_not_called()


def test_save_load_coordinator_dialogs(coordinator_deps: dict[str, MagicMock]) -> None:
    bus = EventBus()
    coord = SaveLoadCoordinator(
        context=coordinator_deps["context"],
        event_bus=bus,
        save_load_dialog=coordinator_deps["dialog"],
        ui_manager=coordinator_deps["ui_manager"],
        playtime_provider=lambda: 120.0,
    )
    coord.open_save_dialog()
    coordinator_deps["dialog"].open.assert_called_once_with(mode=SaveLoadMode.SAVE)
    coordinator_deps["ui_manager"].push_modal.assert_called_with(modal=coordinator_deps["dialog"])

    coord.open_load_dialog()
    coordinator_deps["dialog"].open.assert_called_with(mode=SaveLoadMode.LOAD)
