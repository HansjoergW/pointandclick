"""Unit tests for core.inventory.models ItemModel, ItemCombinationModel, and InventoryStateModel."""

import pytest
from pydantic import ValidationError

from pacframework.core.inventory.models import (
    InventoryDatabaseModel,
    InventoryStateModel,
    ItemCombinationModel,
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
        look_action="ink:inspect_brass_key",
    )

    assert item.id == "brass_key"
    assert item.name == "Brass Key"
    assert item.name_key == "item.brass_key"
    assert item.icon == "items/brass_key.png"
    assert item.description == "A rusty key."
    assert item.look_action == "ink:inspect_brass_key"

    minimal = ItemModel(id="coin", name="Coin")
    assert minimal.look_action is None


def test_inventory_database_and_state_models() -> None:
    """Verifies collection holding in InventoryDatabaseModel and InventoryStateModel."""
    db = InventoryDatabaseModel(items=[ItemModel(id="map", name="Map")])
    assert len(db.items) == 1
    assert db.combinations == []

    state = InventoryStateModel(items=["map", "brass_key"], active_item="map")
    assert state.items == ["map", "brass_key"]
    assert state.active_item == "map"


def test_item_combination_model_validation() -> None:
    """Verifies ItemCombinationModel accepts distinct items and rejects self-combine or empty action."""
    combo = ItemCombinationModel(items=("item.flint", "item.tinder"), action="  ink:make_fire  ")
    assert combo.items == ("item.flint", "item.tinder")
    assert combo.action == "ink:make_fire"

    with pytest.raises(ValidationError, match="Cannot combine an item with itself"):
        ItemCombinationModel(items=("item.flint", "item.flint"), action="ink:make_fire")

    with pytest.raises(ValidationError):
        ItemCombinationModel(items=("item.flint", "item.tinder"), action="   ")

    with pytest.raises(ValidationError):
        ItemCombinationModel(items=("", "item.tinder"), action="ink:make_fire")


@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-007", hash="3667e")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-007-C-001", hash="77785")
def test_inventory_database_combinations_validation() -> None:
    """Verifies InventoryDatabaseModel validates known item IDs and rejects duplicate unordered pairs."""
    items = [
        ItemModel(id="item.flint", name="Flint"),
        ItemModel(id="item.tinder", name="Tinder"),
    ]
    db = InventoryDatabaseModel(
        items=items,
        combinations=[ItemCombinationModel(items=("item.flint", "item.tinder"), action="ink:make_fire")],
    )
    assert len(db.combinations) == 1

    with pytest.raises(ValidationError, match="unknown item ID"):
        InventoryDatabaseModel(
            items=items,
            combinations=[ItemCombinationModel(items=("item.flint", "item.unknown"), action="ink:make_fire")],
        )

    with pytest.raises(ValidationError, match="Duplicate item combination pair"):
        InventoryDatabaseModel(
            items=items,
            combinations=[
                ItemCombinationModel(items=("item.flint", "item.tinder"), action="ink:make_fire"),
                ItemCombinationModel(items=("item.tinder", "item.flint"), action="ink:make_fire_alt"),
            ],
        )
