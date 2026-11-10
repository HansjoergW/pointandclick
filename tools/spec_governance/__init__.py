"""Specification Governance & Drift Engine Package."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tools.spec_governance.drift import check_spec_drift, scan_specification_items, scan_test_markers
    from tools.spec_governance.hasher import compute_spec_hash, normalize_spec_text
    from tools.spec_governance.overview import generate_all_overviews
    from tools.spec_governance.parser import collect_specs

__all__ = [
    "check_spec_drift",
    "collect_specs",
    "compute_spec_hash",
    "generate_all_overviews",
    "normalize_spec_text",
    "scan_specification_items",
    "scan_test_markers",
]


def __getattr__(name: str) -> object:
    """Lazy import symbols to prevent runpy sys.modules RuntimeWarning on python -m execution."""
    if name in ("check_spec_drift", "scan_specification_items", "scan_test_markers"):
        import tools.spec_governance.drift as _mod

        return getattr(_mod, name)
    if name in ("compute_spec_hash", "normalize_spec_text"):
        import tools.spec_governance.hasher as _mod

        return getattr(_mod, name)
    if name == "generate_all_overviews":
        import tools.spec_governance.overview as _mod

        return getattr(_mod, name)
    if name == "collect_specs":
        import tools.spec_governance.parser as _mod

        return getattr(_mod, name)
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
