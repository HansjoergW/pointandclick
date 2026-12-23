"""Parser and transcript analyzer facade for conversation transcript.jsonl files."""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

from tools.task_efficiency.models import FileInspectionStat, TaskEfficiencyReport
from tools.task_efficiency.parsers.event_stream import (
    AST_MCP_TOOLS,
    EDIT_TOOLS,
    VIEW_TOOLS,
    merge_phase_metrics,
    parse_transcript_lines,
)
from tools.task_efficiency.parsers.recommendations import generate_recommendations
from tools.task_efficiency.parsers.telemetry import compute_phase_telemetry
from tools.task_efficiency.parsers.tool_extractors import (
    clean_arg_value,
    extract_target_file,
    is_source_or_test_file,
)

__all__ = [
    "TranscriptAnalyzer",
    "clean_arg_value",
    "extract_target_file",
    "is_source_or_test_file",
]


class TranscriptAnalyzer:
    """Analyzes conversation transcripts from archived zip logs."""

    EDIT_TOOLS = EDIT_TOOLS
    VIEW_TOOLS = VIEW_TOOLS
    AST_MCP_TOOLS = AST_MCP_TOOLS

    def __init__(
        self,
        *,
        archive_path: Path,
        preparation_archive_path: Path | None = None,
    ) -> None:
        """Initialize analyzer with archive path and optional preparation archive path.

        Args:
            archive_path: Path to the main task log zip file.
            preparation_archive_path: Optional path to a separate preparation log zip file.
        """
        self.archive_path = archive_path
        self.preparation_archive_path = preparation_archive_path
        self.task_id = self._extract_task_id(path=archive_path)

    @staticmethod
    def _extract_task_id(*, path: Path) -> str:
        """Extract task ID prefix (e.g. TASK-114) from file path or stem.

        Args:
            path: Path to zip archive or task file.

        Returns:
            Extracted task identifier string.
        """
        match = re.search(r"(TASK-\d+)", path.name)
        if match:
            return match.group(1)
        return path.stem

    @staticmethod
    def _read_transcript_from_zip(*, zip_path: Path) -> str | None:
        """Read and decode transcript.jsonl from a zip archive.

        Args:
            zip_path: Path to zip archive.

        Returns:
            Decoded string content or None.
        """
        if not zip_path.exists():
            return None
        try:
            with zipfile.ZipFile(zip_path, mode="r") as zf:
                names = zf.namelist()
                full_candidates = [name for name in names if name.endswith("transcript_full.jsonl")]
                if full_candidates:
                    return zf.read(full_candidates[0]).decode("utf-8", errors="replace")
                candidate_names = [name for name in names if name.endswith("transcript.jsonl")]
                if not candidate_names:
                    return None
                return zf.read(candidate_names[0]).decode("utf-8", errors="replace")
        except (zipfile.BadZipFile, OSError):
            return None

    def analyze(self) -> TaskEfficiencyReport | None:
        """Parse transcript.jsonl from archive(s) and compute efficiency metrics.

        Returns:
            TaskEfficiencyReport if main transcript exists and is valid, None otherwise.
        """
        main_content = self._read_transcript_from_zip(zip_path=self.archive_path)
        if main_content is None:
            return None

        prep_content: str | None = None
        if self.preparation_archive_path:
            prep_content = self._read_transcript_from_zip(zip_path=self.preparation_archive_path)

        return self._compute_report(main_content=main_content, prep_content=prep_content)

    def _compute_report(
        self,
        *,
        main_content: str,
        prep_content: str | None = None,
    ) -> TaskEfficiencyReport:
        """Process lines of transcript(s) and calculate combined metrics across phases.

        Args:
            main_content: Raw string content of main transcript.jsonl.
            prep_content: Optional raw string content of separate preparation transcript.jsonl.

        Returns:
            Populated TaskEfficiencyReport.
        """
        has_separate_prep_log = prep_content is not None

        if prep_content is not None:
            prep_metrics = parse_transcript_lines(content=prep_content, is_prep_file=True, start_in_impl=False)
            impl_metrics = parse_transcript_lines(content=main_content, is_prep_file=False, start_in_impl=True)
            metrics = merge_phase_metrics(prep=prep_metrics, impl=impl_metrics)
        else:
            metrics = parse_transcript_lines(content=main_content, is_prep_file=False, start_in_impl=False)

        top_files = [
            FileInspectionStat(file_path=path, inspection_count=cnt)
            for path, cnt in metrics.file_view_counter.most_common(10)
        ]
        total_tools = sum(metrics.tool_counter.values())
        unique_models = list(dict.fromkeys(metrics.models_used))

        code_index_inspections = sum(
            cnt for path, cnt in metrics.file_view_counter.items() if path.endswith("code_index.json")
        )
        test_index_inspections = sum(
            cnt for path, cnt in metrics.file_view_counter.items() if path.endswith("test_index.json")
        )
        module_map_inspections = sum(
            cnt for path, cnt in metrics.file_view_counter.items() if path.endswith("module_map.md")
        ) + metrics.mcp_counter.get("ast_get_map", 0)

        total_view_calls = sum(metrics.tool_counter.get(v, 0) for v in self.VIEW_TOOLS)
        cli_ast_inspections = metrics.script_counter.get("inspect_ast.py", 0)
        mcp_ast_inspections = sum(metrics.mcp_counter.values())
        ast_inspections = cli_ast_inspections + mcp_ast_inspections

        if total_view_calls > 0:
            ast_to_view_ratio = round(ast_inspections / total_view_calls, 2)
            targeted_ratio = round(
                (ast_inspections + code_index_inspections + test_index_inspections + module_map_inspections)
                / total_view_calls,
                2,
            )
        else:
            ast_to_view_ratio = 0.0
            targeted_ratio = 0.0

        total_churn = metrics.lines_added + metrics.lines_deleted
        net_lines = metrics.lines_added - metrics.lines_deleted
        read_to_write_ratio = round(metrics.inspected_lines_count / total_churn, 1) if total_churn > 0 else 0.0
        effort_to_churn_ratio = round((total_tools / total_churn) * 100, 1) if total_churn > 0 else 0.0

        recommendations = generate_recommendations(
            tool_counter=metrics.tool_counter,
            edit_tools=self.EDIT_TOOLS,
            view_tools=self.VIEW_TOOLS,
            top_files=top_files,
            failed_commands=metrics.failed_commands,
            orientation_calls=metrics.impl_orientation_calls,
            code_index_inspections=code_index_inspections,
            test_index_inspections=test_index_inspections,
            module_map_inspections=module_map_inspections,
            mcp_tool_calls=dict(metrics.mcp_counter),
            read_to_write_ratio=read_to_write_ratio,
            re_edited_files_count=metrics.re_edited_files_count,
            failed_edits_count=metrics.failed_edits_count,
        )

        telemetry = compute_phase_telemetry(
            main_content=main_content,
            prep_content=prep_content,
            lines_added=metrics.lines_added,
            lines_deleted=metrics.lines_deleted,
        )

        return TaskEfficiencyReport(
            task_id=self.task_id,
            total_steps=metrics.total_steps,
            user_turns=metrics.user_turns,
            planner_turns=metrics.planner_turns,
            total_tool_calls=total_tools,
            tool_frequencies=dict(metrics.tool_counter),
            top_inspected_files=top_files,
            failed_commands_count=metrics.failed_commands,
            orientation_tool_calls_before_first_edit=metrics.impl_orientation_calls,
            prep_tool_calls=metrics.prep_tool_calls,
            impl_tool_calls=metrics.impl_tool_calls,
            prep_user_turns=metrics.prep_user_turns,
            impl_user_turns=metrics.impl_user_turns,
            prep_orientation_calls=metrics.prep_orientation_calls,
            impl_orientation_calls=metrics.impl_orientation_calls,
            prep_failed_commands_count=metrics.prep_failed_commands,
            impl_failed_commands_count=metrics.impl_failed_commands,
            prep_failed_edits_count=metrics.prep_failed_edits,
            impl_failed_edits_count=metrics.impl_failed_edits,
            has_separate_prep_log=has_separate_prep_log,
            code_index_inspections=code_index_inspections,
            test_index_inspections=test_index_inspections,
            module_map_inspections=module_map_inspections,
            skill_consultations=dict(metrics.skill_counter),
            efficiency_script_invocations=dict(metrics.script_counter),
            mcp_tool_calls=dict(metrics.mcp_counter),
            ast_inspection_count=ast_inspections,
            ast_to_view_ratio=ast_to_view_ratio,
            targeted_inspection_ratio=targeted_ratio,
            models_used=unique_models,
            recommendations=recommendations,
            inspection_loops=metrics.detected_loops,
            lines_added=metrics.lines_added,
            lines_deleted=metrics.lines_deleted,
            net_lines_changed=net_lines,
            modified_files_count=metrics.modified_files_count,
            inspected_lines_count=metrics.inspected_lines_count,
            read_to_write_ratio=read_to_write_ratio,
            effort_to_churn_ratio=effort_to_churn_ratio,
            re_edited_files_count=metrics.re_edited_files_count,
            failed_edits_count=metrics.failed_edits_count,
            prep_active_duration_s=telemetry.prep_active_duration_s,
            impl_active_duration_s=telemetry.impl_active_duration_s,
            prep_input_tokens=telemetry.prep_input_tokens,
            prep_output_tokens=telemetry.prep_output_tokens,
            prep_cache_read_tokens=telemetry.prep_cache_read_tokens,
            impl_input_tokens=telemetry.impl_input_tokens,
            impl_output_tokens=telemetry.impl_output_tokens,
            impl_cache_read_tokens=telemetry.impl_cache_read_tokens,
            impl_tokens_per_100_churn=telemetry.impl_tokens_per_100_churn,
            total_tokens_per_100_churn=telemetry.total_tokens_per_100_churn,
            shared_session_overlap_steps=telemetry.shared_session_overlap_steps,
        )
