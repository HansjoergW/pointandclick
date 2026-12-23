"""Architectural indexing and codebase mapping tools."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tools.indexing.code_index import (
        build_code_index,
        generate_code_index,
        update_code_index,
        update_code_index_file,
        verify_code_index_sync,
    )
    from tools.indexing.module_map import (
        generate_module_map,
        scan_subsystems,
        update_module_map,
        update_module_map_file,
    )
    from tools.indexing.test_index import (
        build_test_index,
        generate_test_index,
        update_test_index,
        update_test_index_file,
        verify_test_index_sync,
    )

__all__ = [
    "build_code_index",
    "build_test_index",
    "generate_code_index",
    "generate_module_map",
    "generate_test_index",
    "scan_subsystems",
    "update_code_index",
    "update_code_index_file",
    "update_module_map",
    "update_module_map_file",
    "update_test_index",
    "update_test_index_file",
    "verify_code_index_sync",
    "verify_test_index_sync",
]


def __getattr__(name: str) -> object:  # ruff: ignore[too-many-positional-arguments]
    """Lazy import symbols to prevent runpy sys.modules RuntimeWarning on python -m execution."""
    if name in (
        "build_code_index",
        "generate_code_index",
        "update_code_index",
        "update_code_index_file",
        "verify_code_index_sync",
    ):
        import tools.indexing.code_index as _mod

        return getattr(_mod, name)
    if name in (
        "generate_module_map",
        "scan_subsystems",
        "update_module_map",
        "update_module_map_file",
        "verify_module_map_sync",
    ):
        import tools.indexing.module_map as _mod

        return getattr(_mod, name)
    if name in (
        "build_test_index",
        "generate_test_index",
        "update_test_index",
        "update_test_index_file",
        "verify_test_index_sync",
    ):
        import tools.indexing.test_index as _mod

        return getattr(_mod, name)
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
