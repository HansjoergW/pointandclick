"""Unit tests for NarrativeCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import TriggerDialogRequestedEvent
from pacframework.core.events.bus import EventBus
from pacframework.presentation.coordinators.narrative_coordinator import NarrativeCoordinator


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.loc = None
    view.ink_runner.story = None
    view.inventory = MagicMock()
    return view


def test_narrative_coordinator_trigger_plain_dialog(mock_view: MagicMock) -> None:
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(view=mock_view, event_bus=EventBus(), dialog_ui=mock_dialog_ui)

    coord.trigger_dialog_or_knot(dialog_payload="Hello adventurer!", speaker_name="Old Man")

    mock_dialog_ui.show_dialog.assert_called_once_with(
        text="Hello adventurer!",
        speaker="Old Man",
    )


def test_narrative_coordinator_trigger_localized_dialog(mock_view: MagicMock) -> None:
    mock_loc = MagicMock()
    mock_loc.t.side_effect = lambda *, key, default=None: f"LOC_{key}"
    mock_view.loc = mock_loc
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(view=mock_view, event_bus=EventBus(), dialog_ui=mock_dialog_ui)

    coord.trigger_dialog_or_knot(dialog_payload="msg_key", speaker_name="speaker_key")

    mock_dialog_ui.show_dialog.assert_called_once_with(
        text="LOC_msg_key",
        speaker="LOC_speaker_key",
    )


def test_narrative_coordinator_evaluates_ink_dialog_with_immediate_and_deferred_events(
    mock_view: MagicMock,
) -> None:
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(view=mock_view, event_bus=EventBus(), dialog_ui=mock_dialog_ui)
    mock_view.ink_runner.evaluate_knot.return_value = (
        "Welcome to town.",
        [
            ("PLAY_SFX", "bell.wav"),
            ("CHANGE_SCENE", "tavern"),
        ],
    )

    coord.trigger_dialog_or_knot(dialog_payload="ink:welcome_knot", speaker_name="Guard")

    # Immediate event dispatched right away
    mock_view.ink_event_registry.dispatch.assert_called_once_with(
        event_name="PLAY_SFX",
        event_arg="bell.wav",
        context=mock_view,
    )

    # Dialog displayed with callback
    mock_dialog_ui.show_dialog.assert_called_once()
    call_kwargs = mock_dialog_ui.show_dialog.call_args.kwargs
    assert call_kwargs["text"] == "Welcome to town."
    assert call_kwargs["speaker"] == "Guard"
    assert callable(call_kwargs["on_advance"])

    # Triggering on_advance dispatches deferred event
    mock_view.ink_event_registry.reset_mock()
    call_kwargs["on_advance"]()
    mock_view.ink_event_registry.dispatch.assert_called_once_with(
        event_name="CHANGE_SCENE",
        event_arg="tavern",
        context=mock_view,
    )


def test_narrative_coordinator_evaluates_ink_dialog_empty_text(mock_view: MagicMock) -> None:
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(view=mock_view, event_bus=EventBus(), dialog_ui=mock_dialog_ui)
    mock_view.ink_runner.evaluate_knot.return_value = (
        "",
        [("CHANGE_SCENE", "tavern")],
    )

    coord.trigger_dialog_or_knot(dialog_payload="ink:silent_knot")

    mock_dialog_ui.show_dialog.assert_not_called()
    mock_view.ink_event_registry.dispatch.assert_called_once_with(
        event_name="CHANGE_SCENE",
        event_arg="tavern",
        context=mock_view,
    )


def test_narrative_coordinator_subscribes_to_event_bus(mock_view: MagicMock) -> None:
    bus = EventBus()
    mock_dialog_ui = MagicMock()
    coord = NarrativeCoordinator(view=mock_view, event_bus=bus, dialog_ui=mock_dialog_ui)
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


def test_narrative_coordinator_evaluate_condition_variable(mock_view: MagicMock) -> None:
    coord = NarrativeCoordinator(view=mock_view, event_bus=EventBus(), dialog_ui=MagicMock())

    # 1. Fallback to False when no ink story and no inventory item
    mock_view.ink_runner.story = None
    mock_view.inventory.has_item.return_value = False
    assert coord.evaluate_condition_variable(var_name="unknown_var") is False

    # 2. Inventory check for has_<item_id>
    mock_view.inventory.has_item.return_value = True
    assert coord.evaluate_condition_variable(var_name="has_key") is True
    mock_view.inventory.has_item.assert_called_with(item_id="key")

    # 3. Ink story evaluation when story is present
    mock_view.ink_runner.story = MagicMock()
    mock_view.ink_runner.get_variable.return_value = 1
    assert coord.evaluate_condition_variable(var_name="quest_done") is True
    mock_view.ink_runner.get_variable.assert_called_with(var_name="quest_done")
    mock_view.ink_runner.get_variable.assert_called_with(var_name="quest_done")
