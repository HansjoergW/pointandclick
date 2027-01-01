"""Unit tests for inventory events."""

from pacframework.core.events import inventory
from pacframework.core.events.inventory import (
    ClearSelectedItemRequestedEvent,
    ItemCombinedEvent,
    ItemExaminedEvent,
    ItemSelectedEvent,
)


def test_inventory_events_instantiation() -> None:
    sel = ItemSelectedEvent(item_id="key")
    assert sel.item_id == "key"

    clear = ClearSelectedItemRequestedEvent()
    assert isinstance(clear, ClearSelectedItemRequestedEvent)

    combined = ItemCombinedEvent(source_item_id="flint", target_item_id="tinder")
    assert combined.source_item_id == "flint"
    assert combined.target_item_id == "tinder"

    examined = ItemExaminedEvent(item_id="key")
    assert examined.item_id == "key"
    assert inventory is not None
