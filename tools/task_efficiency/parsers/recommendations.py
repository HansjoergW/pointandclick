"""Heuristic recommendation generator for task efficiency reports."""

from __future__ import annotations

from collections import Counter
from collections.abc import Set as AbstractSet
from pathlib import Path

from tools.task_efficiency.models import FileInspectionStat

INDEX_CONSULTING_MCP_TOOLS: frozenset[str] = frozenset(
    {
        "ast_find_symbol",
        "ast_find_tests",
        "ast_get_map",
        "ast_get_modules",
    }
)


def _count_index_consultations(
    *,
    code_index_inspections: int,
    test_index_inspections: int,
    module_map_inspections: int,
    mcp_tool_calls: dict[str, int] | None,
) -> int:
    """Count total architectural index consultations across file reads and MCP tools."""
    mcp_index_consultations = (
        sum(mcp_tool_calls.get(tool_name, 0) for tool_name in INDEX_CONSULTING_MCP_TOOLS)
        if mcp_tool_calls is not None
        else 0
    )
    return code_index_inspections + test_index_inspections + module_map_inspections + mcp_index_consultations


def _append_direct_index_and_hotspot_recs(
    *,
    recs: list[str],
    code_index_inspections: int,
    test_index_inspections: int,
    top_files: list[FileInspectionStat],
) -> None:
    """Append warnings for raw index file reads and high-frequency file inspection hotspots."""
    if code_index_inspections > 0:
        recs.append(
            f"Direct file reading on 'code_index.json' detected ({code_index_inspections}x). "
            "Use 'inspect_ast.py find <symbol>' or MCP 'ast_find_symbol' instead of reading raw index JSON files."
        )
    if test_index_inspections > 0:
        recs.append(
            f"Direct file reading on 'test_index.json' detected ({test_index_inspections}x). "
            "Use 'inspect_ast.py tests <target>' or MCP 'ast_find_tests' instead of reading raw index JSON files."
        )
    for stat in top_files:
        if stat.inspection_count >= 4:
            file_name = Path(stat.file_path).name
            recs.append(
                f"Frequent file inspection ({stat.inspection_count}x on '{file_name}'). "
                "Consider decomposing this module, caching symbol references, or creating a specialized index."
            )


def generate_recommendations(
    *,
    tool_counter: Counter[str],
    edit_tools: AbstractSet[str],
    view_tools: AbstractSet[str],
    top_files: list[FileInspectionStat],
    failed_commands: int,
    orientation_calls: int,
    code_index_inspections: int = 0,
    test_index_inspections: int = 0,
    module_map_inspections: int = 0,
    mcp_tool_calls: dict[str, int] | None = None,
    read_to_write_ratio: float = 0.0,
    re_edited_files_count: int = 0,
    failed_edits_count: int = 0,
) -> list[str]:
    """Produce actionable recommendations from observed efficiency thresholds.

    Args:
        tool_counter: Counter of executed tool calls.
        edit_tools: Tool names classified as code/file edit operations.
        view_tools: Tool names classified as file read/view operations.
        top_files: List of highest inspected files.
        failed_commands: Number of non-zero command exits.
        orientation_calls: Exploratory tool calls prior to code modification.
        code_index_inspections: Number of times code_index.json was inspected directly.
        test_index_inspections: Number of times test_index.json was inspected directly.
        module_map_inspections: Number of times module_map.md was inspected.
        mcp_tool_calls: Mapping of MCP tool names to invocation counts.
        read_to_write_ratio: Ratio of read lines to churned lines.
        re_edited_files_count: Files re-edited across >= 2 separate turns.
        failed_edits_count: Count of failed edit tool executions.

    Returns:
        List of recommendation strings.
    """
    recs: list[str] = []
    index_consultations = _count_index_consultations(
        code_index_inspections=code_index_inspections,
        test_index_inspections=test_index_inspections,
        module_map_inspections=module_map_inspections,
        mcp_tool_calls=mcp_tool_calls,
    )
    _append_direct_index_and_hotspot_recs(
        recs=recs,
        code_index_inspections=code_index_inspections,
        test_index_inspections=test_index_inspections,
        top_files=top_files,
    )

    if orientation_calls > 12:
        recs.append(
            f"High orientation overhead ({orientation_calls} exploration calls before first file edit). "
            "Consider initializing session with targeted skills or providing domain/module indexes."
        )
        if index_consultations == 0:
            recs.append(
                "High orientation overhead without index consultation. "
                "Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly."
            )

    if failed_commands >= 3:
        recs.append(
            f"Multiple failed commands detected ({failed_commands} failures). "
            "Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation."
        )

    if read_to_write_ratio > 25.0:
        recs.append(
            f"High Read-to-Write Ratio ({read_to_write_ratio:.1f}:1). "
            "Large amounts of context were read relative to small code changes. "
            "Consider AST-first inspection ('inspect-ast' or native MCP tools) to read only targeted symbols."
        )

    if re_edited_files_count >= 3:
        recs.append(
            f"Frequent file re-editing detected ({re_edited_files_count} files edited across separate turns). "
            "Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan."
        )

    if failed_edits_count >= 2:
        recs.append(
            f"Multiple failed code edit attempts detected ({failed_edits_count} failed edits). "
            "Verify line ranges and exact string content before executing edit_file / replace_file_content."
        )

    total_edits = sum(tool_counter.get(t, 0) for t in edit_tools)
    total_calls = sum(tool_counter.values())
    total_views = sum(tool_counter.get(v, 0) for v in view_tools)

    if total_views >= 8 and index_consultations == 0:
        recs.append(
            f"Extensive file inspections ({total_views} file read calls) without consulting architectural indexes. "
            "Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently."
        )

    if total_calls > 0 and (total_edits / total_calls > 0.4) and failed_commands == 0 and orientation_calls <= 4:
        recs.append(
            "Direct, scaffold-heavy execution profile with low friction. "
            "Task is a good candidate for lighter/faster models (e.g. Flash)."
        )

    return recs
