"""Parser and transcript analyzer for conversation transcript.jsonl files."""

from __future__ import annotations

import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from re import Pattern
from typing import Any, ClassVar

from tools.task_efficiency.models import FileInspectionStat, TaskEfficiencyReport


def clean_arg_value(*, value: Any) -> str:
    """Normalize argument value string by stripping outer quotes and escaping.

    Args:
        value: Raw argument value from transcript jsonl.

    Returns:
        Cleaned string value.
    """
    if not isinstance(value, str):
        return str(value)
    val = value.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    return val.replace("\\\\", "/").replace("\\", "/")


def is_source_or_test_file(*, path: str) -> bool:
    """Check if target path represents a code source, game source, or test file.

    Args:
        path: Path string from tool call argument.

    Returns:
        True if the file is part of src, tests, or demo_game source directories.
    """
    clean_p = clean_arg_value(value=path).replace("\\", "/").lower()
    return any(
        clean_p.startswith(p) or f"/{p}" in clean_p for p in ("src/", "tests/", "demo_game/src/", "demo_game/tests/")
    )


def extract_target_file(*, call_args: dict[str, Any]) -> str:
    """Extract normalized file path from tool arguments across V1 and V2 tool schemas.

    Args:
        call_args: Arguments dictionary of tool call.

    Returns:
        Cleaned, forward-slash normalized file path string.
    """
    raw_path = call_args.get("Path") or call_args.get("TargetFile") or call_args.get("AbsolutePath") or ""
    return clean_arg_value(value=raw_path)


