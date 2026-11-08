#!/usr/bin/env python3
"""Thin root forwarder to tools.arch_graph.dependency_graph."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.arch_graph.dependency_graph import generate_mermaid_graph, main, update_dependency_graph

if __name__ == "__main__":
    main()
