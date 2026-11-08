#!/usr/bin/env python3
"""Thin root forwarder to tools.spec_governance.overview."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.spec_governance.overview import (
    ALLOWED_DOMAINS,
    DOMAIN_TITLES,
    SPECS_ROOT,
    SpecItem,
    build_mermaid_graph,
    collect_specs,
    generate_domain_readme,
    generate_root_readme,
    main,
    parse_frontmatter,
    update_all_spec_overviews,
)

if __name__ == "__main__":
    main()
