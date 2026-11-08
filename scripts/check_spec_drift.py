#!/usr/bin/env python3
"""Thin root forwarder to tools.spec_governance.drift."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.spec_governance.drift import (
    DriftRecord,
    MarkerRef,
    SpecItem,
    audit_spec_drift,
    check_spec_drift,
    main,
    scan_specification_items,
    scan_test_markers,
)

if __name__ == "__main__":
    sys.exit(main())
