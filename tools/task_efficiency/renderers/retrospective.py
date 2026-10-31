"""Retrospective section formatter for task documents and log audits."""

from __future__ import annotations

import re
from pathlib import Path

from tools.task_efficiency.models import TaskEfficiencyReport


def _format_hotspots_and_loops(*, report: TaskEfficiencyReport) -> list[str]:
    """Format hotspots and detected friction loops."""
    lines: list[str] = ["### 2. File Inspection Hotspots & Friction Loops"]
    hotspots = [s for s in report.top_inspected_files if s.inspection_count >= 4]
    if hotspots:
        lines.append("- **Inspection Hotspots (>=4 views):**")
        for stat in hotspots:
            name = Path(stat.file_path).name
            lines.append(f"  - `{name}` ({stat.inspection_count} views): `{stat.file_path}`")
    else:
        lines.append("- **Inspection Hotspots:** None (all files inspected < 4 times).")

    if report.inspection_loops:
        lines.append("- **Detected Friction Loops:**")
        for loop in report.inspection_loops:
            lines.append(f"  - ⚠️ {loop}")
    else:
        lines.append("- **Detected Friction Loops:** None detected.")
    lines.append("")
    return lines


def _format_recurrences_and_learnings(
    *,
    report: TaskEfficiencyReport,
    custom_learnings: list[str] | None = None,
) -> list[str]:
    """Format recurrences, heuristics, and actionable learnings."""
    lines: list[str] = ["### 3. Detected Recurrences & Lessons Evaluated"]
    if report.recommendations:
        for rec in report.recommendations:
            lines.append(f"- 💡 {rec}")
    else:
        lines.append("- No repetitive friction patterns or rule escalations observed.")
    lines.append("")

    lines.append("### 4. Actionable Lessons Learned for Repository")
    if custom_learnings:
        for item in custom_learnings:
            clean_item = item.strip()
            lines.append(clean_item if clean_item.startswith("- ") else f"- {clean_item}")
    else:
        lines.append("- None")
    lines.append("")
    return lines


def extract_existing_learnings(*, task_content: str) -> list[str]:
    """Extract existing actionable learnings from a task document.

    Parses markdown bullet points under '### 4. Actionable Lessons Learned for Repository'.
    Ignores default placeholders like '- None'.

    Args:
        task_content: Raw markdown content of the task file.

    Returns:
        List of bullet point strings.
    """
    marker = "### 4. Actionable Lessons Learned for Repository"
    if marker not in task_content:
        return []

    tail = task_content.split(marker, 1)[1]
    # Stop at the next markdown section header (## or ###) or end
    section_match = re.search(r"\n(?=#{2,3}\s+|\Z)", tail)
    block = tail[: section_match.start()] if section_match else tail

    learnings: list[str] = []
    for line in block.splitlines():
        stripped = line.strip()
        if not stripped.startswith("-"):
            continue
        item_text = stripped.lstrip("-").strip()
        if not item_text or item_text.lower() == "none":
            continue
        learnings.append(stripped)

    return learnings


def format_retrospective_section(
    *,
    report: TaskEfficiencyReport,
    custom_learnings: list[str] | None = None,
) -> str:
    """Format a structured Section IV Retrospective Markdown block for a task document.

    Args:
        report: Analyzed TaskEfficiencyReport instance.
        custom_learnings: Optional pre-extracted or documented actionable lessons.

    Returns:
        Formatted Markdown string for Section IV.
    """
    total_churn = report.lines_added + report.lines_deleted
    lines: list[str] = [
        "## IV. Retrospective & Efficiency Analysis",
        "",
        "### 1. Quantitative Metrics",
        f"- **User Turns / Agent Steps:** {report.user_turns} user turns / {report.planner_turns} agent steps",
        (
            f"- **Phases (Tools & Turns):** "
            f"Prep: {report.prep_tool_calls} tools ({report.prep_user_turns} user turns) | "
            f"Impl: {report.impl_tool_calls} tools ({report.impl_user_turns} user turns)"
        ),
        (
            f"- **Orientation Overhead:** "
            f"Impl Orient: {report.impl_orientation_calls} calls (before first code edit) | "
            f"Prep Orient: {report.prep_orientation_calls} calls"
        ),
        f"- **Total Tool Invocations:** {report.total_tool_calls}",
    ]

    if report.tool_frequencies and report.total_tool_calls > 0:
        top_tools: list[str] = []
        for tool, count in sorted(report.tool_frequencies.items(), key=lambda item: item[1], reverse=True)[:5]:
            pct = (count / report.total_tool_calls) * 100
            top_tools.append(f"`{tool}`: {count} ({pct:.1f}%)")
        lines.append(f"- **Top Tools:** {', '.join(top_tools)}")

    lines.append(
        f"- **Code Churn:** +{report.lines_added} / -{report.lines_deleted} lines "
        f"(Net: {'+' if report.net_lines_changed >= 0 else ''}{report.net_lines_changed}, "
        f"Total: {total_churn} across {report.modified_files_count} files)"
    )
    lines.append(
        f"- **Read-to-Write Ratio:** {report.read_to_write_ratio:.2f} | "
        f"**AST-to-View Ratio:** {report.ast_to_view_ratio:.2f} | "
        f"**Targeted Inspection Ratio:** {report.targeted_inspection_ratio:.2f}"
    )
    lines.append("")

    lines.extend(_format_hotspots_and_loops(report=report))
    lines.extend(_format_recurrences_and_learnings(report=report, custom_learnings=custom_learnings))

    return "\n".join(lines)
