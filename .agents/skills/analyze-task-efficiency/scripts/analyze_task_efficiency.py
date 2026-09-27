"""Analyze task execution efficiency and transcript log metrics from archived task zip files."""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from re import Pattern
from typing import Any, ClassVar


@dataclass
class FileInspectionStat:
    """Statistics for an individual inspected file."""

    file_path: str
    inspection_count: int


@dataclass
class TaskEfficiencyReport:
    """Comprehensive efficiency metrics and heuristic recommendations for a single task."""

    task_id: str
    total_steps: int
    user_turns: int
    planner_turns: int
    total_tool_calls: int
    tool_frequencies: dict[str, int]
    top_inspected_files: list[FileInspectionStat]
    failed_commands_count: int
    orientation_tool_calls_before_first_edit: int
    code_index_inspections: int = 0
    test_index_inspections: int = 0
    skill_consultations: dict[str, int] = field(default_factory=dict)
    efficiency_script_invocations: dict[str, int] = field(default_factory=dict)
    ast_inspection_count: int = 0
    ast_to_view_ratio: float = 0.0
    targeted_inspection_ratio: float = 0.0
    models_used: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    inspection_loops: list[str] = field(default_factory=list)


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

    EFFICIENCY_SCRIPTS: ClassVar[dict[str, Pattern[str]]] = {
        "inspect_ast.py": re.compile(r"(?:\b|[/\\])inspect_ast\.py\b"),
        "refactor_symbol.py": re.compile(r"(?:\b|[/\\])refactor_symbol\.py\b"),
        "update_code_index.py": re.compile(r"(?:\b|[/\\])update_code_index\.py\b"),
        "update_test_index.py": re.compile(r"(?:\b|[/\\])update_test_index\.py\b"),
    }
    SKILL_PATH_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\.agents/skills/(?P<skill>[^/\\.]+)")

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
        """Track tool invocations, inspect calls, skills, and script executions.

        Args:
            tool_calls: List of tool call dictionaries from step.
            tool_counter: Tool frequency counter to update.
            file_view_counter: File view counter to update.
            skill_counter: Skill consultation counter to update.
            script_counter: Efficiency script invocation counter to update.
            first_edit_encountered: Whether first write tool was seen.

        Returns:
            Tuple of (updated first_edit_encountered, newly added orientation calls).
        """
        added_orientation = 0
        edit_seen = first_edit_encountered

        for call in tool_calls:
            name = call.get("name")
            if not name:
                continue

            tool_counter[name] += 1

            if not edit_seen:
                if name in self.EDIT_TOOLS:
                    edit_seen = True
                else:
                    added_orientation += 1

            args = call.get("args", {})
            if name == "view_file":
                raw_path = args.get("AbsolutePath") or args.get("TargetFile") or ""
                cleaned = clean_arg_value(value=raw_path)
                if cleaned:
                    file_view_counter[cleaned] += 1
                    match = self.SKILL_PATH_PATTERN.search(cleaned)
                    if match:
                        skill_name = match.group("skill")
                        skill_counter[skill_name] += 1
            elif name == "run_command":
                cmd = clean_arg_value(value=args.get("CommandLine", ""))
                for script_name, pattern in self.EFFICIENCY_SCRIPTS.items():
                    if pattern.search(cmd):
                        script_counter[script_name] += 1

        return edit_seen, added_orientation

    def _parse_transcript_lines(
        self,
        *,
        content: str,
    ) -> tuple[int, int, int, Counter[str], Counter[str], Counter[str], Counter[str], int, int, list[str], list[str]]:
        """Parse lines of transcript.jsonl and aggregate counts and logs.

        Args:
            content: Raw string content of transcript.jsonl.

        Returns:
            Aggregated counters and metrics tuple including detected inspection loops.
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

        # Tracking consecutive identical view_file invocations (file_path, start_line, end_line)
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
            elif step_type == "ERROR_MESSAGE":
                failed_commands += 1

            tool_calls = entry.get("tool_calls", [])
            for call in tool_calls:
                call_name = call.get("name")
                if call_name in self.EDIT_TOOLS:
                    # Edit breaks consecutive view loops
                    last_view_target = None
                    consecutive_view_count = 0
                elif call_name == "view_file":
                    call_args = call.get("args", {})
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
        ) = self._parse_transcript_lines(content=content)

        top_files = [
            FileInspectionStat(file_path=path, inspection_count=cnt) for path, cnt in file_view_counter.most_common(10)
        ]
        total_tools = sum(tool_counter.values())
        unique_models = list(dict.fromkeys(models_used))

        code_index_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("code_index.json"))
        test_index_inspections = sum(cnt for path, cnt in file_view_counter.items() if path.endswith("test_index.json"))

        total_view_calls = tool_counter.get("view_file", 0)
        ast_inspections = script_counter.get("inspect_ast.py", 0)

        if total_view_calls > 0:
            ast_to_view_ratio = round(ast_inspections / total_view_calls, 2)
            targeted_ratio = round(
                (ast_inspections + code_index_inspections + test_index_inspections) / total_view_calls,
                2,
            )
        else:
            ast_to_view_ratio = 0.0
            targeted_ratio = 0.0

        recommendations = self._generate_recommendations(
            tool_counter=tool_counter,
            top_files=top_files,
            failed_commands=failed_commands,
            orientation_calls=orientation_calls,
            code_index_inspections=code_index_inspections,
            test_index_inspections=test_index_inspections,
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
            skill_consultations=dict(skill_counter),
            efficiency_script_invocations=dict(script_counter),
            ast_inspection_count=ast_inspections,
            ast_to_view_ratio=ast_to_view_ratio,
            targeted_inspection_ratio=targeted_ratio,
            models_used=unique_models,
            recommendations=recommendations,
            inspection_loops=detected_loops,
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
    ) -> list[str]:
        """Produce actionable recommendations from observed thresholds.

        Args:
            tool_counter: Counter of executed tool calls.
            top_files: List of highest inspected files.
            failed_commands: Number of non-zero command exits.
            orientation_calls: Exploratory tool calls prior to code modification.
            code_index_inspections: Number of times code_index.json was inspected.
            test_index_inspections: Number of times test_index.json was inspected.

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


