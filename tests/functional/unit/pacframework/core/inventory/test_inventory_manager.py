from pathlib import Path

from pacframework.core.inventory.inventory_manager import InventoryManager

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
ITEMS_FILE = TEST_RESOURCES_DIR / "data" / "items.json"


class TestInventory:
    """Tests for the Inventory system."""

    def test_add_and_has_item(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        assert inv.has_item(item_id="key_primary") is False
        assert inv.add_item(item_id="key_primary") is True
        assert inv.has_item(item_id="key_primary") is True

    def test_add_duplicate_item(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        assert inv.add_item(item_id="key_primary") is False

    def test_remove_item(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        inv.add_item(item_id="key_primary")
        assert inv.remove_item(item_id="key_primary") is True
        assert inv.has_item(item_id="key_primary") is False

    def test_item_info(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        info = inv.get_item_info(item_id="key_primary")
        assert info is not None
        assert info["name"] == "Primary Key"
