#!/usr/bin/env python
"""Forwarding shim for efficiency dashboard generator delegating to tools.task_efficiency.dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

# Add project root to sys.path so tools.task_efficiency can be cleanly imported
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.task_efficiency.dashboard import generate_dashboard_html

if __name__ == "__main__":
    generate_dashboard_html()
