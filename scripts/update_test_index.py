#!/usr/bin/env python3
"""Thin root forwarder to tools.indexing.test_index."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.indexing.test_index import (
    DEFAULT_TEST_INDEX_PATH,
    TESTS_DIR,
    build_test_index,
    compute_normalized_sha256,
    determine_test_category,
    extract_module_summary,
    extract_test_cases_and_rules,
    main,
    update_test_index_file,
    verify_test_index_sync,
)

if __name__ == "__main__":
    main()
