"""Parser and transcript analyzer for conversation transcript.jsonl files."""

from __future__ import annotations

import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from re import Pattern
from typing import Any, ClassVar

from models import FileInspectionStat, TaskEfficiencyReport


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


class TranscriptAnalyzer:
    """Analyzes conversation transcripts from archived zip logs."""

    EDIT_TOOLS = frozenset(
        {
            "write_to_file",
            "replace_file_content",
            "multi_replace_file_content",
        }
    )

    def __init__(self, *, archive_path: Path) -> None:
        """Initialize analyzer with archive path.

        Args:
            archive_path: Path to the task log zip file.
        """
        self.archive_path = archive_path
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

    def analyze(self) -> TaskEfficiencyReport | None:
        """Parse transcript.jsonl from archive and compute efficiency metrics.

        Returns:
            TaskEfficiencyReport if transcript exists and is valid, None otherwise.
        """
        if not self.archive_path.exists():
            return None

        try:
            with zipfile.ZipFile(self.archive_path, mode="r") as zf:
                candidate_names = [name for name in zf.namelist() if name.endswith("transcript.jsonl")]
                if not candidate_names:
                    return None
                transcript_name = candidate_names[0]
                content = zf.read(transcript_name).decode("utf-8", errors="replace")
        except (zipfile.BadZipFile, OSError):
            return None

        return self._compute_report(content=content)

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

    def _process_tool_calls(
        self,
        *,
        tool_calls: list[dict[str, Any]],
        tool_counter: Counter[str],
        file_view_counter: Counter[str],
        skill_counter: Counter[str],
        script_counter: Counter[str],
        first_edit_encountered: bool,
    ) -> tuple[bool, int]:
        """Aggregate counters for a list of tool calls in a planner step.

        Args:
            tool_calls: List of tool calls in a step.
            tool_counter: Counter tracking tool names.
            file_view_counter: Counter tracking inspected files.
            skill_counter: Counter tracking skill directory lookups.
            script_counter: Counter tracking utility script executions.
            first_edit_encountered: Flag tracking whether any edit tool occurred.

        Returns:
            Updated (first_edit_encountered, orientation_calls_added).
        """
        added_orientation = 0
        for call in tool_calls:
            call_name = call.get("name", "unknown")
            tool_counter[call_name] += 1

            if not first_edit_encountered:
                if call_name in self.EDIT_TOOLS:
                    first_edit_encountered = True
                else:
                    added_orientation += 1

            call_args = call.get("args", {})
            if call_name == "view_file":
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

        return first_edit_encountered, added_orientation

    SKILL_PATH_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?:^|[/\\])\.agents[/\\]skills[/\\](?P<skill>[^/\\.]+)")

    @classmethod
    def _record_view_file(
        cls,
        *,
        call_args: dict[str, Any],
        file_view_counter: Counter[str],
        skill_counter: Counter[str],
    ) -> None:
        """Record view_file metrics.

        Args:
            call_args: Arguments of view_file.
            file_view_counter: Counter for viewed files.
            skill_counter: Counter for skill consultations.
        """
        raw_path = call_args.get("AbsolutePath") or call_args.get("TargetFile") or ""
        target_file = clean_arg_value(value=raw_path)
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

    def _parse_transcript_lines(
        self,
        *,
        content: str,
    ) -> tuple[
        int,
        int,
        int,
        Counter[str],
        Counter[str],
        Counter[str],
        Counter[str],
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
    ]:
        """Parse lines of transcript.jsonl and aggregate counts and logs.

        Args:
            content: Raw string content of transcript.jsonl.

        Returns:
            Tuple containing all aggregated metrics and counts.
        """
        total_steps = 0
        user_turns = 0
        planner_turns = 0
        tool_counter: Counter[str] = Counter()
        file_view_counter: Counter[str] = Counter()
        skill_counter: Counter[str] = Counter()
        script_counter: Counter[str] = Counter()
        failed_commands = 0
        first_edit_encountered = False
        orientation_calls = 0
        models_used: list[str] = []
        detected_loops: list[str] = []

        # Churn and precision tracking
        total_lines_added = 0
        total_lines_deleted = 0
        total_inspected_lines = 0
        failed_edits_count = 0
        file_edit_turns: defaultdict[str, set[int]] = defaultdict(set)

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
            elif step_type == "PLANNER_RESPONSE":
                planner_turns += 1

            if step_type == "RUN_COMMAND":
                text_content = str(entry.get("content", ""))
                match = re.search(r"exited with code (\d+)", text_content)
                if match and match.group(1) != "0":
                    failed_commands += 1
            elif step_type == "ERROR_MESSAGE" or step_status == "ERROR":
                failed_commands += 1

            tool_calls = entry.get("tool_calls", [])
            for call in tool_calls:
                call_name = call.get("name")
                call_args = call.get("args", {})
                if call_name in self.EDIT_TOOLS:
                    last_view_target = None
                    consecutive_view_count = 0

                    target_file = clean_arg_value(
                        value=call_args.get("TargetFile") or call_args.get("AbsolutePath") or ""
                    )
                    if target_file:
                        file_edit_turns[target_file].add(planner_turns)

                    added, deleted = self._extract_edit_churn(call_name=call_name, call_args=call_args)
                    total_lines_added += added
                    total_lines_deleted += deleted

                    # Check for tool errors in response
                    if step_status == "ERROR" or "Error invalid tool call" in raw_text:
                        failed_edits_count += 1

                elif call_name == "view_file":
                    total_inspected_lines += self._estimate_viewed_lines(call_args=call_args)
                    target_file = clean_arg_value(
                        value=call_args.get("AbsolutePath") or call_args.get("TargetFile") or ""
                    )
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

            first_edit_encountered, added_ori = self._process_tool_calls(
                tool_calls=tool_calls,
                tool_counter=tool_counter,
                file_view_counter=file_view_counter,
                skill_counter=skill_counter,
                script_counter=script_counter,
                first_edit_encountered=first_edit_encountered,
            )
            orientation_calls += added_ori

        modified_files_count = len(file_edit_turns)
        re_edited_files_count = sum(1 for turns in file_edit_turns.values() if len(turns) >= 2)

        return (
            total_steps,
            user_turns,
            planner_turns,
            tool_counter,
            file_view_counter,
            skill_counter,
            script_counter,
            failed_commands,
            orientation_calls,
            models_used,
            detected_loops,
            total_lines_added,
            total_lines_deleted,
            modified_files_count,
            total_inspected_lines,
            re_edited_files_count,
            failed_edits_count,
        )

    def _compute_report(self, *, content: str) -> TaskEfficiencyReport:
        """Process lines of transcript.jsonl and calculate metrics.

        Args:
            content: Raw string content of transcript.jsonl.

        Returns:
            Populated TaskEfficiencyReport.
        """
        (
            total_steps,
            user_turns,
            planner_turns,
            tool_counter,
            file_view_counter,
            skill_counter,
            script_counter,
            failed_commands,
            orientation_calls,
            models_used,
            detected_loops,
            lines_added,
            lines_deleted,
            modified_files_count,
            inspected_lines_count,
            re_edited_files_count,
            failed_edits_count,
        ) = self._parse_transcript_lines(content=content)

        top_files = [
            FileInspectionStat(file_path=path, inspection_count=cnt) for path, cnt in file_view_counter.most_common(10)
        ]
        total_tools = sum(tool_counter.values())
        unique_models = list(dict.fromkeys(models_used))

        code_index_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("code_index.json"))
        test_index_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("test_index.json"))
        module_map_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("module_map.md"))

        total_view_calls = tool_counter.get("view_file", 0)
        ast_inspections = script_counter.get("inspect_ast.py", 0)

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
            orientation_calls=orientation_calls,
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
            orientation_tool_calls_before_first_edit=orientation_calls,
            code_index_inspections=code_index_inspections,
            test_index_inspections=test_index_inspections,
            module_map_inspections=module_map_inspections,
            skill_consultations=dict(skill_counter),
            efficiency_script_invocations=dict(script_counter),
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
                f"Direct view_file calls on 'code_index.json' detected ({code_index_inspections}x). "
                "Use 'inspect_ast.py find <symbol>' instead of reading raw index JSON files."
            )
        if test_index_inspections > 0:
            recs.append(
                f"Direct view_file calls on 'test_index.json' detected ({test_index_inspections}x). "
                "Use 'inspect_ast.py tests <target>' instead of reading raw index JSON files."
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
                    "Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly."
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
                "Consider AST-first inspection ('inspect-ast') to read only targeted symbols."
            )

        if re_edited_files_count >= 3:
            recs.append(
                f"Frequent file re-editing detected ({re_edited_files_count} files edited across separate turns). "
                "Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan."
            )

        if failed_edits_count >= 2:
            recs.append(
                f"Multiple failed code edit attempts detected ({failed_edits_count} failed edits). "
                "Verify line ranges and exact string content before executing replace_file_content."
            )

        total_edits = sum(tool_counter.get(t, 0) for t in self.EDIT_TOOLS)
        total_calls = sum(tool_counter.values())
        total_views = tool_counter.get("view_file", 0)

        if total_views >= 8 and (code_index_inspections + test_index_inspections) == 0:
            recs.append(
                f"Extensive file inspections ({total_views} view_file calls) without consulting architectural indexes. "
                "Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently."
            )

        if total_calls > 0 and (total_edits / total_calls > 0.4) and failed_commands == 0 and orientation_calls <= 4:
            recs.append(
                "Direct, scaffold-heavy execution profile with low friction. "
                "Task is a good candidate for lighter/faster models (e.g. Flash)."
            )

        return recs
