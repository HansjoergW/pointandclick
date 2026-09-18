"""Unit tests for inventory events."""

from pacframework.core.events import inventory
from pacframework.core.events.inventory import ClearSelectedItemRequestedEvent, ItemSelectedEvent


def test_inventory_events_instantiation() -> None:
    sel = ItemSelectedEvent(item_id="key")
    assert sel.item_id == "key"

    clear = ClearSelectedItemRequestedEvent()
    assert isinstance(clear, ClearSelectedItemRequestedEvent)
    assert inventory is not None
