"""Inventory package."""

from pacframework.core.inventory.inventory_manager import InventoryManager
from pacframework.core.inventory.models import InventoryStateModel, ItemModel

# Backward compatibility alias
Inventory = InventoryManager

__all__ = ["Inventory", "InventoryManager", "InventoryStateModel", "ItemModel"]
