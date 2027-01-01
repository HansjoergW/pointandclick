"""Unit tests for InteractionCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import (
    ClearSelectedItemRequestedEvent,
    EventBus,
    HotspotClickedEvent,
    ItemCombinedEvent,
    ItemExaminedEvent,
    TriggerDialogRequestedEvent,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import HotspotModel
from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator


@pytest.fixture
def mock_context() -> MagicMock:
    ctx = MagicMock()
    ctx.config.fallback_use_item_payload = "That doesn't work here."
    ctx.config.fallback_combine_item_payload = None
    ctx.config.fallback_look_payload = None
    ctx.config.audio.action_failed_sound = None
    ctx.inventory.loc = None
    ctx.loc = None
    return ctx


@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-005", hash="32c8e")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-005-C-001", hash="eb24a")
def test_interaction_coordinator_resolves_selected_item_action(mock_context: MagicMock) -> None:
    event_bus = MagicMock(spec=EventBus)
    coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    hotspot = HotspotModel(
        id="door",
        name="Old Door",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
        actions={"use_item_brass_key": "ink:unlock_door", "look": "ink:look_door"},
    )

    payload = coord.resolve_hotspot_action_payload(hotspot=hotspot, selected_item_id="brass_key")
    assert payload == "ink:unlock_door"
    event_bus.publish.assert_called_once()
    assert isinstance(event_bus.publish.call_args.kwargs["event"], ClearSelectedItemRequestedEvent)


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-005-C-002", hash="18d40")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-005-C-003", hash="3852e")
def test_interaction_coordinator_handles_fallback_item_use(mock_context: MagicMock) -> None:
    event_bus = MagicMock(spec=EventBus)
    coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    hotspot = HotspotModel(
        id="door",
        name="Old Door",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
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


@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-003", hash="35794")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-003-C-001", hash="f2f4e")
def test_interaction_coordinator_execute_and_handle(mock_context: MagicMock) -> None:
    mock_bus = MagicMock(spec=EventBus)
    coord = InteractionCoordinator(context=mock_context, event_bus=mock_bus)
    hotspot = HotspotModel(
        id="chest",
        name="Treasure Chest",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
        actions={"open": "ink:open_chest"},
    )

    coord.handle_hotspot_action(hotspot=hotspot)
    mock_context.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:open_chest",
        context=mock_context,
        speaker_name="Treasure Chest",
    )


def test_interaction_coordinator_subscribes_to_hotspot_clicked_event(mock_context: MagicMock) -> None:
    event_bus = EventBus()
    _coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    hotspot = HotspotModel(
        id="lever",
        name="Rusty Lever",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=5, y=0), PixelPoint(x=5, y=5)]),
        actions={"pull": "ink:pull_lever"},
    )

    event_bus.publish(
        event=HotspotClickedEvent(
            hotspot=hotspot,
            selected_item_id=None,
        )
    )

    mock_context.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:pull_lever",
        context=mock_context,
        speaker_name="Rusty Lever",
    )


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-007-C-003", hash="534ac")
def test_interaction_coordinator_handles_matched_item_combination(mock_context: MagicMock) -> None:
    """Verify matched ItemCombinedEvent clears selection and dispatches action with speaker_name=None."""
    event_bus = EventBus()
    cleared: list[ClearSelectedItemRequestedEvent] = []
    event_bus.subscribe(event_type=ClearSelectedItemRequestedEvent, handler=lambda *, event: cleared.append(event))
    mock_context.inventory.get_combination_action.return_value = "ink:combine_flint_tinder"

    _coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    event_bus.publish(event=ItemCombinedEvent(source_item_id="item.flint", target_item_id="item.tinder"))

    mock_context.inventory.get_combination_action.assert_called_once_with(
        item_a="item.flint",
        item_b="item.tinder",
    )
    assert len(cleared) == 1
    mock_context.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:combine_flint_tinder",
        context=mock_context,
        speaker_name=None,
    )


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-007-C-004", hash="a068b")
def test_interaction_coordinator_handles_unmatched_combine_with_custom_fallback_and_audio(
    mock_context: MagicMock,
) -> None:
    """Verify unmatched ItemCombinedEvent plays action_failed_sound and uses fallback_combine_item_payload."""
    from pathlib import Path

    event_bus = EventBus()
    dialogs: list[TriggerDialogRequestedEvent] = []
    cleared: list[ClearSelectedItemRequestedEvent] = []
    event_bus.subscribe(event_type=TriggerDialogRequestedEvent, handler=lambda *, event: dialogs.append(event))
    event_bus.subscribe(event_type=ClearSelectedItemRequestedEvent, handler=lambda *, event: cleared.append(event))

    mock_context.inventory.get_combination_action.return_value = None
    mock_context.config.fallback_combine_item_payload = "ink:cannot_combine_items"
    mock_context.config.audio.action_failed_sound = "shared/audio/fail.ogg"
    mock_context.config.resolve_asset_path.return_value = Path("assets/shared/audio/fail.ogg")

    _coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    event_bus.publish(event=ItemCombinedEvent(source_item_id="item.key", target_item_id="item.gem"))

    assert len(cleared) == 1
    mock_context.audio.play_sfx.assert_called_once_with(file_path=Path("assets/shared/audio/fail.ogg"))
    assert dialogs == [TriggerDialogRequestedEvent(dialog_payload="ink:cannot_combine_items", speaker_name=None)]


def test_interaction_coordinator_handles_unmatched_combine_fallback_to_use_item_payload(
    mock_context: MagicMock,
) -> None:
    """Verify unmatched ItemCombinedEvent falls back to fallback_use_item_payload when combine payload is None."""
    event_bus = EventBus()
    dialogs: list[TriggerDialogRequestedEvent] = []
    event_bus.subscribe(event_type=TriggerDialogRequestedEvent, handler=lambda *, event: dialogs.append(event))

    mock_context.inventory.get_combination_action.return_value = None
    mock_context.config.fallback_combine_item_payload = None

    _coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    event_bus.publish(event=ItemCombinedEvent(source_item_id="item.key", target_item_id="item.gem"))

    assert dialogs == [TriggerDialogRequestedEvent(dialog_payload="That doesn't work here.", speaker_name=None)]


@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-008", hash="e9005")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-001", hash="3da03")
def test_interaction_coordinator_explicit_verb_and_fallback_look(mock_context: MagicMock) -> None:
    """Verify explicit verb resolution bypasses default priority and falls back to fallback_look_payload."""
    event_bus = EventBus()
    coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)
    poly = PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)])
    hotspot = HotspotModel(
        id="door",
        name="Door",
        polygon=poly,
        actions={"talk": "ink:talk_door", "look": "ink:look_door"},
    )

    assert coord.resolve_hotspot_action_payload(hotspot=hotspot, verb="look") == "ink:look_door"
    assert coord.resolve_hotspot_action_payload(hotspot=hotspot, verb="use") is None

    no_look_hotspot = HotspotModel(id="wall", name="Wall", polygon=poly, actions={"use": "ink:push_wall"})
    assert coord.resolve_hotspot_action_payload(hotspot=no_look_hotspot, verb="look") is None

    mock_context.config.fallback_look_payload = "ink:nothing_special"
    assert coord.resolve_hotspot_action_payload(hotspot=no_look_hotspot, verb="look") == "ink:nothing_special"


@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-008", hash="e9005")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-005", hash="b06fb")
def test_interaction_coordinator_handles_item_examined_event(mock_context: MagicMock) -> None:
    """Verify ItemExaminedEvent dispatches look_action, localized description, or fallback_look_payload."""
    event_bus = EventBus()
    dialogs: list[TriggerDialogRequestedEvent] = []
    event_bus.subscribe(event_type=TriggerDialogRequestedEvent, handler=lambda *, event: dialogs.append(event))
    _coord = InteractionCoordinator(context=mock_context, event_bus=event_bus)

    # 1. Explicit look_action takes priority
    mock_context.inventory.get_item_info.return_value = {
        "id": "item.key",
        "name": "Key",
        "description": "A rusty key.",
        "look_action": "ink:inspect_key",
    }
    event_bus.publish(event=ItemExaminedEvent(item_id="item.key"))
    mock_context.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:inspect_key",
        context=mock_context,
        speaker_name=None,
    )

    # 2. Fallback to description when look_action is None
    mock_context.hotspot_action_registry.dispatch.reset_mock()
    mock_context.inventory.get_item_info.return_value = {
        "id": "item.note",
        "name": "Note",
        "description": "An old torn note.",
        "look_action": None,
    }
    event_bus.publish(event=ItemExaminedEvent(item_id="item.note"))
    assert dialogs == [TriggerDialogRequestedEvent(dialog_payload="An old torn note.", speaker_name=None)]

    # 3. Fallback to fallback_look_payload when both look_action and description are empty
    mock_context.config.fallback_look_payload = "ink:generic_look"
    mock_context.inventory.get_item_info.return_value = {
        "id": "item.rock",
        "name": "Rock",
        "description": None,
        "look_action": None,
    }
    event_bus.publish(event=ItemExaminedEvent(item_id="item.rock"))
    mock_context.hotspot_action_registry.dispatch.assert_called_once_with(
        action_payload="ink:generic_look",
        context=mock_context,
        speaker_name=None,
    )
