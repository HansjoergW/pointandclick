"""Unified transcript parser for conversation logs (v1 legacy and v2 Antigravity schemas)."""

from __future__ import annotations

import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from re import Pattern
from typing import Any, ClassVar

from tools.task_efficiency.models import FileInspectionStat, TaskEfficiencyReport
from tools.task_efficiency.parsers.common import (
    AST_MCP_TOOLS,
    EDIT_TOOLS,
    GIT_COMMIT_PATTERN,
    TASK_STATUS_IN_PROGRESS_PATTERN,
    USER_IMPL_TRANSITION_PATTERN,
    VIEW_TOOLS,
    clean_arg_value,
    estimate_viewed_lines,
    extract_edit_churn,
    extract_target_file,
    is_source_or_test_file,
)


class TranscriptAnalyzer:
    """Analyzes conversation transcripts from archived zip logs."""

    SKILL_PATH_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?:^|[/\\])\.agents[/\\]skills[/\\](?P<skill>[^/\\.]+)")

    def __init__(
        self,
        *,
        archive_path: Path,
        preparation_archive_path: Path | None = None,
    ) -> None:
        """Initialize analyzer with archive path and optional preparation archive path."""
        self.archive_path = archive_path
        self.preparation_archive_path = preparation_archive_path
        self.task_id = self._extract_task_id(path=archive_path)

    @staticmethod
    def _extract_task_id(*, path: Path) -> str:
        """Extract task ID prefix (e.g. TASK-114) from file path or stem."""
        match = re.search(r"(TASK-\d+)", path.name)
        if match:
            return match.group(1)
        return path.stem

    @staticmethod
    def _read_transcript_from_zip(*, zip_path: Path) -> str | None:
        """Read and decode transcript.jsonl from a zip archive."""
        if not zip_path.exists():
            return None
        try:
            with zipfile.ZipFile(zip_path, mode="r") as zf:
                candidate_names = [name for name in zf.namelist() if name.endswith("transcript.jsonl")]
                if not candidate_names:
                    return None
                transcript_name = candidate_names[0]
                return zf.read(transcript_name).decode("utf-8", errors="replace")
        except (zipfile.BadZipFile, OSError):
            return None

    def analyze(self) -> TaskEfficiencyReport | None:
        """Parse transcript.jsonl from archive(s) and compute efficiency metrics."""
        main_content = self._read_transcript_from_zip(zip_path=self.archive_path)
        if main_content is None:
            return None

        prep_content: str | None = None
        if self.preparation_archive_path:
            prep_content = self._read_transcript_from_zip(zip_path=self.preparation_archive_path)

        return self._compute_report(main_content=main_content, prep_content=prep_content)

    def _record_view_file(
        self,
        *,
        call_args: dict[str, Any],
        file_view_counter: Counter[str],
        skill_counter: Counter[str],
    ) -> None:
        """Record view_file/read_file metrics."""
        target_file = extract_target_file(call_args=call_args)
        if target_file:
            file_view_counter[target_file] += 1
            match = self.SKILL_PATH_PATTERN.search(target_file)
            if match:
                skill_counter[match.group("skill")] += 1

    @staticmethod
    def _record_run_command(
        *,
        call_args: dict[str, Any],
        script_counter: Counter[str],
    ) -> None:
        """Record script executions from run_command."""
        cmd_line = clean_arg_value(value=call_args.get("CommandLine", ""))
        for script_name in (
            "inspect_ast.py",
            "inspect_arcade.py",
            "refactor_symbol.py",
            "update_code_index.py",
            "update_test_index.py",
            "update_module_map.py",
        ):
            if script_name in cmd_line:
                script_counter[script_name] += 1

    def _process_tool_calls(
        self,
        *,
        tool_calls: list[dict[str, Any]],
        tool_counter: Counter[str],
        file_view_counter: Counter[str],
        skill_counter: Counter[str],
        script_counter: Counter[str],
        mcp_counter: Counter[str],
        in_implementation_phase: bool,
        first_impl_edit_encountered: bool,
    ) -> tuple[bool, int, int, int]:
        """Aggregate counters for a list of tool calls in a planner step."""
        added_prep = 0
        added_impl = 0
        added_impl_ori = 0

        for call in tool_calls:
            call_name = call.get("name", "unknown")
            call_args = call.get("args", {})
            tool_counter[call_name] += 1

            if not in_implementation_phase:
                added_prep += 1
            else:
                added_impl += 1
                if not first_impl_edit_encountered:
                    if call_name in EDIT_TOOLS:
                        target_f = extract_target_file(call_args=call_args)
                        if is_source_or_test_file(path=target_f):
                            first_impl_edit_encountered = True
                        else:
                            added_impl_ori += 1
                    else:
                        added_impl_ori += 1

            if call_name in VIEW_TOOLS:
                self._record_view_file(
                    call_args=call_args,
                    file_view_counter=file_view_counter,
                    skill_counter=skill_counter,
                )
            elif call_name == "run_command":
                self._record_run_command(
                    call_args=call_args,
                    script_counter=script_counter,
                )
            elif call_name == "call_mcp_tool":
                server_name = str(call_args.get("ServerName", "")).strip('\'"')
                tool_name = str(call_args.get("ToolName", "")).strip('\'"')
                if server_name == "ast-inspector" and tool_name:
                    mcp_counter[tool_name] += 1
            elif call_name in AST_MCP_TOOLS:
                mcp_counter[call_name] += 1

        return first_impl_edit_encountered, added_prep, added_impl, added_impl_ori

    def _parse_transcript_lines(
        self,
        *,
        content: str,
        initial_in_implementation: bool = False,
    ) -> tuple[
        int,
        int,
        int,
        Counter[str],
        Counter[str],
        Counter[str],
        Counter[str],
        Counter[str],
        int,
        int,
        int,
        int,
        int,
        int,
        int,
        int,
        int,
        int,
        list[str],
        list[str],
        int,
        int,
        int,
        int,
        int,
        int,
        bool,
        bool,
    ]:
        """Parse lines of transcript.jsonl and aggregate counts and logs."""
        total_steps = 0
        user_turns = 0
        planner_turns = 0
        prep_user_turns = 0
        impl_user_turns = 0
        tool_counter: Counter[str] = Counter()
        file_view_counter: Counter[str] = Counter()
        skill_counter: Counter[str] = Counter()
        script_counter: Counter[str] = Counter()
        mcp_counter: Counter[str] = Counter()
        failed_commands = 0
        prep_failed_commands = 0
        impl_failed_commands = 0
        prep_failed_edits = 0
        impl_failed_edits = 0
        prep_tool_calls = 0
        impl_tool_calls = 0
        prep_orientation_calls = 0
        impl_orientation_calls = 0
        in_implementation = initial_in_implementation
        first_impl_edit_encountered = False
        models_used: list[str] = []
        detected_loops: list[str] = []

        total_lines_added = 0
        total_lines_deleted = 0
        total_inspected_lines = 0
        failed_edits_count = 0
        all_edited_files: set[str] = set()
        current_window_file_edits: defaultdict[str, set[int]] = defaultdict(set)
        re_edited_files_set: set[str] = set()

        last_view_target: tuple[str, Any, Any] | None = None
        consecutive_view_count = 0

        for line in content.splitlines():
            line_str = line.strip()
            if not line_str:
                continue

            try:
                entry = json.loads(line_str)
            except json.JSONDecodeError:
                continue

            total_steps += 1
            step_type = entry.get("type", "")
            step_status = entry.get("status", "")

            raw_text = str(entry.get("content") or "")
            if "Model Selection" in raw_text:
                m = re.search(r"Model Selection.*?\bto\s+(.+?)\.\s*(?:[A-Z\n<]|$)", raw_text)
                if m:
                    models_used.append(m.group(1).strip())

            if step_type == "USER_INPUT":
                user_turns += 1
                if not in_implementation and USER_IMPL_TRANSITION_PATTERN.search(raw_text):
                    in_implementation = True

                if in_implementation:
                    impl_user_turns += 1
                else:
                    prep_user_turns += 1

            elif step_type == "PLANNER_RESPONSE":
                planner_turns += 1

                thinking_text = str(entry.get("thinking") or "")
                if (
                    not in_implementation
                    and not first_impl_edit_encountered
                    and TASK_STATUS_IN_PROGRESS_PATTERN.search(thinking_text)
                ):
                    in_implementation = True

                raw_calls = entry.get("tool_calls", [])
                tools_in_step: list[dict[str, Any]] = []

                if isinstance(raw_calls, list):
                    for call in raw_calls:
                        if isinstance(call, dict):
                            call_name = call.get("name", "unknown")
                            call_args = call.get("args", {})
                            tools_in_step.append({"name": call_name, "args": call_args})

                            if call_name in EDIT_TOOLS:
                                target_file = extract_target_file(call_args=call_args)
                                if target_file:
                                    all_edited_files.add(target_file)
                                    current_window_file_edits[target_file].add(user_turns)
                                    if len(current_window_file_edits[target_file]) >= 2:
                                        re_edited_files_set.add(target_file)

                                added, deleted = extract_edit_churn(call_name=call_name, call_args=call_args)
                                total_lines_added += added
                                total_lines_deleted += deleted

                            elif call_name in VIEW_TOOLS:
                                target_file = extract_target_file(call_args=call_args)
                                start_l = call_args.get("StartLine")
                                end_l = call_args.get("EndLine")
                                total_inspected_lines += estimate_viewed_lines(call_args=call_args)

                                current_target = (target_file, start_l, end_l)
                                if current_target == last_view_target:
                                    consecutive_view_count += 1
                                    if consecutive_view_count == 2:
                                        detected_loops.append(
                                            f"Identical consecutive inspections on '{target_file}' (lines {start_l}-{end_l})"
                                        )
                                else:
                                    last_view_target = current_target
                                    consecutive_view_count = 1

                            elif call_name == "run_command":
                                cmd = clean_arg_value(value=call_args.get("CommandLine", ""))
                                if not in_implementation and GIT_COMMIT_PATTERN.search(cmd):
                                    in_implementation = True

                (
                    first_impl_edit_encountered,
                    added_prep,
                    added_impl,
                    added_impl_ori,
                ) = self._process_tool_calls(
                    tool_calls=tools_in_step,
                    tool_counter=tool_counter,
                    file_view_counter=file_view_counter,
                    skill_counter=skill_counter,
                    script_counter=script_counter,
                    mcp_counter=mcp_counter,
                    in_implementation_phase=in_implementation,
                    first_impl_edit_encountered=first_impl_edit_encountered,
                )

                prep_tool_calls += added_prep
                impl_tool_calls += added_impl
                impl_orientation_calls += added_impl_ori

                if not in_implementation:
                    prep_orientation_calls += added_prep

            if step_status == "ERROR":
                err_content = str(entry.get("content") or "")
                if "run_command" in err_content or step_type == "TOOL_EXECUTION":
                    failed_commands += 1
                    if in_implementation:
                        impl_failed_commands += 1
                    else:
                        prep_failed_commands += 1

                if any(tool in err_content for tool in EDIT_TOOLS) or "TargetContent" in err_content:
                    failed_edits_count += 1
                    if in_implementation:
                        impl_failed_edits += 1
                    else:
                        prep_failed_edits += 1

        distinct_models = list(dict.fromkeys(models_used))

        return (
            total_steps,
            user_turns,
            planner_turns,
            tool_counter,
            file_view_counter,
            skill_counter,
            script_counter,
            mcp_counter,
            failed_commands,
            prep_tool_calls,
            impl_tool_calls,
            prep_user_turns,
            impl_user_turns,
            prep_orientation_calls,
            impl_orientation_calls,
            prep_failed_commands,
            impl_failed_commands,
            prep_failed_edits,
            impl_failed_edits,
            distinct_models,
            detected_loops,
            total_lines_added,
            total_lines_deleted,
            len(all_edited_files),
            total_inspected_lines,
            len(re_edited_files_set),
            failed_edits_count,
            in_implementation,
            first_impl_edit_encountered,
        )

    def _compute_report(
        self,
        *,
        main_content: str,
        prep_content: str | None,
    ) -> TaskEfficiencyReport:
        """Compute comprehensive TaskEfficiencyReport combining preparation and main logs."""
        has_separate_prep_log = prep_content is not None

        prep_p_calls = 0
        prep_u_turns = 0
        prep_ori_calls = 0
        prep_fail_cmd = 0
        prep_fail_ed = 0

        p_tools: Counter[str] = Counter()
        p_views: Counter[str] = Counter()
        p_skills: Counter[str] = Counter()
        p_scripts: Counter[str] = Counter()
        p_mcp: Counter[str] = Counter()
        prep_models: list[str] = []
        prep_loops: list[str] = []

        prep_added = 0
        prep_deleted = 0
        prep_inspected = 0
        prep_fail_edits = 0

        if has_separate_prep_log and prep_content:
            (
                p_steps,
                p_u_turns,
                p_pl_turns,
                p_tools,
                p_views,
                p_skills,
                p_scripts,
                p_mcp,
                p_fail_cmd,
                p_tool_c,
                _,
                prep_u_turns,
                _,
                prep_ori_calls,
                _,
                prep_fail_cmd,
                _,
                prep_fail_ed,
                _,
                prep_models,
                prep_loops,
                prep_added,
                prep_deleted,
                _,
                prep_inspected,
                _,
                prep_fail_edits,
                _,
                _,
            ) = self._parse_transcript_lines(content=prep_content, initial_in_implementation=False)
            prep_p_calls = p_tool_c

        (
            m_steps,
            m_u_turns,
            m_pl_turns,
            m_tools,
            m_views,
            m_skills,
            m_scripts,
            m_mcp,
            m_fail_cmd,
            m_prep_tool_c,
            impl_tool_calls,
            m_prep_u_turns,
            impl_user_turns,
            m_prep_ori_calls,
            impl_orientation_calls,
            m_prep_fail_cmd,
            impl_failed_commands,
            m_prep_fail_ed,
            impl_failed_edits,
            main_models,
            main_loops,
            main_added,
            main_deleted,
            main_mod_files,
            main_inspected,
            main_re_edited,
            main_fail_edits,
            _,
            _,
        ) = self._parse_transcript_lines(content=main_content, initial_in_implementation=has_separate_prep_log)

        total_steps = m_steps + (p_steps if has_separate_prep_log else 0)
        total_user_turns = m_u_turns + (p_u_turns if has_separate_prep_log else 0)
        total_planner_turns = m_pl_turns + (p_pl_turns if has_separate_prep_log else 0)

        total_tool_counter = m_tools + p_tools
        total_file_views = m_views + p_views
        total_skills = m_skills + p_skills
        total_scripts = m_scripts + p_scripts
        total_mcp = m_mcp + p_mcp
        total_failed_commands = m_fail_cmd + (p_fail_cmd if has_separate_prep_log else 0)
        total_failed_edits = main_fail_edits + (prep_fail_edits if has_separate_prep_log else 0)

        total_added = main_added + (prep_added if has_separate_prep_log else 0)
        total_deleted = main_deleted + (prep_deleted if has_separate_prep_log else 0)
        net_churn = total_added - total_deleted
        total_churn = total_added + total_deleted
        total_inspected = main_inspected + (prep_inspected if has_separate_prep_log else 0)

        read_to_write_ratio = round(total_inspected / total_churn, 2) if total_churn > 0 else 0.0
        total_tool_calls = sum(total_tool_counter.values())
        effort_to_churn_ratio = round((total_tool_calls / total_churn) * 100, 2) if total_churn > 0 else 0.0

        if not has_separate_prep_log:
            prep_tool_calls = m_prep_tool_c
            prep_user_turns = m_prep_u_turns
            prep_orientation_calls = m_prep_ori_calls
            prep_failed_commands = m_prep_fail_cmd
            prep_failed_edits = m_prep_fail_ed
        else:
            prep_tool_calls = prep_p_calls
            prep_orientation_calls = prep_ori_calls
            prep_failed_commands = prep_fail_cmd
            prep_failed_edits = prep_fail_ed

        top_files = [
            FileInspectionStat(file_path=path, inspection_count=count)
            for path, count in total_file_views.most_common(10)
        ]

        code_idx_views = sum(count for p, count in total_file_views.items() if "code_index.json" in p)
        test_idx_views = sum(count for p, count in total_file_views.items() if "test_index.json" in p)
        module_map_views = sum(count for p, count in total_file_views.items() if "module_map.md" in p)

        ast_calls = total_scripts.get("inspect_ast.py", 0) + sum(total_mcp.values())
        view_calls = sum(total_tool_counter.get(v_tool, 0) for v_tool in VIEW_TOOLS)
        ast_to_view_ratio = round(ast_calls / view_calls, 2) if view_calls > 0 else 0.0
        targeted_ratio = (
            round((ast_calls + code_idx_views + test_idx_views) / view_calls, 2) if view_calls > 0 else 0.0
        )

        all_models = list(dict.fromkeys(prep_models + main_models))
        all_loops = list(dict.fromkeys(prep_loops + main_loops))

        recommendations = self._generate_recommendations(
            total_tool_calls=total_tool_calls,
            impl_orientation_calls=impl_orientation_calls,
            failed_commands_count=total_failed_commands,
            top_files=top_files,
            ast_to_view_ratio=ast_to_view_ratio,
            targeted_ratio=targeted_ratio,
            re_edited_files_count=main_re_edited,
            failed_edits_count=total_failed_edits,
            read_to_write_ratio=read_to_write_ratio,
            effort_to_churn_ratio=effort_to_churn_ratio,
            inspection_loops=all_loops,
        )

        return TaskEfficiencyReport(
            task_id=self.task_id,
            total_steps=total_steps,
            user_turns=total_user_turns,
            planner_turns=total_planner_turns,
            total_tool_calls=total_tool_calls,
            tool_frequencies=dict(total_tool_counter),
            top_inspected_files=top_files,
            failed_commands_count=total_failed_commands,
            orientation_tool_calls_before_first_edit=impl_orientation_calls,
            prep_tool_calls=prep_tool_calls,
            impl_tool_calls=impl_tool_calls,
            prep_user_turns=prep_user_turns,
            impl_user_turns=impl_user_turns,
            prep_orientation_calls=prep_orientation_calls,
            impl_orientation_calls=impl_orientation_calls,
            prep_failed_commands_count=prep_failed_commands,
            impl_failed_commands_count=impl_failed_commands,
            prep_failed_edits_count=prep_failed_edits,
            impl_failed_edits_count=impl_failed_edits,
            has_separate_prep_log=has_separate_prep_log,
            code_index_inspections=code_idx_views,
            test_index_inspections=test_idx_views,
            module_map_inspections=module_map_views,
            skill_consultations=dict(total_skills),
            efficiency_script_invocations=dict(total_scripts),
            mcp_tool_calls=dict(total_mcp),
            ast_inspection_count=ast_calls,
            ast_to_view_ratio=ast_to_view_ratio,
            targeted_inspection_ratio=targeted_ratio,
            models_used=all_models,
            recommendations=recommendations,
            inspection_loops=all_loops,
            lines_added=total_added,
            lines_deleted=total_deleted,
            net_lines_changed=net_churn,
            modified_files_count=main_mod_files,
            inspected_lines_count=total_inspected,
            read_to_write_ratio=read_to_write_ratio,
            effort_to_churn_ratio=effort_to_churn_ratio,
            re_edited_files_count=main_re_edited,
            failed_edits_count=total_failed_edits,
        )

    @staticmethod
    def _generate_recommendations(
        *,
        total_tool_calls: int,
        impl_orientation_calls: int,
        failed_commands_count: int,
        top_files: list[FileInspectionStat],
        ast_to_view_ratio: float,
        targeted_ratio: float,
        re_edited_files_count: int,
        failed_edits_count: int,
        read_to_write_ratio: float,
        effort_to_churn_ratio: float,
        inspection_loops: list[str],
    ) -> list[str]:
        """Generate targeted efficiency recommendations."""
        recommendations: list[str] = []

        if impl_orientation_calls > 10:
            recommendations.append(
                f"High implementation orientation overhead ({impl_orientation_calls} tool calls before first code edit). "
                "Consider refining task design with explicit target file paths."
            )

        if failed_commands_count > 3:
            recommendations.append(
                f"Elevated failed commands count ({failed_commands_count}). "
                "Ensure local pre-flight checks and verify command syntax."
            )

        if re_edited_files_count >= 3:
            recommendations.append(
                f"High file re-edit thrashing ({re_edited_files_count} files edited across >= 2 separate user turns). "
                "Decompose tasks into sequential work packages to complete file edits in a single turn."
            )

        if failed_edits_count > 2:
            recommendations.append(
                f"Multiple failed edit attempts ({failed_edits_count}). "
                "Verify Target exact match ranges carefully before applying edits."
            )

        if read_to_write_ratio > 30.0:
            recommendations.append(
                f"High read-to-write ratio ({read_to_write_ratio}:1). "
                "Use inspect_ast or targeted range views rather than full file inspections."
            )

        for stat in top_files:
            if stat.inspection_count >= 5:
                recommendations.append(
                    f"Frequent file inspection ({stat.inspection_count}x on '{Path(stat.file_path).name}'). "
                    "Consider decomposing this module, caching symbol references, or creating a specialized index."
                )

        if total_tool_calls > 15 and ast_to_view_ratio < 0.20:
            recommendations.append(
                f"Low AST-to-view ratio ({ast_to_view_ratio}). "
                "Favor inspect_ast.py or native ast-inspector MCP tools over full view_file reads."
            )

        if total_tool_calls > 15 and targeted_ratio < 0.30:
            recommendations.append(
                f"Low targeted inspection ratio ({targeted_ratio}). "
                "Increase reliance on codebase indices (code_index.json, test_index.json) and inspect_ast."
            )

        for loop_desc in inspection_loops:
            recommendations.append(f"Inspection loop detected: {loop_desc}.")

        return recommendations
