"""Compliance tests for Codebase Index Synchronization (ARC-LAY-012)."""

from __future__ import annotations

from pathlib import Path

import pytest
from scripts.update_code_index import DEFAULT_INDEX_PATH, verify_code_index_sync

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("ARC-LAY-012-C-01")
def test_codebase_index_file_exists() -> None:
    """Verify that docs/product/architecture/code_index.json exists."""
    index_path = PROJECT_ROOT / DEFAULT_INDEX_PATH
    assert index_path.exists(), (
        f"Codebase index file not found at '{index_path.relative_to(PROJECT_ROOT)}'. "
        "Run 'poetry run python scripts/update_code_index.py' to generate it."
    )


@pytest.mark.compliance("ARC-LAY-012-C-01")
def test_codebase_index_synchronized_with_disk() -> None:
    """Verify that code_index.json is completely up-to-date with all src/pacframework/ modules.

    Checks:
    - Every .py file under src/pacframework/ is tracked in the index.
    - No orphaned module entries exist for deleted or renamed files.
    - SHA-256 content hashes match the current disk state.
    """
    errors = verify_code_index_sync(root_dir=PROJECT_ROOT)
    assert not errors, (
        "Codebase index synchronization failure! Run 'poetry run python scripts/update_code_index.py' "
        "to update the index. Errors:\n" + "\n".join(f"  - {e}" for e in errors)
    )
