"""Event-stream parser and typed intermediate metrics for transcript.jsonl logs."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from re import Pattern
from typing import Any

from tools.task_efficiency.parsers.tool_extractors import (
    AST_MCP_TOOLS,
    EDIT_TOOLS,
    VIEW_TOOLS,
    clean_arg_value,
    estimate_viewed_lines,
    extract_edit_churn,
    extract_target_file,
    is_source_or_test_file,
)

IMPLEMENT_TASK_PATTERN: Pattern[str] = re.compile(r"(?:^|[/\\])\.agents[/\\]skills[/\\]implement-task[/\\]")
SKILL_PATH_PATTERN: Pattern[str] = re.compile(r"(?:^|[/\\])\.agents[/\\]skills[/\\](?P<skill>[^/\\.]+)")
USER_IMPL_TRANSITION_PATTERN: Pattern[str] = re.compile(
    r"(?:/implement-task|\bimplement(?:iere|ation|\b)|start implementation|\bgo\b|\blos\b|\bstart\b)",
    re.IGNORECASE,
)
TASK_STATUS_IN_PROGRESS_PATTERN: Pattern[str] = re.compile(r"status:\s*in_progress", re.IGNORECASE)
GIT_COMMIT_PATTERN: Pattern[str] = re.compile(r"\bgit\s+commit\b", re.IGNORECASE)

_TRACKED_SCRIPTS: tuple[str, ...] = (
    "inspect_ast.py",
    "inspect_arcade.py",
    "refactor_symbol.py",
    "update_code_index.py",
    "update_test_index.py",
    "update_module_map.py",
)


@dataclass(kw_only=True)
class TranscriptParseMetrics:
    """Strongly-typed aggregated metrics from parsing a transcript event stream."""

    total_steps: int = 0
    user_turns: int = 0
    planner_turns: int = 0
    tool_counter: Counter[str] = field(default_factory=Counter)
    file_view_counter: Counter[str] = field(default_factory=Counter)
    skill_counter: Counter[str] = field(default_factory=Counter)
    script_counter: Counter[str] = field(default_factory=Counter)
    mcp_counter: Counter[str] = field(default_factory=Counter)
    failed_commands: int = 0
    prep_failed_commands: int = 0
    impl_failed_commands: int = 0
    prep_failed_edits: int = 0
    impl_failed_edits: int = 0
    prep_tool_calls: int = 0
    impl_tool_calls: int = 0
    prep_user_turns: int = 0
    impl_user_turns: int = 0
    prep_orientation_calls: int = 0
    impl_orientation_calls: int = 0
    models_used: list[str] = field(default_factory=list)
    detected_loops: list[str] = field(default_factory=list)
    lines_added: int = 0
    lines_deleted: int = 0
    modified_files_count: int = 0
    inspected_lines_count: int = 0
    re_edited_files_count: int = 0
    failed_edits_count: int = 0
    in_implementation: bool = False
    first_impl_edit_encountered: bool = False


@dataclass(kw_only=True)
class _StreamTracker:
    """Mutable per-stream tracking state for edit windows and repetitive view loops."""

    all_edited_files: set[str] = field(default_factory=set)
    current_window_file_edits: defaultdict[str, set[int]] = field(default_factory=lambda: defaultdict(set))
    re_edited_files: set[str] = field(default_factory=set)
    last_view_target: tuple[str, Any, Any] | None = None
    consecutive_view_count: int = 0

    def flush_edit_window(self) -> None:
        """Record any files edited in >= 2 turns within the current commit window and reset."""
        for f_path, turns in self.current_window_file_edits.items():
            if len(turns) >= 2:
                self.re_edited_files.add(f_path)
        self.current_window_file_edits.clear()


def merge_phase_metrics(
    *,
    prep: TranscriptParseMetrics,
    impl: TranscriptParseMetrics,
) -> TranscriptParseMetrics:
    """Merge preparation-phase and implementation-phase parsed metrics.

    Args:
        prep: Metrics parsed from the companion preparation transcript.
        impl: Metrics parsed from the main implementation transcript.

    Returns:
        Combined TranscriptParseMetrics across both phases.
    """
    merged_file_views = prep.file_view_counter + impl.file_view_counter
    return TranscriptParseMetrics(
        total_steps=prep.total_steps + impl.total_steps,
        user_turns=prep.user_turns + impl.user_turns,
        planner_turns=prep.planner_turns + impl.planner_turns,
        tool_counter=prep.tool_counter + impl.tool_counter,
        file_view_counter=merged_file_views,
        skill_counter=prep.skill_counter + impl.skill_counter,
        script_counter=prep.script_counter + impl.script_counter,
        mcp_counter=prep.mcp_counter + impl.mcp_counter,
        failed_commands=prep.failed_commands + impl.failed_commands,
        prep_failed_commands=prep.prep_failed_commands + impl.prep_failed_commands,
        impl_failed_commands=prep.impl_failed_commands + impl.impl_failed_commands,
        prep_failed_edits=prep.prep_failed_edits + impl.prep_failed_edits,
        impl_failed_edits=prep.impl_failed_edits + impl.impl_failed_edits,
        prep_tool_calls=prep.prep_tool_calls + impl.prep_tool_calls,
        impl_tool_calls=prep.impl_tool_calls + impl.impl_tool_calls,
        prep_user_turns=prep.prep_user_turns + impl.prep_user_turns,
        impl_user_turns=prep.impl_user_turns + impl.impl_user_turns,
        prep_orientation_calls=prep.prep_orientation_calls + impl.prep_orientation_calls,
        impl_orientation_calls=impl.impl_orientation_calls,
        models_used=prep.models_used + impl.models_used,
        detected_loops=prep.detected_loops + impl.detected_loops,
        lines_added=prep.lines_added + impl.lines_added,
        lines_deleted=prep.lines_deleted + impl.lines_deleted,
        modified_files_count=max(prep.modified_files_count, impl.modified_files_count, len(merged_file_views)),
        inspected_lines_count=prep.inspected_lines_count + impl.inspected_lines_count,
        re_edited_files_count=prep.re_edited_files_count + impl.re_edited_files_count,
        failed_edits_count=prep.failed_edits_count + impl.failed_edits_count,
        in_implementation=impl.in_implementation,
        first_impl_edit_encountered=impl.first_impl_edit_encountered,
    )


def _record_view_file(*, call_args: dict[str, Any], metrics: TranscriptParseMetrics) -> None:
    """Record view_file/read_file inspection and skill consultation metrics."""
    target_file = extract_target_file(call_args=call_args)
    if target_file:
        metrics.file_view_counter[target_file] += 1
        match = SKILL_PATH_PATTERN.search(target_file)
        if match:
            metrics.skill_counter[match.group("skill")] += 1


def _record_run_command(*, call_args: dict[str, Any], metrics: TranscriptParseMetrics) -> None:
    """Record tracked utility script executions from run_command arguments."""
    cmd_line = clean_arg_value(value=call_args.get("CommandLine", ""))
    for script_name in _TRACKED_SCRIPTS:
        if script_name in cmd_line:
            metrics.script_counter[script_name] += 1


def _record_mcp_call(*, call_name: str, call_args: dict[str, Any], metrics: TranscriptParseMetrics) -> None:
    """Record AST MCP tool invocations across call_mcp_tool, direct, and prefixed names."""
    if call_name == "call_mcp_tool":
        server_name = str(call_args.get("ServerName", "")).strip("'\"")
        tool_name = str(call_args.get("ToolName", "")).strip("'\"")
        if server_name == "ast-inspector" and tool_name:
            metrics.mcp_counter[tool_name] += 1
    elif call_name in AST_MCP_TOOLS:
        metrics.mcp_counter[call_name] += 1
    elif call_name.startswith("mcp_ast-inspector_"):
        stripped_name = call_name.removeprefix("mcp_ast-inspector_")
        if stripped_name in AST_MCP_TOOLS:
            metrics.mcp_counter[stripped_name] += 1


def _has_impl_transition_cue(*, tool_calls: list[dict[str, Any]]) -> bool:
    """Check whether any tool call signals a transition into the implementation phase."""
    for call in tool_calls:
        c_name = call.get("name", "")
        c_args = call.get("args", {})
        path_val = extract_target_file(call_args=c_args)
        clean_p = path_val.replace("\\", "/").lower()
        if IMPLEMENT_TASK_PATTERN.search(path_val) or "/implement-task" in path_val:
            return True
        if c_name in EDIT_TOOLS and ("tasks/active" in clean_p or is_source_or_test_file(path=path_val)):
            return True
        if c_name in EDIT_TOOLS:
            rep_content = str(
                c_args.get("Replacement")
                or c_args.get("ReplacementContent")
                or c_args.get("Content")
                or c_args.get("CodeContent")
                or ""
            )
            if TASK_STATUS_IN_PROGRESS_PATTERN.search(rep_content):
                return True
    return False


def _process_tool_calls(
    *,
    tool_calls: list[dict[str, Any]],
    metrics: TranscriptParseMetrics,
) -> tuple[int, int, int]:
    """Aggregate tool, view, script, and MCP counters for a step's tool calls."""
    added_prep = 0
    added_impl = 0
    added_impl_ori = 0

    for call in tool_calls:
        call_name = call.get("name", "unknown")
        call_args = call.get("args", {})
        metrics.tool_counter[call_name] += 1

        if not metrics.in_implementation:
            added_prep += 1
        else:
            added_impl += 1
            if not metrics.first_impl_edit_encountered:
                if call_name in EDIT_TOOLS and is_source_or_test_file(path=extract_target_file(call_args=call_args)):
                    metrics.first_impl_edit_encountered = True
                else:
                    added_impl_ori += 1

        if call_name in VIEW_TOOLS:
            _record_view_file(call_args=call_args, metrics=metrics)
        elif call_name == "run_command":
            _record_run_command(call_args=call_args, metrics=metrics)
        else:
            _record_mcp_call(call_name=call_name, call_args=call_args, metrics=metrics)

    return added_prep, added_impl, added_impl_ori


