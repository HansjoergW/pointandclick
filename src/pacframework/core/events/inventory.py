"""Inventory and item event definitions."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class ItemSelectedEvent:
    """Emitted when active inventory item selection changes."""

    item_id: str | None


@dataclass(frozen=True, kw_only=True)
class ClearSelectedItemRequestedEvent:
    """Request clearing / deselecting active inventory item."""


@dataclass(frozen=True, kw_only=True)
class ItemCombinedEvent:
    """Emitted when the player attempts to combine one inventory item with another."""

    source_item_id: str
    target_item_id: str


@dataclass(frozen=True, kw_only=True)
class ItemExaminedEvent:
    """Emitted when the player right-clicks an inventory item to examine it."""

    item_id: str
