"""Data models for inventory items and player inventory state."""

from pydantic import BaseModel, Field, model_validator


class ItemModel(BaseModel):
    """Pydantic model representing an inventory item."""

    id: str = Field(description="Unique item identifier (e.g. 'brass_key').")
    name: str = Field(description="Display name of the item or translation key.")
    name_key: str | None = Field(default=None, description="Translation key for item name.")
    icon: str | None = Field(default=None, description="Relative path to item icon texture.")
    description: str | None = Field(default=None, description="Optional detailed item description or translation key.")
    look_action: str | None = Field(
        default=None,
        description="Optional action payload dispatched via HotspotActionRegistry when right-click examining the item.",
    )


class ItemCombinationModel(BaseModel):
    """Pydantic model representing a declarative item-on-item combination recipe."""

    items: tuple[str, str] = Field(description="Unordered pair of two distinct item IDs to combine.")
    action: str = Field(
        min_length=1,
        description="Action payload dispatched via HotspotActionRegistry when the two items are combined.",
    )

    @model_validator(mode="after")
    def _validate_recipe(self) -> "ItemCombinationModel":
        """Ensure combination pairs two distinct non-empty item IDs and has a non-empty action."""
        item_a, item_b = self.items[0].strip(), self.items[1].strip()
        if not item_a or not item_b:
            msg = "Combination item IDs must be non-empty strings."
            raise ValueError(msg)
        if item_a == item_b:
            msg = f"Cannot combine an item with itself: '{item_a}'."
            raise ValueError(msg)
        self.items = (item_a, item_b)

        stripped_action = self.action.strip()
        if not stripped_action:
            msg = "Combination action payload must be a non-empty string."
            raise ValueError(msg)
        self.action = stripped_action
        return self


class InventoryDatabaseModel(BaseModel):
    """Database model containing registered inventory items and combination recipes."""

    items: list[ItemModel] = Field(default_factory=list, description="List of registered inventory items.")
    combinations: list[ItemCombinationModel] = Field(
        default_factory=list,
        description="Declarative item-on-item combination recipes.",
    )

    @model_validator(mode="after")
    def _validate_combinations(self) -> "InventoryDatabaseModel":
        """Validate that all combination item IDs exist and no duplicate unordered pairs exist."""
        known_ids = {item.id for item in self.items}
        seen_pairs: set[frozenset[str]] = set()
        for combo in self.combinations:
            for item_id in combo.items:
                if item_id not in known_ids:
                    msg = f"Combination references unknown item ID: '{item_id}'."
                    raise ValueError(msg)
            pair = frozenset(combo.items)
            if pair in seen_pairs:
                msg = f"Duplicate item combination pair: {sorted(pair)}."
                raise ValueError(msg)
            seen_pairs.add(pair)
        return self


class InventoryStateModel(BaseModel):
    """Runtime state model for items currently held in the player's inventory."""

    items: list[str] = Field(default_factory=list, description="List of item IDs currently held.")
    active_item: str | None = Field(default=None, description="Item ID currently selected for interactions.")


__all__ = ["InventoryDatabaseModel", "InventoryStateModel", "ItemCombinationModel", "ItemModel"]
