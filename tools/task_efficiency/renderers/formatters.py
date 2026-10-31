"""Formatting utilities for task efficiency and audit reports in Markdown, CLI and JSON."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from tools.task_efficiency.models import TaskEfficiencyReport


def _format_token_efficiency_section(*, rep: TaskEfficiencyReport) -> list[str]:
    """Format token efficiency, skills, and ratios section for markdown report.

    Args:
        rep: TaskEfficiencyReport instance.

    Returns:
        List of formatted markdown lines.
    """
    lines: list[str] = ["### Token Efficiency & Tooling Adoption"]
    if rep.skill_consultations:
        lines.append("  - **Skill Consultations:**")
        for skill, cnt in sorted(rep.skill_consultations.items(), key=lambda item: item[1], reverse=True):
            lines.append(f"    - `{skill}`: {cnt} lookups")
    else:
        lines.append("  - **Skill Consultations:** None")

    if rep.efficiency_script_invocations:
        lines.append("  - **Efficiency Script Invocations:**")
        sorted_scripts = sorted(rep.efficiency_script_invocations.items(), key=lambda item: item[1], reverse=True)
        for script, cnt in sorted_scripts:
            lines.append(f"    - `{script}`: {cnt} runs")
    else:
        lines.append("  - **Efficiency Script Invocations:** None")

    if rep.mcp_tool_calls:
        lines.append("  - **MCP Server Calls (ast-inspector):**")
        sorted_mcp = sorted(rep.mcp_tool_calls.items(), key=lambda item: item[1], reverse=True)
        for tool, cnt in sorted_mcp:
            lines.append(f"    - `{tool}`: {cnt} calls")
    else:
        lines.append("  - **MCP Server Calls (ast-inspector):** None")

    lines.append(f"  - **AST-to-View Ratio:** {rep.ast_to_view_ratio:.2f}")
    lines.append(f"  - **Targeted Inspection Ratio:** {rep.targeted_inspection_ratio:.2f}")
    lines.append("")
    return lines


def _format_churn_and_precision_section(*, rep: TaskEfficiencyReport) -> list[str]:
    """Format code churn, precision, and context ratios section.

    Args:
        rep: TaskEfficiencyReport instance.

    Returns:
        List of formatted markdown lines.
    """
    total_churn = rep.lines_added + rep.lines_deleted
    lines: list[str] = [
        "### Code Churn & Precision",
        f"  - **Modified Files:** {rep.modified_files_count} distinct files",
        (
            f"  - **Line Churn:** +{rep.lines_added} / -{rep.lines_deleted} "
            f"(Net: {'+' if rep.net_lines_changed >= 0 else ''}{rep.net_lines_changed}, Total Churn: {total_churn})"
        ),
        (
            f"  - **Inspected Lines (Estimate):** {rep.inspected_lines_count} lines read via view_file"
        ),
        (
            f"  - **Read-to-Write Ratio:** {rep.read_to_write_ratio:.1f}:1 "
            f"({rep.inspected_lines_count} read / {total_churn} churn)"
        ),
        (
            f"  - **Effort-to-Churn Ratio:** {rep.effort_to_churn_ratio:.1f} tools / 100 churn lines"
        ),
        (
            f"  - **File Re-Edit Thrashing:** {rep.re_edited_files_count} files edited across >= 2 separate turns"
        ),
        (
            f"  - **Failed Edits:** {rep.failed_edits_count} failed modification calls"
        ),
        "",
    ]
    if rep.codebase_size:
        cs = rep.codebase_size
        lines.append("### Codebase Size Snapshot")
        lines.append(
            f"  - **src/:** {cs.get('src_files', 0)} modules, {cs.get('src_lines', 0)} LOC "
            f"(Ø {cs.get('src_avg_lines_per_module', 0.0)} lines/module)"
        )
        lines.append(
            f"  - **tests/functional/:** {cs.get('test_files', 0)} modules, {cs.get('test_lines', 0)} LOC "
            f"(Ø {cs.get('test_avg_lines_per_module', 0.0)} lines/module)"
        )
        lines.append(
            f"  - **Total Code Lines:** {cs.get('total_code_lines', 0)} LOC "
            f"(Test/Code Ratio: {cs.get('test_to_code_ratio', 0.0)})"
        )
        lines.append("")

    return lines


def format_single_task_markdown(*, rep: TaskEfficiencyReport) -> list[str]:
    """Format a single task efficiency report into Markdown lines.

    Args:
        rep: TaskEfficiencyReport instance.

    Returns:
        List of formatted lines.
    """
    lines: list[str] = [
        f"## {rep.task_id}",
        f"- **Total Steps / Turns:** {rep.total_steps} (User: {rep.user_turns}, Agent: {rep.planner_turns})",
        (
            f"- **Phases (Steps & Tools):** "
            f"Prep: {rep.prep_tool_calls} tools ({rep.prep_user_turns} user turns) | "
            f"Impl: {rep.impl_tool_calls} tools ({rep.impl_user_turns} user turns)"
        ),
        f"- **Total Tool Calls:** {rep.total_tool_calls}",
        (
            f"- **Orientation Overhead:** "
            f"Impl Orient: {rep.impl_orientation_calls} calls (before first code edit) | "
            f"Prep Orient: {rep.prep_orientation_calls} calls"
        ),
        (
            f"- **Failed Commands:** Total {rep.failed_commands_count} "
            f"(Prep: {rep.prep_failed_commands_count}, Impl: {rep.impl_failed_commands_count})"
        ),
        (
            f"- **Failed Edits:** Total {rep.failed_edits_count} "
            f"(Prep: {rep.prep_failed_edits_count}, Impl: {rep.impl_failed_edits_count})"
        ),
    ]
    if rep.has_separate_prep_log:
        lines.append("- **Log Lineage:** Combined multi-archive logs (separate preparation log included)")
    if rep.models_used:
        lines.append(f"- **AI Model Selection:** {', '.join(rep.models_used)}")
    lines.append("")

    lines.append("### Tool Distribution")
    for tool, freq in sorted(rep.tool_frequencies.items(), key=lambda item: item[1], reverse=True):
        pct = (freq / rep.total_tool_calls * 100) if rep.total_tool_calls > 0 else 0
        lines.append(f"  - `{tool}`: {freq} ({pct:.1f}%)")
    lines.append("")

    lines.extend(_format_churn_and_precision_section(rep=rep))

    if rep.top_inspected_files:
        lines.append("### Top Inspected Files")
        for stat in rep.top_inspected_files[:5]:
            name = Path(stat.file_path).name
            lines.append(f"  - `{name}`: {stat.inspection_count} views (`{stat.file_path}`)")
        lines.append("")

    lines.append("### Codebase & Test Index Utilization")
    lines.append(f"  - `module_map.md`: {rep.module_map_inspections} inspections")
    lines.append(f"  - `code_index.json`: {rep.code_index_inspections} inspections")
    lines.append(f"  - `test_index.json`: {rep.test_index_inspections} inspections")
    lines.append("")

    lines.extend(_format_token_efficiency_section(rep=rep))

    if rep.inspection_loops:
        lines.append("### Friction & Inspection Loops")
        for loop_msg in rep.inspection_loops:
            lines.append(f"  - [WARNING] {loop_msg}")
        lines.append("")

    if rep.recommendations:
        lines.append("### Recommendations & Heuristics")
        for rec in rep.recommendations:
            lines.append(f"  - [RECOMMENDATION] {rec}")
        lines.append("")
    else:
        lines.append("### Recommendations")
        lines.append("  - [OK] No critical friction patterns detected.")
        lines.append("")

    lines.append("---")
    lines.append("")
    return lines


def format_report_markdown(*, reports: list[TaskEfficiencyReport]) -> str:
    """Format multiple reports into readable Markdown.

    Args:
        reports: List of TaskEfficiencyReport instances.

    Returns:
        Formatted Markdown text.
    """
    lines: list[str] = [
        "# Task Execution Efficiency & Audit Report",
        "",
        f"Analyzed Tasks: **{len(reports)}**",
        "",
    ]

    for rep in reports:
        lines.extend(format_single_task_markdown(rep=rep))

    return "\n".join(lines)


def format_report_json(*, reports: list[TaskEfficiencyReport]) -> str:
    """Format reports into clean JSON string.

    Args:
        reports: List of TaskEfficiencyReport instances.

    Returns:
        Indented JSON string representation.
    """
    raw_data = [asdict(r) for r in reports]
    return json.dumps(raw_data, indent=2)
