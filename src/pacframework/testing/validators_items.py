"""Validation helpers for inventory item conventions and story variable duality (DR-006)."""

import json
from pathlib import Path
from typing import Any

from pacframework.core.inventory.naming import item_id_to_var_name
from pacframework.core.json.loader import load_data_file


def validate_item_narrative_duality(*, items_path: Path, story_path: Path) -> None:
    """Validate that all inventory items start with 'item.' and have matching story variables (DR-006).

    Args:
        items_path: Path to items.yaml or items.json.
        story_path: Path to compiled main_story.json.

    Raises:
        FileNotFoundError: If items file or story file does not exist.
        AssertionError: If an item does not conform to naming or lacks the corresponding story variable.
    """
    if not items_path.is_file():
        msg = f"Items definition file not found: {items_path}"
        raise FileNotFoundError(msg)
    if not story_path.is_file():
        msg = f"Story file not found: {story_path}"
        raise FileNotFoundError(msg)

    items_data: Any = load_data_file(path=items_path)
    item_list: list[dict[str, Any]] = items_data.get("items", []) if isinstance(items_data, dict) else []
    if not item_list:
        msg = f"No items found in items file: {items_path}"
        raise AssertionError(msg)

    story_data: dict[str, Any] = json.loads(story_path.read_text(encoding="utf-8"))
    root_elements: list[Any] = story_data.get("root", [])
    if len(root_elements) < 3:
        msg = f"Invalid Ink story structure in {story_path}: root array too short"
        raise AssertionError(msg)

    # Ink compiler stores global variable declarations at root[2]["global decl"]
    global_decl: list[Any] = root_elements[2].get("global decl", []) if isinstance(root_elements[2], dict) else []
    declared_vars: set[str] = set()
    for item in global_decl:
        if isinstance(item, dict) and "VAR=" in item:
            declared_vars.add(str(item["VAR="]))

    for item_entry in item_list:
        item_id = item_entry.get("id", "")
        if not item_id.startswith("item."):
            msg = f"Item ID '{item_id}' violates DR-006 (must start with 'item.')"
            raise AssertionError(msg)

        expected_var = item_id_to_var_name(item_id=item_id)
        if expected_var not in declared_vars:
            msg = f"Item '{item_id}' missing required narrative variable '{expected_var}' in {story_path.name} (DR-006)"
            raise AssertionError(msg)
