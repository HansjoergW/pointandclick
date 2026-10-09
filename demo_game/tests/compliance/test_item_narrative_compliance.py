"""Compliance tests for inventory item naming conventions and narrative variable duality (DR-006)."""

import json
from pathlib import Path

import pytest
import yaml

from pacframework.core.inventory.naming import item_id_to_var_name

GAME_ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.mark.compliance("CDE-ITM-001-C-01")
def test_demo_game_items_naming_and_variable_duality() -> None:
    """Verify that all items start with 'item.' and have a corresponding Ink story variable."""
    items_path = GAME_ROOT / "assets" / "data" / "items.yaml"
    story_path = GAME_ROOT / "assets" / "story" / "main_story.json"

    assert items_path.exists(), f"Items definition file not found: {items_path}"
    assert story_path.exists(), f"Story file not found: {story_path}"

    items_data = yaml.safe_load(items_path.read_text(encoding="utf-8"))
    item_list = items_data.get("items", []) if isinstance(items_data, dict) else []
    assert len(item_list) > 0, "No items found in items.yaml"

    story_data = json.loads(story_path.read_text(encoding="utf-8"))
    root_elements = story_data.get("root", [])
    assert len(root_elements) >= 3, "Invalid ink story structure"

    # Global declarations block is at root[2]["global decl"]
    global_decl = root_elements[2].get("global decl", [])
    declared_vars: set[str] = set()
    for item in global_decl:
        if isinstance(item, dict) and "VAR=" in item:
            declared_vars.add(str(item["VAR="]))

    for item in item_list:
        item_id = item.get("id", "")
        # Check 1: Must start with 'item.'
        assert item_id.startswith("item."), f"Item ID '{item_id}' violates DR-006 (must start with 'item.')"

        # Check 2: Corresponding story variable must exist
        expected_var = item_id_to_var_name(item_id=item_id)
        assert expected_var in declared_vars, (
            f"Item '{item_id}' missing required narrative variable '{expected_var}' in main_story.json (DR-006)"
        )
