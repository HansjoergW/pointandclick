"""Data models for inventory items and player inventory state."""

from pydantic import BaseModel, Field


class ItemModel(BaseModel):
    """Pydantic model representing an inventory item."""

    id: str = Field(description="Unique item identifier (e.g. 'brass_key').")
    name: str = Field(description="Display name of the item or translation key.")
    name_key: str | None = Field(default=None, description="Translation key for item name.")
    icon: str | None = Field(default=None, description="Relative path to item icon texture.")
    description: str | None = Field(default=None, description="Optional detailed item description or translation key.")
    combinable_with: list[str] = Field(
        default_factory=list, description="List of item IDs this item can be combined with."
    )


class InventoryDatabaseModel(BaseModel):
    """Database model containing list of all registered inventory items."""

    items: list[ItemModel] = Field(default_factory=list, description="List of registered inventory items.")


class InventoryStateModel(BaseModel):
    """Runtime state model for items currently held in the player's inventory."""

    items: list[str] = Field(default_factory=list, description="List of item IDs currently held.")
    active_item: str | None = Field(default=None, description="Item ID currently selected for interactions.")


__all__ = ["InventoryDatabaseModel", "InventoryStateModel", "ItemModel"]
