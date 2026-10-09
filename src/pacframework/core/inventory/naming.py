"""Naming conventions and derivations for inventory items and narrative variables."""


def item_id_to_var_name(*, item_id: str) -> str:
    """Convert a canonical item ID (e.g. 'item.small_key') to narrative variable name ('has_item_small_key').

    Args:
        item_id: Unique item identifier, typically starting with 'item.'.

    Returns:
        Formatted narrative variable name according to DR-006.
    """
    clean_id = item_id.replace(".", "_")
    return f"has_{clean_id}"


def var_name_to_item_id(*, var_name: str) -> str | None:
    """Extract item ID from narrative variable name if it matches 'has_item_*'.

    Args:
        var_name: Name of the narrative story variable.

    Returns:
        Reconstructed item ID (e.g. 'item.small_key') or None if not an item variable.
    """
    if not var_name.startswith("has_item_"):
        return None
    suffix = var_name[len("has_item_") :]
    return f"item.{suffix}"
