"""Unit tests for interaction events."""

from unittest.mock import MagicMock

from pacframework.core.events import interaction
from pacframework.core.events.interaction import HotspotClickedEvent, HotspotInteractedEvent


def test_interaction_events_instantiation() -> None:
    evt = HotspotInteractedEvent(hotspot_id="door", action_name="open")
    assert evt.hotspot_id == "door"
    assert evt.action_name == "open"

    mock_hotspot = MagicMock()
    click_evt = HotspotClickedEvent(hotspot=mock_hotspot, selected_item_id="key")
    assert click_evt.hotspot is mock_hotspot
    assert click_evt.selected_item_id == "key"

    default_click_evt = HotspotClickedEvent(hotspot=mock_hotspot)
    assert default_click_evt.selected_item_id is None
    assert default_click_evt.verb is None

    verb_click_evt = HotspotClickedEvent(hotspot=mock_hotspot, verb="look")
    assert verb_click_evt.verb == "look"
    assert verb_click_evt.selected_item_id is None
    assert interaction is not None
