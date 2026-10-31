#!/usr/bin/env python
"""Forwarding shim for task efficiency CLI delegating to tools.task_efficiency.cli."""

from __future__ import annotations

import sys
from pathlib import Path

# Add project root to sys.path so tools.task_efficiency can be cleanly imported
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.task_efficiency.cli import (
    DEFAULT_DB_PATH,
    EfficiencyDatabase,
    TableManager,
    TaskEfficiencyReport,
    TranscriptAnalyzer,
    find_archive_path,
    format_report_json,
    format_report_markdown,
    generate_dashboard_html,
    main,
)

__all__ = [
    "DEFAULT_DB_PATH",
    "EfficiencyDatabase",
    "TableManager",
    "TaskEfficiencyReport",
    "TranscriptAnalyzer",
    "find_archive_path",
    "format_report_json",
    "format_report_markdown",
    "generate_dashboard_html",
    "main",
]

if __name__ == "__main__":
    main()
