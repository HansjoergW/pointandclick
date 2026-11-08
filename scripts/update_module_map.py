#!/usr/bin/env python3
"""Thin root forwarder to tools.indexing.module_map."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.indexing.module_map import (
    DEFAULT_MODULE_MAP_PATH,
    SUBSYSTEM_GROUPS,
    extract_docstring_summary,
    extract_key_symbols,
    generate_module_map,
    generate_module_map_content,
    main,
    render_module_map_markdown,
    scan_subsystems,
    update_module_map,
    update_module_map_file,
    verify_module_map_sync,
)

if __name__ == "__main__":
    main()
