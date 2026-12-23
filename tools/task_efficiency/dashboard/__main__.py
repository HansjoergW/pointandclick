"""CLI entry point for task efficiency dashboard generator (`python -m tools.task_efficiency.dashboard`)."""

from __future__ import annotations

import sys

from tools.task_efficiency.dashboard.builder import generate_dashboard_html


def main(*, argv: list[str] | None = None) -> int:
    """Generate the task efficiency HTML dashboard."""
    output_path = generate_dashboard_html()
    print(f"Dashboard generated successfully at: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