def find_archive_path(*, archive_dir: Path, task_id: str) -> Path | None:
    """Locate matching zip archive for a given task ID.

    Args:
        archive_dir: Directory containing archived task files.
        task_id: Task ID (e.g. TASK-119 or 119).

    Returns:
        Path to matching zip file, or None if not found.
    """
    clean_id = task_id.upper().strip()
    num_part = clean_id[5:] if clean_id.startswith("TASK-") or clean_id.startswith("TASK_") else clean_id

    candidates = [f"TASK-{num_part}"]
    if num_part.isdigit():
        candidates.append(f"TASK-{int(num_part):03d}")
        candidates.append(f"TASK-{int(num_part)}")

    for cand in candidates:
        exact = archive_dir / f"{cand}-logs.zip"
        if exact.exists():
            return exact

    for cand in candidates:
        for match in archive_dir.glob(f"*{cand}*logs.zip"):
            return match
        for match in archive_dir.glob(f"*{cand}*.zip"):
            return match

    return None


def _sort_key_by_task_num(*, archive_path: Path) -> int:
    """Extract task number for sorting.

    Args:
        archive_path: Path to archive.

    Returns:
        Integer task number.
    """
    match = re.search(r"TASK-(\d+)", archive_path.name)
    return int(match.group(1)) if match else 0


