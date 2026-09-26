"""Unit tests for InteractionCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import (
    ClearSelectedItemRequestedEvent,
    EventBus,
    HotspotClickedEvent,
    TriggerDialogRequestedEvent,
)
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import HotspotModel
from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator


@pytest.fixture
def mock_view() -> MagicMock:
    view = MagicMock()
    view.config.fallback_use_item_payload = "That doesn't work here."
    view.config.audio.action_failed_sound = None
    return view


def test_interaction_coordinator_resolves_selected_item_action(mock_view: MagicMock) -> None:
    event_bus = MagicMock(spec=EventBus)
    coord = InteractionCoordinator(view=mock_view, event_bus=event_bus)
    hotspot = HotspotModel(
        id="door",
        name="Old Door",
        polygon=Polygon(vertices=[Point(x=0.0, y=0.0), Point(x=10.0, y=0.0), Point(x=10.0, y=10.0)]),
        actions={"use_item_brass_key": "ink:unlock_door", "look": "ink:look_door"},
    )

    payload = coord.resolve_hotspot_action_payload(hotspot=hotspot, selected_item_id="brass_key")
    assert payload == "ink:unlock_door"
    event_bus.publish.assert_called_once()
    assert isinstance(event_bus.publish.call_args.kwargs["event"], ClearSelectedItemRequestedEvent)


def test_interaction_coordinator_handles_fallback_item_use(mock_view: MagicMock) -> None:
    event_bus = MagicMock(spec=EventBus)
    coord = InteractionCoordinator(view=mock_view, event_bus=event_bus)
    hotspot = HotspotModel(
        id="door",
        name="Old Door",
        polygon=Polygon(vertices=[Point(x=0.0, y=0.0), Point(x=10.0, y=0.0), Point(x=10.0, y=10.0)]),
        actions={"look": "ink:look_door"},
    )

    payload = coord.resolve_hotspot_action_payload(hotspot=hotspot, selected_item_id="wrong_key")
    assert payload is None
    assert event_bus.publish.call_count == 2
    events_published = [call.kwargs["event"] for call in event_bus.publish.call_args_list]
    assert any(isinstance(e, ClearSelectedItemRequestedEvent) for e in events_published)
    assert any(
        isinstance(e, TriggerDialogRequestedEvent)
        and e.dialog_payload == "That doesn't work here."
        and e.speaker_name == "Old Door"
        for e in events_published
    )


def test_interaction_coordinator_execute_and_handle(mock_view: MagicMock) -> None:
    mock_context = MagicMock()
    mock_view.context = mock_context
    mock_bus = MagicMock(spec=EventBus)
    coord = InteractionCoordinator(view=mock_view, event_bus=mock_bus)
    hotspot = HotspotModel(
        id="chest",
        name="Treasure Chest",
        polygon=Polygon(vertices=[Point(x=0.0, y=0.0), Point(x=10.0, y=0.0), Point(x=10.0, y=10.0)]),
        actions={"open": "ink:open_chest"},
    )

    coord.handle_hotspot_action(hotspot=hotspot)
    mock_view.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:open_chest",
        context=mock_context,
        speaker_name="Treasure Chest",
    )


def test_interaction_coordinator_subscribes_to_hotspot_clicked_event(mock_view: MagicMock) -> None:
    mock_context = MagicMock()
    mock_view.context = mock_context
    event_bus = EventBus()
    _coord = InteractionCoordinator(view=mock_view, event_bus=event_bus)
    hotspot = HotspotModel(
        id="lever",
        name="Rusty Lever",
        polygon=Polygon(vertices=[Point(x=0.0, y=0.0), Point(x=5.0, y=0.0), Point(x=5.0, y=5.0)]),
        actions={"pull": "ink:pull_lever"},
    )

    event_bus.publish(
        event=HotspotClickedEvent(
            hotspot=hotspot,
            selected_item_id=None,
        )
    )

    mock_view.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:pull_lever",
        context=mock_context,
        speaker_name="Rusty Lever",
    )
