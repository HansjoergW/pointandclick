"""Unit tests for system events."""

from pathlib import Path

from pacframework.core.events import system
from pacframework.core.events.system import (
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    SaveGameRequestedEvent,
    ToggleDebugModeRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel


def test_system_events_instantiation() -> None:
    req2 = SaveGameRequestedEvent(slot_id="slot_3")
    assert req2.slot_id == "slot_3"

    req3 = LoadGameRequestedEvent(slot_id="slot_3")
    assert req3.slot_id == "slot_3"

    req4 = OpenDialogRequestedEvent(dialog_type=DialogType.SAVE)
    assert req4.dialog_type == DialogType.SAVE

    req5 = TogglePauseRequestedEvent()
    assert isinstance(req5, TogglePauseRequestedEvent)

    req6 = ToggleFullscreenRequestedEvent()
    assert isinstance(req6, ToggleFullscreenRequestedEvent)

    req7 = QuitGameRequestedEvent(is_confirmed=True)
    assert req7.is_confirmed is True

    req8 = ToggleDebugModeRequestedEvent()
    assert isinstance(req8, ToggleDebugModeRequestedEvent)

    not2 = GameSavedEvent(slot_id="slot_1", filepath=Path("save.json"))
    assert not2.slot_id == "slot_1"

    dummy_state = SaveGameDataModel(
        metadata=SaveMetadataModel(slot_id="slot_1", playtime_seconds=10.0, scene_title="intro", scene_id="intro"),
        scene_id="intro",
        player_position=(10.0, 20.0),
        player_facing="down",
        inventory=[],
        ink_state="",
    )
    not3 = GameLoadedEvent(slot_id="slot_1", state=dummy_state)
    assert not3.slot_id == "slot_1"
    assert not3.state == dummy_state

    not4 = PauseStateChangedEvent(is_paused=True)
    assert not4.is_paused is True
    assert system is not None