def get_recent_archives(*, archive_dir: Path, count: int) -> list[Path]:
    """Retrieve the N most recent task zip archives sorted by task number.

    Args:
        archive_dir: Directory containing archives.
        count: Maximum number of recent archives to return.

    Returns:
        List of archive paths.
    """
    all_zips = list(archive_dir.glob("TASK-*-logs.zip"))
    all_zips.sort(key=lambda p: _sort_key_by_task_num(archive_path=p), reverse=True)
    return all_zips[:count]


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

    lines.append(f"  - **AST-to-View Ratio:** {rep.ast_to_view_ratio:.2f}")
    lines.append(f"  - **Targeted Inspection Ratio:** {rep.targeted_inspection_ratio:.2f}")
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
        f"- **Total Tool Calls:** {rep.total_tool_calls}",
        f"- **Orientation Overhead:** {rep.orientation_tool_calls_before_first_edit} calls before first code edit",
        f"- **Failed Commands:** {rep.failed_commands_count}",
    ]
    if rep.models_used:
        lines.append(f"- **AI Model Selection:** {', '.join(rep.models_used)}")
    lines.append("")

    lines.append("### Tool Distribution")
    for tool, freq in sorted(rep.tool_frequencies.items(), key=lambda item: item[1], reverse=True):
        pct = (freq / rep.total_tool_calls * 100) if rep.total_tool_calls > 0 else 0
        lines.append(f"  - `{tool}`: {freq} ({pct:.1f}%)")
    lines.append("")

    if rep.top_inspected_files:
        lines.append("### Top Inspected Files")
        for stat in rep.top_inspected_files[:5]:
            name = Path(stat.file_path).name
            lines.append(f"  - `{name}`: {stat.inspection_count} views (`{stat.file_path}`)")
        lines.append("")

    lines.append("### Codebase & Test Index Utilization")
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


def parse_args(*, argv: list[str]) -> argparse.Namespace:
    """Parse command-line arguments.

    Args:
        argv: Command-line arguments list.

    Returns:
        Parsed Namespace object.
    """
    parser = argparse.ArgumentParser(
        description="Audit archived conversation logs (transcript.jsonl) for efficiency metrics and friction."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task", type=str, help="Specific task ID to analyze (e.g. TASK-119)")
    group.add_argument("--recent", type=int, help="Analyze the last N archived tasks (e.g. 5)")
    group.add_argument("--all", action="store_true", help="Analyze all archived tasks")

    parser.add_argument(
        "--archive-dir",
        type=Path,
        default=Path("docs/engineering/tasks/archive"),
        help="Directory containing task archives (default: docs/engineering/tasks/archive)",
    )
    parser.add_argument("--json", action="store_true", help="Output results as raw JSON")
    parser.add_argument("--output-file", type=Path, default=None, help="Optional output file path")

    return parser.parse_args(argv)


def _resolve_target_archives(*, args: argparse.Namespace, archive_dir: Path) -> list[Path]:
    """Resolve target archives based on CLI arguments.

    Args:
        args: Parsed CLI options.
        archive_dir: Directory holding task archives.

    Returns:
        List of target archive paths.
    """
    if args.task:
        found = find_archive_path(archive_dir=archive_dir, task_id=args.task)
        if not found:
            sys.stderr.write(f"Archive for task '{args.task}' not found in {archive_dir}\n")
            return []
        return [found]
    if args.recent:
        return get_recent_archives(archive_dir=archive_dir, count=args.recent)
    if args.all:
        return get_recent_archives(archive_dir=archive_dir, count=9999)
    return []


def main(*, argv: list[str] | None = None) -> int:
    """Main execution entry point.

    Args:
        argv: Optional list of CLI arguments (defaults to sys.argv[1:]).

    Returns:
        Process exit code (0 for success).
    """
    args = parse_args(argv=sys.argv[1:] if argv is None else argv)
    archive_dir: Path = args.archive_dir

    if not archive_dir.exists():
        sys.stderr.write(f"Archive directory not found: {archive_dir}\n")
        return 1

    targets = _resolve_target_archives(args=args, archive_dir=archive_dir)
    if not targets:
        sys.stderr.write("No matching task archives found to analyze.\n")
        return 1

    reports: list[TaskEfficiencyReport] = []
    for archive_path in targets:
        analyzer = TranscriptAnalyzer(archive_path=archive_path)
        rep = analyzer.analyze()
        if rep:
            reports.append(rep)

    if not reports:
        sys.stderr.write("No valid transcripts could be extracted from targets.\n")
        return 1

    if args.json:
        raw_data = [asdict(r) for r in reports]
        output_str = json.dumps(raw_data, indent=2)
    else:
        output_str = format_report_markdown(reports=reports)

    if args.output_file:
        args.output_file.parent.mkdir(parents=True, exist_ok=True)
        args.output_file.write_text(output_str, encoding="utf-8")
        print(f"Report saved to: {args.output_file}")
    else:
        print(output_str)

    return 0


if __name__ == "__main__":
    sys.exit(main())