def _is_failed_command_step(*, step_type: str, step_status: str, entry: dict[str, Any]) -> bool:
    """Detect whether a transcript step represents a failed command or error step."""
    if step_type == "RUN_COMMAND":
        text_content = str(entry.get("content", ""))
        match = re.search(r"exited with code (\d+)", text_content)
        return bool(match and match.group(1) != "0")
    return step_type == "ERROR_MESSAGE" or step_status == "ERROR"


def _record_step_header(
    *,
    step_type: str,
    raw_text: str,
    is_prep_file: bool,
    is_failed_cmd: bool,
    metrics: TranscriptParseMetrics,
) -> None:
    """Update model selection, turn counts, and failed-command counters for a step."""
    if "Model Selection" in raw_text:
        m = re.search(r"Model Selection.*?\bto\s+(.+?)\.\s*(?:[A-Z\n<]|$)", raw_text)
        if m:
            metrics.models_used.append(m.group(1).strip())

    if step_type == "USER_INPUT":
        metrics.user_turns += 1
        if not is_prep_file and not metrics.in_implementation and USER_IMPL_TRANSITION_PATTERN.search(raw_text):
            metrics.in_implementation = True
        if metrics.in_implementation:
            metrics.impl_user_turns += 1
        else:
            metrics.prep_user_turns += 1
    elif step_type == "PLANNER_RESPONSE":
        metrics.planner_turns += 1

    if is_failed_cmd:
        metrics.failed_commands += 1
        if metrics.in_implementation:
            metrics.impl_failed_commands += 1
        else:
            metrics.prep_failed_commands += 1


