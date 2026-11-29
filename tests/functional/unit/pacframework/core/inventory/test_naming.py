"""Unit tests for inventory naming conventions (DR-006)."""

import pytest

from pacframework.core.inventory.naming import item_id_to_var_name, var_name_to_item_id


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-004-C-004", hash="da5f3")
def test_item_id_to_var_name() -> None:
    """Verify conversion from canonical item ID to narrative variable name."""
    assert item_id_to_var_name(item_id="item.small_key") == "has_item_small_key"
    assert item_id_to_var_name(item_id="item.key") == "has_item_key"
    assert item_id_to_var_name(item_id="item.gem_ring") == "has_item_gem_ring"
    assert item_id_to_var_name(item_id="key") == "has_key"


def test_var_name_to_item_id() -> None:
    """Verify extraction of item ID from narrative variable name."""
    assert var_name_to_item_id(var_name="has_item_small_key") == "item.small_key"
    assert var_name_to_item_id(var_name="has_item_key") == "item.key"
    assert var_name_to_item_id(var_name="knows_key_location") is None
    assert var_name_to_item_id(var_name="has_other_thing") is None
