from pathlib import Path

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.inventory.inventory_manager import InventoryManager

ITEMS_FILE = SUPPORT_RESOURCES_DIR / "data" / "items.json"


class TestInventory:
    """Tests for the Inventory system."""

    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-004-C-002", hash="df5f1")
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

    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-004-C-003", hash="35b45")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-004-C-005", hash="76f69")
    def test_item_info(self):
        inv = InventoryManager(items_file=ITEMS_FILE)
        info = inv.get_item_info(item_id="key_primary")
        assert info is not None
        assert info["name"] == "Primary Key"

    @pytest.mark.feature("F-FW-INTERACTION-INVENTORY-004", hash="2e9fc")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-004-C-001", hash="ddf73")
    def test_inventory_from_yaml(self, tmp_path: Path):
        import yaml

        items_data = {
            "items": [
                {
                    "id": "brass_key",
                    "name": "Brass Key",
                    "description": "An old tarnished key.",
                }
            ]
        }
        yaml_path = tmp_path / "items.yaml"
        yaml_path.write_text(yaml.safe_dump(items_data), encoding="utf-8")

        inv = InventoryManager(items_file=yaml_path)
        assert inv.add_item(item_id="brass_key") is True
        assert inv.has_item(item_id="brass_key") is True

    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-007-C-002", hash="477f2")
    def test_get_combination_action_order_independent(self, tmp_path: Path) -> None:
        """Verify get_combination_action resolves unordered pairs and rejects self/unknown pairs."""
        import yaml

        items_data = {
            "items": [
                {"id": "item.flint", "name": "Flint"},
                {"id": "item.tinder", "name": "Tinder"},
                {"id": "item.key", "name": "Key"},
            ],
            "combinations": [
                {"items": ["item.flint", "item.tinder"], "action": "ink:combine_fire"},
            ],
        }
        yaml_path = tmp_path / "items.yaml"
        yaml_path.write_text(yaml.safe_dump(items_data), encoding="utf-8")

        inv = InventoryManager(items_file=yaml_path)
        assert inv.get_combination_action(item_a="item.flint", item_b="item.tinder") == "ink:combine_fire"
        assert inv.get_combination_action(item_a="item.tinder", item_b="item.flint") == "ink:combine_fire"
        assert inv.get_combination_action(item_a="item.flint", item_b="item.flint") is None
        assert inv.get_combination_action(item_a="item.flint", item_b="item.key") is None
