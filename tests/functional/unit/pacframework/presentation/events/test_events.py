"""Unit tests for event catalog and custom user event extensibility."""

from dataclasses import dataclass
from pathlib import Path

from pacframework.core.navigation.geometry import Point
from pacframework.presentation.events.bus import EventBus
from pacframework.presentation.events.events import (
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    HotspotInteractedEvent,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    SaveGameRequestedEvent,
    SceneChangedEvent,
    SceneChangeRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)


def test_standard_events_instantiation() -> None:
    req1 = SceneChangeRequestedEvent(target_scene="tavern", player_pos=Point(x=10.0, y=20.0))
    assert req1.target_scene == "tavern"
    assert req1.player_pos == Point(x=10.0, y=20.0)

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

    not1 = SceneChangedEvent(old_scene_id="s1", new_scene_id="s2")
    assert not1.old_scene_id == "s1"
    assert not1.new_scene_id == "s2"

    not2 = GameSavedEvent(slot_id="slot_1", filepath=Path("save.json"))
    assert not2.slot_id == "slot_1"

    not3 = GameLoadedEvent(slot_id="slot_1")
    assert not3.slot_id == "slot_1"

    not4 = PauseStateChangedEvent(is_paused=True)
    assert not4.is_paused is True

    not5 = HotspotInteractedEvent(hotspot_id="door", action_name="examine")
    assert not5.hotspot_id == "door"
    assert not5.action_name == "examine"


def test_custom_user_event_extensibility() -> None:
    bus = EventBus()

    @dataclass(frozen=True, kw_only=True)
    class CustomQuestEvent:
        quest_id: str
        xp_awarded: int

    received: list[CustomQuestEvent] = []
    bus.subscribe(event_type=CustomQuestEvent, handler=lambda e: received.append(e))

    evt = CustomQuestEvent(quest_id="quest_find_lantern", xp_awarded=150)
    bus.publish(event=evt)

    assert len(received) == 1
    assert received[0].quest_id == "quest_find_lantern"
    assert received[0].xp_awarded == 150
