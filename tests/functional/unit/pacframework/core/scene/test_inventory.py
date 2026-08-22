from pathlib import Path

from pacframework.core.scene.inventory import Inventory

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
ITEMS_FILE = TEST_RESOURCES_DIR / "data" / "items.json"


class TestInventory:
    """Tests for the Inventory system."""

    def test_add_and_has_item(self):
        inv = Inventory(ITEMS_FILE)
        assert inv.has_item("key") is False
        assert inv.add_item("key") is True
        assert inv.has_item("key") is True

    def test_add_duplicate_item(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        assert inv.add_item("key") is False

    def test_remove_item(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        assert inv.remove_item("key") is True
        assert inv.has_item("key") is False

    def test_item_info(self):
        inv = Inventory(ITEMS_FILE)
        info = inv.get_item_info("key")
        assert info is not None
        assert info["name"] == "Rostiger Schlüssel"