def _handle_tool_effects(
    *,
    call: dict[str, Any],
    step_status: str,
    raw_text: str,
    is_failed_cmd: bool,
    metrics: TranscriptParseMetrics,
    tracker: _StreamTracker,
) -> None:
    """Process churn, view-loop, and commit-window effects for a single tool call."""
    call_name = call.get("name")
    call_args = call.get("args", {})

    if call_name in EDIT_TOOLS:
        tracker.last_view_target = None
        tracker.consecutive_view_count = 0
        target_file = extract_target_file(call_args=call_args)
        if target_file:
            tracker.all_edited_files.add(target_file)
            tracker.current_window_file_edits[target_file].add(metrics.planner_turns)
        added, deleted = extract_edit_churn(call_name=call_name, call_args=call_args)
        metrics.lines_added += added
        metrics.lines_deleted += deleted
        if step_status == "ERROR" or "Error invalid tool call" in raw_text:
            metrics.failed_edits_count += 1
            if metrics.in_implementation:
                metrics.impl_failed_edits += 1
            else:
                metrics.prep_failed_edits += 1
    elif call_name in VIEW_TOOLS:
        metrics.inspected_lines_count += estimate_viewed_lines(call_args=call_args)
        target_file = extract_target_file(call_args=call_args)
        start_l = call_args.get("StartLine")
        end_l = call_args.get("EndLine")
        current_target = (target_file, start_l, end_l)
        if current_target == tracker.last_view_target:
            tracker.consecutive_view_count += 1
            if tracker.consecutive_view_count == 3:
                fname = Path(target_file).name
                range_str = f" lines {start_l}-{end_l}" if start_l or end_l else ""
                metrics.detected_loops.append(
                    f"Repetitive file inspection loop on '{fname}'{range_str} "
                    f"(queried {tracker.consecutive_view_count}+ times consecutively without intervening edits)."
                )
        else:
            tracker.last_view_target = current_target
            tracker.consecutive_view_count = 1
    elif call_name == "run_command" and not is_failed_cmd and step_status != "ERROR":
        cmd_line = clean_arg_value(value=call_args.get("CommandLine", ""))
        if GIT_COMMIT_PATTERN.search(cmd_line):
            tracker.flush_edit_window()


