"""Specification Governance & Drift Engine Package."""

from __future__ import annotations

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

