"""Inventory — Item management and item-on-hotspot interaction logic.

Responsibilities:
- Track collected items
- Load item definitions from data/items.json
- Handle item usage on hotspots (use_item_<id> actions)
- Provide inventory UI data
"""

import logging
from pathlib import Path
from typing import Any

from pacframework.core.i18n.localization_manager import LocalizationManager

logger = logging.getLogger(__name__)


class InventoryManager:
    """Manages the player's inventory."""

    def __init__(
        self,
        *,
        items_file: Path | str | None = None,
        loc: LocalizationManager | None = None,
    ) -> None:
        self.items: list[str] = []
        self.item_db: dict[str, dict[str, Any]] = {}
        self._combinations: dict[frozenset[str], str] = {}
        self.loc: LocalizationManager | None = loc
        if items_file is not None:
            self._load_item_database(items_file=Path(items_file))

    def _load_item_database(self, *, items_file: Path) -> None:
        """Load item definitions from YAML or JSON database file."""
        from pacframework.core.inventory.models import InventoryDatabaseModel
        from pacframework.core.json.loader import load_data_file

        data = load_data_file(path=items_file)
        model = InventoryDatabaseModel.model_validate(data)
        for item in model.items:
            self.item_db[item.id] = item.model_dump()
        for combo in model.combinations:
            self._combinations[frozenset(combo.items)] = combo.action
        logger.info("Loaded %d items and %d combinations from database", len(self.item_db), len(self._combinations))

    def add_item(self, *, item_id: str) -> bool:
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

    def remove_item(self, *, item_id: str) -> bool:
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

    def has_item(self, *, item_id: str) -> bool:
        """Check if an item is in the inventory.

        Args:
            item_id: The item identifier.

        Returns:
            True if the item is in the inventory.
        """
        return item_id in self.items

    def get_item_info(self, *, item_id: str) -> dict[str, Any] | None:
        """Get the full item definition with localized name and description.

        Args:
            item_id: The item identifier.

        Returns:
            The item dict from the database, or None.
        """
        raw_info = self.item_db.get(item_id)
        if raw_info is None:
            return None

        info = dict(raw_info)
        if self.loc is not None:
            raw_name = raw_info.get("name", f"item.{item_id}.name")
            raw_desc = raw_info.get("description")
            info["name"] = self.loc.t(key=raw_name, default=raw_name)
            if raw_desc is not None:
                info["description"] = self.loc.t(key=raw_desc, default=raw_desc)
        return info

    def set_items(self, *, item_ids: list[str]) -> None:
        """Replace current inventory items with a list of item IDs.

        Args:
            item_ids: List of item identifiers to set in inventory.
        """
        self.items = [item_id for item_id in item_ids if item_id in self.item_db or not self.item_db]
        logger.debug("Set inventory items: %s", self.items)

    def get_combination_action(self, *, item_a: str, item_b: str) -> str | None:
        """Resolve an order-independent combination action payload for two items.

        Args:
            item_a: First item identifier.
            item_b: Second item identifier.

        Returns:
            The action payload string if a recipe exists for the unordered pair, else None.
        """
        if item_a == item_b:
            return None
        return self._combinations.get(frozenset((item_a, item_b)))
