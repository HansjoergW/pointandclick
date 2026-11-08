#!/usr/bin/env python3
"""Thin root forwarder to tools.indexing.code_index."""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.indexing.code_index import (
    DEFAULT_INDEX_PATH,
    SOURCE_DIRS,
    build_code_index,
    compute_normalized_sha256,
    determine_layer,
    extract_exported_symbols,
    extract_module_summary,
    main,
    update_code_index_file,
    verify_code_index_sync,
)

if __name__ == "__main__":
    main()
