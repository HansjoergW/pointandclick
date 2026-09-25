"""Unit tests for core.inventory.models ItemModel and InventoryStateModel."""

from pacframework.core.inventory.models import (
    InventoryDatabaseModel,
    InventoryStateModel,
    ItemModel,
)


def test_item_model_instantiation() -> None:
    """Verifies ItemModel fields and defaults."""
    item = ItemModel(
        id="brass_key",
        name="Brass Key",
        name_key="item.brass_key",
        icon="items/brass_key.png",
        description="A rusty key.",
        combinable_with=["box"],
    )

    assert item.id == "brass_key"
    assert item.name == "Brass Key"
    assert item.combinable_with == ["box"]


def test_inventory_database_and_state_models() -> None:
    """Verifies collection holding in InventoryDatabaseModel and InventoryStateModel."""
    db = InventoryDatabaseModel(items=[ItemModel(id="map", name="Map")])
    assert len(db.items) == 1

    state = InventoryStateModel(items=["map", "brass_key"], active_item="map")
    assert state.items == ["map", "brass_key"]
    assert state.active_item == "map"
