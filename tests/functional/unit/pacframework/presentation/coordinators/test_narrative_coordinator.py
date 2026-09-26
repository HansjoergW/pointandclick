"""Unit tests for NarrativeCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import TriggerDialogRequestedEvent
from pacframework.core.events.bus import EventBus
from pacframework.presentation.coordinators.narrative_coordinator import NarrativeCoordinator


@pytest.fixture
def mock_context() -> MagicMock:
    ctx = MagicMock()
    ctx.loc = None
    ctx.ink_runner.story = None
    ctx.inventory = MagicMock()
    return ctx


def test_narrative_coordinator_trigger_plain_dialog(mock_context: MagicMock) -> None:
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(context=mock_context, event_bus=EventBus(), dialog_ui=mock_dialog_ui)

    coord.trigger_dialog_or_knot(dialog_payload="Hello adventurer!", speaker_name="Old Man")

    mock_dialog_ui.show_dialog.assert_called_once_with(
        text="Hello adventurer!",
        speaker="Old Man",
    )


def test_narrative_coordinator_trigger_localized_dialog(mock_context: MagicMock) -> None:
    mock_loc = MagicMock()
    mock_loc.t.side_effect = lambda *, key, default=None: f"LOC_{key}"
    mock_context.loc = mock_loc
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(context=mock_context, event_bus=EventBus(), dialog_ui=mock_dialog_ui)

    coord.trigger_dialog_or_knot(dialog_payload="msg_key", speaker_name="speaker_key")

    mock_dialog_ui.show_dialog.assert_called_once_with(
        text="LOC_msg_key",
        speaker="LOC_speaker_key",
    )


def test_narrative_coordinator_evaluates_ink_dialog_with_immediate_and_deferred_events(
    mock_context: MagicMock,
) -> None:
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(context=mock_context, event_bus=EventBus(), dialog_ui=mock_dialog_ui)
    mock_context.ink_runner.evaluate_knot.return_value = (
        "Welcome to town.",
        [
            ("PLAY_SFX", "bell.wav"),
            ("CHANGE_SCENE", "tavern"),
        ],
    )

    coord.trigger_dialog_or_knot(dialog_payload="ink:welcome_knot", speaker_name="Guard")

    # Immediate event dispatched right away
    mock_context.ink_event_registry.dispatch.assert_called_once_with(
        event_name="PLAY_SFX",
        event_arg="bell.wav",
        context=mock_context,
    )

    # Dialog displayed with callback
    mock_dialog_ui.show_dialog.assert_called_once()
    call_kwargs = mock_dialog_ui.show_dialog.call_args.kwargs
    assert call_kwargs["text"] == "Welcome to town."
    assert call_kwargs["speaker"] == "Guard"
    assert callable(call_kwargs["on_advance"])

    # Triggering on_advance dispatches deferred event
    mock_context.ink_event_registry.reset_mock()
    call_kwargs["on_advance"]()
    mock_context.ink_event_registry.dispatch.assert_called_once_with(
        event_name="CHANGE_SCENE",
        event_arg="tavern",
        context=mock_context,
    )


def test_narrative_coordinator_evaluates_ink_dialog_empty_text(mock_context: MagicMock) -> None:
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(context=mock_context, event_bus=EventBus(), dialog_ui=mock_dialog_ui)
    mock_context.ink_runner.evaluate_knot.return_value = (
        "",
        [("CHANGE_SCENE", "tavern")],
    )

    coord.trigger_dialog_or_knot(dialog_payload="ink:silent_knot")

    mock_dialog_ui.show_dialog.assert_not_called()
    mock_context.ink_event_registry.dispatch.assert_called_once_with(
        event_name="CHANGE_SCENE",
        event_arg="tavern",
        context=mock_context,
    )


def test_narrative_coordinator_subscribes_to_event_bus(mock_context: MagicMock) -> None:
    bus = EventBus()
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(context=mock_context, event_bus=bus, dialog_ui=mock_dialog_ui)
    assert coord.event_bus is bus

    bus.publish(
        event=TriggerDialogRequestedEvent(
            dialog_payload="Event dialog",
            speaker_name="Narrator",
        )
    )

    mock_dialog_ui.show_dialog.assert_called_once_with(
        text="Event dialog",
        speaker="Narrator",
    )


def test_narrative_coordinator_evaluate_condition_variable(mock_context: MagicMock) -> None:
    coord = NarrativeCoordinator(context=mock_context, event_bus=EventBus(), dialog_ui=MagicMock())

    mock_context.evaluate_condition_variable.return_value = True
    assert coord.evaluate_condition_variable(var_name="has_key") is True
    mock_context.evaluate_condition_variable.assert_called_with(var_name="has_key")


def test_narrative_coordinator_restores_ink_state_on_game_loaded(mock_context: MagicMock) -> None:
    from pacframework.core.events import GameLoadedEvent
    from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel

    bus = EventBus()
    NarrativeCoordinator(context=mock_context, event_bus=bus, dialog_ui=MagicMock())

    state = SaveGameDataModel(
        metadata=SaveMetadataModel(slot_id="slot_1", playtime_seconds=50.0, scene_title="room", scene_id="room"),
        scene_id="room",
        player_position=(10.0, 20.0),
        player_facing="right",
        inventory=["candle"],
        ink_state='{"knot_visited": true}',
    )
    bus.publish(event=GameLoadedEvent(slot_id="slot_1", state=state))

    mock_context.ink_runner.import_state.assert_called_once_with(state='{"knot_visited": true}')
