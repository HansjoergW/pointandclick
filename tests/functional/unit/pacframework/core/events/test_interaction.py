"""Unit tests for interaction events."""

from pacframework.core.events import interaction
from pacframework.core.events.interaction import HotspotInteractedEvent


def test_interaction_events_instantiation() -> None:
    evt = HotspotInteractedEvent(hotspot_id="door", action_name="open")
    assert evt.hotspot_id == "door"
    assert evt.action_name == "open"
    assert interaction is not None
