"""Unit tests for SaveLoadCoordinator."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
from pacframework.presentation.ui.save_load_dialog import SaveLoadMode


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.window = None
    view.scene_manager.current_scene_id = "street"
    view.config.starting_scene = "street"
    view.playtime_seconds = 120.0
    view.player.position = Point(x=50.0, y=80.0)
    view.player.current_direction = "down"
    view.inventory.items = ["key", "coin"]
    view.ink_runner.story = True
    view.ink_runner.export_state.return_value = '{"ink":"state"}'
    view.save_manager.save_slot.return_value = Path("/saves/slot_1.json")
    return view


def test_save_load_coordinator_save_game(mock_view: MagicMock) -> None:
    bus = EventBus()
    mock_dialog = MagicMock()
    coord = SaveLoadCoordinator(view=mock_view, event_bus=bus, save_load_dialog=mock_dialog)
    path = coord.save_game(slot_id="slot_1")

    assert path == Path("/saves/slot_1.json")
    mock_view.save_manager.save_slot.assert_called_once()
    call_args = mock_view.save_manager.save_slot.call_args[1]
    assert call_args["slot_id"] == "slot_1"
    assert call_args["game_state"].metadata.slot_id == "slot_1"
    assert call_args["game_state"].scene_id == "street"
    assert call_args["game_state"].inventory == ["key", "coin"]


def test_save_load_coordinator_load_game(mock_view: MagicMock) -> None:
    mock_state = SaveGameDataModel(
        metadata=SaveMetadataModel(slot_id="slot_1", playtime_seconds=300.0, scene_title="alley", scene_id="alley"),
        scene_id="alley",
        player_position=(150.0, 200.0),
        player_facing="left",
        inventory=["flashlight"],
        ink_state='{"ink":"restored"}',
    )
    mock_view.save_manager.load_slot.return_value = mock_state

    # Test with event_bus
    from pacframework.core.events import EventBus, GameLoadedEvent, SceneChangeRequestedEvent

    bus = EventBus()
    mock_dialog = MagicMock()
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
    coord_with_bus = SaveLoadCoordinator(view=mock_view, event_bus=bus, save_load_dialog=mock_dialog)
    coord_with_bus.load_game(slot_id="slot_1")

    assert len(scene_events) == 1
    assert scene_events[0].target_scene == "alley"
    assert scene_events[0].player_pos == Point(x=150.0, y=200.0)

    assert len(loaded_events) == 1
    assert loaded_events[0].slot_id == "slot_1"
    assert loaded_events[0].state == mock_state

    # Verify SaveLoadCoordinator decoupled from direct narrative/inventory mutation
    mock_view.inventory.set_items.assert_not_called()
    mock_view.ink_runner.import_state.assert_not_called()


def test_save_load_coordinator_dialogs(mock_view: MagicMock) -> None:
    bus = EventBus()
    mock_dialog = MagicMock()
    coord = SaveLoadCoordinator(view=mock_view, event_bus=bus, save_load_dialog=mock_dialog)
    coord.open_save_dialog()
    mock_dialog.open.assert_called_once_with(mode=SaveLoadMode.SAVE)
    mock_view.ui_manager.push_modal.assert_called_with(modal=mock_dialog)

    coord.open_load_dialog()
    mock_dialog.open.assert_called_with(mode=SaveLoadMode.LOAD)
