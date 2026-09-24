"""Compliance tests for Test Codebase Index Synchronization (CDE-TST-012)."""

from __future__ import annotations

from pathlib import Path

import pytest
from scripts.update_test_index import DEFAULT_TEST_INDEX_PATH, verify_test_index_sync

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("CDE-TST-012-C-01")
def test_test_codebase_index_file_exists() -> None:
    """Verify that docs/product/architecture/test_index.json exists."""
    index_path = PROJECT_ROOT / DEFAULT_TEST_INDEX_PATH
    assert index_path.exists(), (
        f"Test codebase index file not found at '{index_path.relative_to(PROJECT_ROOT)}'. "
        "Run 'poetry run python scripts/update_test_index.py' to generate it."
    )


@pytest.mark.compliance("CDE-TST-012-C-01")
def test_test_codebase_index_synchronized_with_disk() -> None:
    """Verify that test_index.json is completely up-to-date with all tests/ test files.

    Checks:
    - Every test_*.py file under tests/ (excluding resources) is tracked in the index.
    - No orphaned test module entries exist for deleted or renamed files.
    - SHA-256 content hashes match the current disk state.
    """
    errors = verify_test_index_sync(root_dir=PROJECT_ROOT)
    assert not errors, (
        "Test codebase index synchronization failure! Run 'poetry run python scripts/update_test_index.py' "
        "to update the index. Errors:\n" + "\n".join(f"  - {e}" for e in errors)
    )
