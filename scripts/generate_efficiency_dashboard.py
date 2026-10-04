"""Forwarding wrapper for generate_efficiency_dashboard.py relocated to analyze-task-efficiency skill."""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_SCRIPT = (
    Path(__file__).resolve().parent.parent
    / ".agents"
    / "skills"
    / "analyze-task-efficiency"
    / "scripts"
    / "generate_efficiency_dashboard.py"
)

if __name__ == "__main__":
    import runpy

    runpy.run_path(str(SKILL_SCRIPT), run_name="__main__")