class TranscriptAnalyzer:
    """Analyzes conversation transcripts from archived zip logs."""

    EDIT_TOOLS = frozenset(
        {
            # Legacy V1 edit tools
            "write_to_file",
            "replace_file_content",
            "multi_replace_file_content",
            # Modern Antigravity V2 edit tools
            "write_file",
            "edit_file",
        }
    )

    VIEW_TOOLS = frozenset(
        {
            # Legacy V1 inspection tools
            "view_file",
            # Modern Antigravity V2 inspection tools
            "read_file",
        }
    )

    AST_MCP_TOOLS = frozenset(
        {
            "ast_find_symbol",
            "ast_get_outline",
            "ast_get_signature",
            "ast_get_body",
            "ast_get_callers",
            "ast_get_subclasses",
            "ast_get_impact",
            "ast_find_tests",
        }
    )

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
                candidate_names = [name for name in zf.namelist() if name.endswith("transcript.jsonl")]
                if not candidate_names:
                    return None
                transcript_name = candidate_names[0]
                return zf.read(transcript_name).decode("utf-8", errors="replace")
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

    @staticmethod
    def _count_lines_in_text(*, text: str) -> int:
        """Count non-empty lines or total lines in snippet, normalizing escaped newlines.

        Args:
            text: Text snippet.

        Returns:
            Line count.
        """
        if not text:
            return 0
        val = text
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        # Unescape escaped newlines commonly found in serialized JSON tool calls
        if "\\n" in val or "\\r" in val:
            val = val.replace("\\r\\n", "\n").replace("\\r", "\n").replace("\\n", "\n")
        return len(val.splitlines())

    def _extract_edit_churn(
        self,
        *,
        call_name: str,
        call_args: dict[str, Any],
    ) -> tuple[int, int]:
        """Extract lines added and deleted from an edit tool call.

        Args:
            call_name: Name of tool.
            call_args: Arguments dict.

        Returns:
            Tuple of (lines_added, lines_deleted).
        """
        if call_name == "replace_file_content":
            target = str(call_args.get("TargetContent", ""))
            replacement = str(call_args.get("ReplacementContent", ""))
            deleted = self._count_lines_in_text(text=target)
            added = self._count_lines_in_text(text=replacement)
            return added, deleted

        if call_name == "multi_replace_file_content":
            chunks = call_args.get("ReplacementChunks", [])
            total_added = 0
            total_deleted = 0
            if isinstance(chunks, list):
                for chunk in chunks:
                    if isinstance(chunk, dict):
                        target = str(chunk.get("TargetContent", ""))
                        replacement = str(chunk.get("ReplacementContent", ""))
                        total_deleted += self._count_lines_in_text(text=target)
                        total_added += self._count_lines_in_text(text=replacement)
            return total_added, total_deleted

        if call_name == "write_to_file":
            code = str(call_args.get("CodeContent", ""))
            added = self._count_lines_in_text(text=code)
            return added, 0

        if call_name == "edit_file":
            target = str(call_args.get("Target", ""))
            replacement = str(call_args.get("Replacement", ""))
            deleted = self._count_lines_in_text(text=target)
            added = self._count_lines_in_text(text=replacement)
            return added, deleted

        if call_name == "write_file":
            content = str(call_args.get("Content", ""))
            added = self._count_lines_in_text(text=content)
            return added, 0

        return 0, 0

    @staticmethod
    def _estimate_viewed_lines(*, call_args: dict[str, Any]) -> int:
        """Estimate lines viewed in a view_file call.

        Args:
            call_args: Arguments dict of view_file.

        Returns:
            Estimated line count viewed.
        """
        start = call_args.get("StartLine")
        end = call_args.get("EndLine")
        if start is not None and end is not None:
            try:
                s = int(start)
                e = int(end)
                if e >= s:
                    return e - s + 1
            except (ValueError, TypeError):
                pass
        return 50  # Default heuristic slice if unspecific

    IMPLEMENT_TASK_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"(?:^|[/\\])\.agents[/\\]skills[/\\]implement-task[/\\]"
    )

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
        """Aggregate counters for a list of tool calls in a planner step.

        Args:
            tool_calls: List of tool calls in a step.
            tool_counter: Counter tracking tool names.
            file_view_counter: Counter tracking inspected files.
            skill_counter: Counter tracking skill directory lookups.
            script_counter: Counter tracking utility script executions.
            mcp_counter: Counter tracking MCP ast-inspector tool calls.
            in_implementation_phase: Flag tracking whether implementation phase has started.
            first_impl_edit_encountered: Flag tracking whether any source/test edit occurred in impl.

        Returns:
            Tuple of (first_impl_edit_encountered, added_prep_calls, added_impl_calls, added_impl_orientation).
        """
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
                    if call_name in self.EDIT_TOOLS:
                        target_f = extract_target_file(call_args=call_args)
                        if is_source_or_test_file(path=target_f):
                            first_impl_edit_encountered = True
                        else:
                            added_impl_ori += 1
                    else:
                        added_impl_ori += 1

            if call_name in self.VIEW_TOOLS:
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
                server_name = str(call_args.get("ServerName", "")).strip("'\"")
                tool_name = str(call_args.get("ToolName", "")).strip("'\"")
                if server_name == "ast-inspector" and tool_name:
                    mcp_counter[tool_name] += 1
            elif call_name in self.AST_MCP_TOOLS:
                mcp_counter[call_name] += 1

        return first_impl_edit_encountered, added_prep, added_impl, added_impl_ori

    SKILL_PATH_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?:^|[/\\])\.agents[/\\]skills[/\\](?P<skill>[^/\\.]+)")

    @classmethod
    def _record_view_file(
        cls,
        *,
        call_args: dict[str, Any],
        file_view_counter: Counter[str],
        skill_counter: Counter[str],
    ) -> None:
        """Record view_file/read_file metrics.

        Args:
            call_args: Arguments of view_file or read_file.
            file_view_counter: Counter for viewed files.
            skill_counter: Counter for skill consultations.
        """
        target_file = extract_target_file(call_args=call_args)
        if target_file:
            file_view_counter[target_file] += 1
            match = cls.SKILL_PATH_PATTERN.search(target_file)
            if match:
                skill_counter[match.group("skill")] += 1

    @staticmethod
    def _record_run_command(
        *,
        call_args: dict[str, Any],
        script_counter: Counter[str],
    ) -> None:
        """Record script executions from run_command.

        Args:
            call_args: Arguments of run_command.
            script_counter: Counter for executed scripts.
        """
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

    USER_IMPL_TRANSITION_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"(?:/implement-task|\bimplement(?:iere|ation|\b)|start implementation|\bgo\b|\blos\b|\bstart\b)",
        re.IGNORECASE,
    )
    TASK_STATUS_IN_PROGRESS_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"status:\s*in_progress",
        re.IGNORECASE,
    )
    GIT_COMMIT_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"\bgit\s+commit\b",
        re.IGNORECASE,
    )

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
        """Parse lines of transcript.jsonl and aggregate counts and logs.

        Args:
            content: Raw string content of transcript.jsonl.
            initial_in_implementation: Whether to start in implementation phase.

        Returns:
            Tuple containing all aggregated metrics and counts.
        """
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

        # Churn and precision tracking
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
                if not in_implementation and self.USER_IMPL_TRANSITION_PATTERN.search(raw_text):
                    in_implementation = True

                if in_implementation:
                    impl_user_turns += 1
                else:
                    prep_user_turns += 1
            elif step_type == "PLANNER_RESPONSE":
                planner_turns += 1

            is_failed_cmd = False
            if step_type == "RUN_COMMAND":
                text_content = str(entry.get("content", ""))
                match = re.search(r"exited with code (\d+)", text_content)
                if match and match.group(1) != "0":
                    is_failed_cmd = True
            elif step_type == "ERROR_MESSAGE" or step_status == "ERROR":
                is_failed_cmd = True

            if is_failed_cmd:
                failed_commands += 1
                if in_implementation:
                    impl_failed_commands += 1
                else:
                    prep_failed_commands += 1

            tool_calls = entry.get("tool_calls", [])
            # Also check tool calls for transition cues before processing
            if not in_implementation:
                for call in tool_calls:
                    c_name = call.get("name", "")
                    c_args = call.get("args", {})
                    path_val = extract_target_file(call_args=c_args)
                    clean_p = path_val.replace("\\", "/").lower()
                    if self.IMPLEMENT_TASK_PATTERN.search(path_val) or "/implement-task" in path_val:
                        in_implementation = True
                        break
                    # Writing or editing active task document transitions to implementation
                    if c_name in self.EDIT_TOOLS and ("tasks/active" in clean_p or "tasks\\active" in clean_p):
                        in_implementation = True
                        break
                    # Task status changed to IN_PROGRESS in edit tool calls
                    if c_name in self.EDIT_TOOLS:
                        rep_content = str(
                            c_args.get("Replacement")
                            or c_args.get("ReplacementContent")
                            or c_args.get("Content")
                            or c_args.get("CodeContent")
                            or ""
                        )
                        if self.TASK_STATUS_IN_PROGRESS_PATTERN.search(rep_content):
                            in_implementation = True
                            break
                    if c_name in self.EDIT_TOOLS and is_source_or_test_file(path=path_val):
                        in_implementation = True
                        break

            for call in tool_calls:
                call_name = call.get("name")
                call_args = call.get("args", {})
                if call_name in self.EDIT_TOOLS:
                    last_view_target = None
                    consecutive_view_count = 0

                    target_file = extract_target_file(call_args=call_args)
                    if target_file:
                        all_edited_files.add(target_file)
                        current_window_file_edits[target_file].add(planner_turns)

                    added, deleted = self._extract_edit_churn(call_name=call_name, call_args=call_args)
                    total_lines_added += added
                    total_lines_deleted += deleted

                    # Check for tool errors in response
                    if step_status == "ERROR" or "Error invalid tool call" in raw_text:
                        failed_edits_count += 1
                        if in_implementation:
                            impl_failed_edits += 1
                        else:
                            prep_failed_edits += 1

                elif call_name in self.VIEW_TOOLS:
                    total_inspected_lines += self._estimate_viewed_lines(call_args=call_args)
                    target_file = extract_target_file(call_args=call_args)
                    start_l = call_args.get("StartLine")
                    end_l = call_args.get("EndLine")
                    current_target = (target_file, start_l, end_l)

                    if current_target == last_view_target:
                        consecutive_view_count += 1
                        if consecutive_view_count == 3:
                            fname = Path(target_file).name
                            range_str = f" lines {start_l}-{end_l}" if start_l or end_l else ""
                            detected_loops.append(
                                f"Repetitive file inspection loop on '{fname}'{range_str} "
                                f"(queried {consecutive_view_count}+ times consecutively without intervening edits)."
                            )
                    else:
                        last_view_target = current_target
                        consecutive_view_count = 1

                elif call_name == "run_command" and not is_failed_cmd and step_status != "ERROR":
                    cmd_line = clean_arg_value(value=call_args.get("CommandLine", ""))
                    if self.GIT_COMMIT_PATTERN.search(cmd_line):
                        for f_path, turns in current_window_file_edits.items():
                            if len(turns) >= 2:
                                re_edited_files_set.add(f_path)
                        current_window_file_edits.clear()

            first_impl_edit_encountered, added_prep, added_impl, added_impl_ori = self._process_tool_calls(
                tool_calls=tool_calls,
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

        for f_path, turns in current_window_file_edits.items():
            if len(turns) >= 2:
                re_edited_files_set.add(f_path)

        modified_files_count = len(all_edited_files)
        re_edited_files_count = len(re_edited_files_set)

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
            prep_failed_commands,
            impl_failed_commands,
            prep_failed_edits,
            impl_failed_edits,
            prep_tool_calls,
            impl_tool_calls,
            prep_user_turns,
            impl_user_turns,
            prep_orientation_calls,
            impl_orientation_calls,
            models_used,
            detected_loops,
            total_lines_added,
            total_lines_deleted,
            modified_files_count,
            total_inspected_lines,
            re_edited_files_count,
            failed_edits_count,
            in_implementation,
            first_impl_edit_encountered,
        )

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
            # Parse companion prep transcript (strictly preparation phase)
            p_res = self._parse_transcript_lines(content=prep_content, initial_in_implementation=False)
            # Parse main transcript (starts in implementation phase if prep was in a separate log)
            m_res = self._parse_transcript_lines(content=main_content, initial_in_implementation=True)

            total_steps = p_res[0] + m_res[0]
            user_turns = p_res[1] + m_res[1]
            planner_turns = p_res[2] + m_res[2]
            tool_counter = p_res[3] + m_res[3]
            file_view_counter = p_res[4] + m_res[4]
            skill_counter = p_res[5] + m_res[5]
            script_counter = p_res[6] + m_res[6]
            mcp_counter = p_res[7] + m_res[7]
            failed_commands = p_res[8] + m_res[8]
            prep_failed_commands = p_res[9] + m_res[9]
            impl_failed_commands = p_res[10] + m_res[10]
            prep_failed_edits = p_res[11] + m_res[11]
            impl_failed_edits = p_res[12] + m_res[12]
            prep_tool_calls = p_res[13] + m_res[13]
            impl_tool_calls = p_res[14] + m_res[14]
            prep_user_turns = p_res[15] + m_res[15]
            impl_user_turns = p_res[16] + m_res[16]
            prep_orientation_calls = p_res[17] + m_res[17]
            impl_orientation_calls = m_res[18]
            models_used = p_res[19] + m_res[19]
            detected_loops = p_res[20] + m_res[20]
            lines_added = p_res[21] + m_res[21]
            lines_deleted = p_res[22] + m_res[22]
            modified_files_count = max(p_res[23], m_res[23], len(set(file_view_counter.keys())))
            inspected_lines_count = p_res[24] + m_res[24]
            re_edited_files_count = p_res[25] + m_res[25]
            failed_edits_count = p_res[26] + m_res[26]
        else:
            m_res = self._parse_transcript_lines(content=main_content, initial_in_implementation=False)
            (
                total_steps,
                user_turns,
                planner_turns,
                tool_counter,
                file_view_counter,
                skill_counter,
                script_counter,
                mcp_counter,
                failed_commands,
                prep_failed_commands,
                impl_failed_commands,
                prep_failed_edits,
                impl_failed_edits,
                prep_tool_calls,
                impl_tool_calls,
                prep_user_turns,
                impl_user_turns,
                prep_orientation_calls,
                impl_orientation_calls,
                models_used,
                detected_loops,
                lines_added,
                lines_deleted,
                modified_files_count,
                inspected_lines_count,
                re_edited_files_count,
                failed_edits_count,
                _,
                _,
            ) = m_res

        top_files = [
            FileInspectionStat(file_path=path, inspection_count=cnt) for path, cnt in file_view_counter.most_common(10)
        ]
        total_tools = sum(tool_counter.values())
        unique_models = list(dict.fromkeys(models_used))

        code_index_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("code_index.json"))
        test_index_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("test_index.json"))
        module_map_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("module_map.md"))

        total_view_calls = sum(tool_counter.get(v, 0) for v in self.VIEW_TOOLS)
        cli_ast_inspections = script_counter.get("inspect_ast.py", 0)
        mcp_ast_inspections = sum(mcp_counter.values())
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

        # Churn and ratio calculations
        total_churn = lines_added + lines_deleted
        net_lines = lines_added - lines_deleted
        read_to_write_ratio = round(inspected_lines_count / total_churn, 1) if total_churn > 0 else 0.0
        effort_to_churn_ratio = round((total_tools / total_churn) * 100, 1) if total_churn > 0 else 0.0

        recommendations = self._generate_recommendations(
            tool_counter=tool_counter,
            top_files=top_files,
            failed_commands=failed_commands,
            orientation_calls=impl_orientation_calls,
            code_index_inspections=code_index_inspections,
            test_index_inspections=test_index_inspections,
            read_to_write_ratio=read_to_write_ratio,
            re_edited_files_count=re_edited_files_count,
            failed_edits_count=failed_edits_count,
        )

        return TaskEfficiencyReport(
            task_id=self.task_id,
            total_steps=total_steps,
            user_turns=user_turns,
            planner_turns=planner_turns,
            total_tool_calls=total_tools,
            tool_frequencies=dict(tool_counter),
            top_inspected_files=top_files,
            failed_commands_count=failed_commands,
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
            code_index_inspections=code_index_inspections,
            test_index_inspections=test_index_inspections,
            module_map_inspections=module_map_inspections,
            skill_consultations=dict(skill_counter),
            efficiency_script_invocations=dict(script_counter),
            mcp_tool_calls=dict(mcp_counter),
            ast_inspection_count=ast_inspections,
            ast_to_view_ratio=ast_to_view_ratio,
            targeted_inspection_ratio=targeted_ratio,
            models_used=unique_models,
            recommendations=recommendations,
            inspection_loops=detected_loops,
            lines_added=lines_added,
            lines_deleted=lines_deleted,
            net_lines_changed=net_lines,
            modified_files_count=modified_files_count,
            inspected_lines_count=inspected_lines_count,
            read_to_write_ratio=read_to_write_ratio,
            effort_to_churn_ratio=effort_to_churn_ratio,
            re_edited_files_count=re_edited_files_count,
            failed_edits_count=failed_edits_count,
        )

    def _generate_recommendations(
        self,
        *,
        tool_counter: Counter[str],
        top_files: list[FileInspectionStat],
        failed_commands: int,
        orientation_calls: int,
        code_index_inspections: int = 0,
        test_index_inspections: int = 0,
        read_to_write_ratio: float = 0.0,
        re_edited_files_count: int = 0,
        failed_edits_count: int = 0,
    ) -> list[str]:
        """Produce actionable recommendations from observed thresholds.

        Args:
            tool_counter: Counter of executed tool calls.
            top_files: List of highest inspected files.
            failed_commands: Number of non-zero command exits.
            orientation_calls: Exploratory tool calls prior to code modification.
            code_index_inspections: Number of times code_index.json was inspected.
            test_index_inspections: Number of times test_index.json was inspected.
            read_to_write_ratio: Ratio of read lines to churned lines.
            re_edited_files_count: Files re-edited across >= 2 separate turns.
            failed_edits_count: Count of failed edit tool executions.

        Returns:
            List of recommendation strings.
        """
        recs: list[str] = []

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

        if orientation_calls > 12:
            recs.append(
                f"High orientation overhead ({orientation_calls} exploration calls before first file edit). "
                "Consider initializing session with targeted skills or providing domain/module indexes."
            )
            if code_index_inspections == 0 and test_index_inspections == 0:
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

        total_edits = sum(tool_counter.get(t, 0) for t in self.EDIT_TOOLS)
        total_calls = sum(tool_counter.values())
        total_views = sum(tool_counter.get(v, 0) for v in self.VIEW_TOOLS)

        if total_views >= 8 and (code_index_inspections + test_index_inspections) == 0:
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
