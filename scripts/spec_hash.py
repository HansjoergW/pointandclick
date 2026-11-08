#!/usr/bin/env python3
"""Thin root forwarder to tools.spec_governance.hasher."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.spec_governance.hasher import compute_spec_hash, normalize_spec_text

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(compute_spec_hash(text=" ".join(sys.argv[1:])))
