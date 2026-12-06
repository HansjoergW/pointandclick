"""Top-level HTML shell composer for the Project Health & Task Efficiency dashboard."""

from __future__ import annotations

from tools.task_efficiency.dashboard.scripts import get_dashboard_scripts
from tools.task_efficiency.dashboard.sections import (
    render_guide_tab,
    render_header_and_tabs,
    render_history_tab,
    render_overview_tab,
    render_specs_tab,
    render_tasks_tab,
)
from tools.task_efficiency.dashboard.styles import get_dashboard_styles


def render_dashboard_html(*, json_payload: str) -> str:
    """Render the standalone self-contained HTML document for the dashboard.

    Args:
        json_payload: Pre-serialized JSON string containing tasks, spec_stats, project_stats, and metadata.

    Returns:
        Complete HTML5 document string ready to be written to disk.
    """
    styles = get_dashboard_styles()
    header_and_tabs = render_header_and_tabs()
    overview = render_overview_tab()
    specs = render_specs_tab()
    history = render_history_tab()
    tasks = render_tasks_tab()
    guide = render_guide_tab()
    scripts = get_dashboard_scripts(json_payload=json_payload)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Project Health &amp; Task Efficiency Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
    <style>{styles}</style>
</head>
<body>
    {header_and_tabs}
    <main>
        {overview}
        {specs}
        {history}
        {tasks}
        {guide}
    </main>
    <script>{scripts}</script>
</body>
</html>
"""
