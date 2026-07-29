"""Inventory — Item management and item-on-hotspot interaction logic.

Responsibilities:
- Track collected items
- Load item definitions from data/items.json
- Handle item usage on hotspots (use_item_<id> actions)
- Provide inventory UI data
"""

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Path to the project root (three levels up from src/pacframework/scene/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class Inventory:
    """Manages the player's inventory."""

    def __init__(self, items_file: Path | str | None = None) -> None:
        self.items: list[str] = []
        self.item_db: dict[str, dict[str, Any]] = {}
        if items_file is not None:
            self._load_item_database(Path(items_file))

    def _load_item_database(self, items_file: Path) -> None:
        """Load item definitions from JSON database file."""
        with open(items_file, encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
        for item in data.get("items", []):
            self.item_db[item["id"]] = item
        logger.info("Loaded %d items from database", len(self.item_db))

    def add_item(self, item_id: str) -> bool:
        """Add an item to the inventory.

        Args:
            item_id: The item identifier.

        Returns:
            True if item was added, False if already in inventory or unknown.
        """
        if item_id not in self.items and item_id in self.item_db:
            self.items.append(item_id)
            logger.info("Added item to inventory: %s", item_id)
            return True
        return False

    def remove_item(self, item_id: str) -> bool:
        """Remove an item from the inventory.

        Args:
            item_id: The item identifier.

        Returns:
            True if item was removed, False if not found.
        """
        if item_id in self.items:
            self.items.remove(item_id)
            logger.info("Removed item from inventory: %s", item_id)
            return True
        return False

    def has_item(self, item_id: str) -> bool:
        """Check if an item is in the inventory.

        Args:
            item_id: The item identifier.

        Returns:
            True if the item is in the inventory.
        """
        return item_id in self.items

    def get_item_info(self, item_id: str) -> dict[str, Any] | None:
        """Get the full item definition.

        Args:
            item_id: The item identifier.

        Returns:
            The item dict from the database, or None.
        """
        return self.item_db.get(item_id)
