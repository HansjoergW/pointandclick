"""Compliance tests for Architectural Module Map Synchronization (ARC-LAY-012-C-02)."""

from __future__ import annotations

from pathlib import Path

import pytest
from scripts.update_module_map import DEFAULT_MODULE_MAP_PATH, verify_module_map_sync

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("ARC-LAY-012-C-02")
def test_module_map_file_exists() -> None:
    """Verify that docs/product/architecture/module_map.md exists."""
    map_path = PROJECT_ROOT / DEFAULT_MODULE_MAP_PATH
    assert map_path.exists(), (
        f"Module map file not found at '{map_path.relative_to(PROJECT_ROOT)}'. "
        "Run 'poetry run python scripts/update_module_map.py' to generate it."
    )


@pytest.mark.compliance("ARC-LAY-012-C-02")
def test_module_map_synchronized_with_disk() -> None:
    """Verify that module_map.md is completely up-to-date with all src/ packages.

    Checks:
    - docs/product/architecture/module_map.md content matches fresh scan output.
    - No missing or orphaned package entries exist.
    """
    errors = verify_module_map_sync(root_dir=PROJECT_ROOT)
    assert not errors, (
        "Module map synchronization failure! Run 'poetry run python scripts/update_module_map.py' "
        "to update the map. Errors:\n" + "\n".join(f"  - {e}" for e in errors)
    )