def parse_transcript_lines(
    *,
    content: str,
    is_prep_file: bool = False,
    start_in_impl: bool = False,
) -> TranscriptParseMetrics:
    """Parse lines of transcript.jsonl and aggregate typed metrics.

    Args:
        content: Raw string content of transcript.jsonl.
        is_prep_file: True when parsing a dedicated companion preparation log.
        start_in_impl: Whether to start directly in the implementation phase.

    Returns:
        Aggregated TranscriptParseMetrics instance.
    """
    metrics = TranscriptParseMetrics(in_implementation=start_in_impl)
    tracker = _StreamTracker()

    for line in content.splitlines():
        line_str = line.strip()
        if not line_str:
            continue
        try:
            entry = json.loads(line_str)
        except json.JSONDecodeError:
            continue

        metrics.total_steps += 1
        step_type = entry.get("type", "")
        step_status = entry.get("status", "")
        raw_text = str(entry.get("content") or "")
        is_failed_cmd = _is_failed_command_step(step_type=step_type, step_status=step_status, entry=entry)

        _record_step_header(
            step_type=step_type,
            raw_text=raw_text,
            is_prep_file=is_prep_file,
            is_failed_cmd=is_failed_cmd,
            metrics=metrics,
        )

        tool_calls = entry.get("tool_calls", [])
        if not is_prep_file and not metrics.in_implementation and _has_impl_transition_cue(tool_calls=tool_calls):
            metrics.in_implementation = True

        for call in tool_calls:
            _handle_tool_effects(
                call=call,
                step_status=step_status,
                raw_text=raw_text,
                is_failed_cmd=is_failed_cmd,
                metrics=metrics,
                tracker=tracker,
            )

        added_prep, added_impl, added_impl_ori = _process_tool_calls(tool_calls=tool_calls, metrics=metrics)
        metrics.prep_tool_calls += added_prep
        metrics.impl_tool_calls += added_impl
        metrics.impl_orientation_calls += added_impl_ori
        if not metrics.in_implementation:
            metrics.prep_orientation_calls += added_prep

    tracker.flush_edit_window()
    metrics.modified_files_count = len(tracker.all_edited_files)
    metrics.re_edited_files_count = len(tracker.re_edited_files)
    return metrics
