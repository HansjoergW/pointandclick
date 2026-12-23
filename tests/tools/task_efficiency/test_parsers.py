"""Unit tests for analyze-task-efficiency skill and log parsing functionality."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from tools.task_efficiency.cli import (
    find_archive_path,
    get_recent_archives,
    main,
)
from tools.task_efficiency.parsers import (
    TranscriptAnalyzer,
    clean_arg_value,
)
from tools.task_efficiency.renderers.formatters import format_report_markdown


@pytest.fixture
def synthetic_transcript_data() -> list[dict[str, object]]:
    """Generate synthetic steps representing a realistic conversation transcript."""
    return [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "source": "USER_EXPLICIT",
            "content": (
                "Start task implementation\n<USER_SETTINGS_CHANGE>\nThe user changed setting "
                "`Model Selection` from None to Gemini 3.8 Flash (Low).\n</USER_SETTINGS_CHANGE>"
            ),
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": '"src/pacframework/core/scene/scene_manager.py"'},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": '"src/pacframework/core/scene/scene_manager.py"'},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": '"docs/product/architecture/code_index.json"'},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": '"docs/product/architecture/test_index.json"'},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": '"docs/product/architecture/module_map.md"'},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": '".agents/skills/inspect-ast/SKILL.md"'},
                },
            ],
        },
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "run_command",
                    "args": {"CommandLine": "poetry run python scripts/inspect_ast.py --file src/foo.py"},
                },
                {
                    "name": "run_command",
                    "args": {"CommandLine": "python scripts/update_code_index.py"},
                },
                {
                    "name": "run_command",
                    "args": {"CommandLine": "poetry run python scripts/update_module_map.py"},
                },
            ],
        },
        {
            "step_index": 3,
            "type": "RUN_COMMAND",
            "source": "MODEL",
            "content": "The command exited with code 1.\nError: failure",
        },
        {
            "step_index": 4,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": '"src/pacframework/core/scene/scene_manager.py"'},
                }
            ],
        },
    ]


@pytest.fixture
def synthetic_log_zip(tmp_path: Path, synthetic_transcript_data: list[dict[str, object]]) -> Path:
    """Create a temporary zip archive containing synthetic transcript.jsonl."""
    zip_path = tmp_path / "TASK-999-logs.zip"
    lines = [json.dumps(step) for step in synthetic_transcript_data]
    content = "\n".join(lines)

    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", content)

    return zip_path


def test_clean_arg_value() -> None:
    """Verifies that argument string normalizer handles quotes and backslashes."""
    assert clean_arg_value(value='"c:\\path\\to\\file.py"') == "c:/path/to/file.py"
    assert clean_arg_value(value="'relative/path.md'") == "relative/path.md"
    assert clean_arg_value(value=123) == "123"


def test_transcript_analyzer_computes_accurate_metrics(synthetic_log_zip: Path) -> None:
    """Verifies that metrics, file counts, and tool frequencies are extracted accurately."""
    analyzer = TranscriptAnalyzer(archive_path=synthetic_log_zip)
    report = analyzer.analyze()

    assert report is not None
    assert report.task_id == "TASK-999"
    assert report.total_steps == 5
    assert report.user_turns == 1
    assert report.planner_turns == 3
    assert report.total_tool_calls == 10
    assert report.tool_frequencies.get("view_file") == 6
    assert report.tool_frequencies.get("run_command") == 3
    assert report.tool_frequencies.get("replace_file_content") == 1
    assert report.failed_commands_count == 1
    assert report.orientation_tool_calls_before_first_edit == 9
    assert report.code_index_inspections == 1
    assert report.test_index_inspections == 1
    assert report.module_map_inspections == 1
    assert report.skill_consultations == {"inspect-ast": 1}
    assert report.efficiency_script_invocations == {
        "inspect_ast.py": 1,
        "update_code_index.py": 1,
        "update_module_map.py": 1,
    }
    assert report.ast_inspection_count == 1
    assert report.ast_to_view_ratio == 0.17  # 1 ast / 6 views
    assert report.targeted_inspection_ratio == 0.67  # (1 ast + 1 code_idx + 1 test_idx + 1 map) / 6 views = 4/6
    assert report.models_used == ["Gemini 3.8 Flash (Low)"]

    # Check top inspected files
    assert len(report.top_inspected_files) == 5
    assert report.top_inspected_files[0].inspection_count == 2
    assert "scene_manager.py" in report.top_inspected_files[0].file_path


def test_transcript_analyzer_handles_missing_and_corrupt_files(tmp_path: Path) -> None:
    """Verifies graceful handling of non-existent and corrupt zip archives."""
    # Non-existent
    analyzer = TranscriptAnalyzer(archive_path=tmp_path / "does_not_exist.zip")
    assert analyzer.analyze() is None

    # Corrupt zip
    corrupt_zip = tmp_path / "corrupt.zip"
    corrupt_zip.write_bytes(b"not a valid zip file")
    analyzer_corrupt = TranscriptAnalyzer(archive_path=corrupt_zip)
    assert analyzer_corrupt.analyze() is None

    # Zip without transcript.jsonl
    empty_zip = tmp_path / "empty.zip"
    with zipfile.ZipFile(empty_zip, mode="w") as zf:
        zf.writestr("unrelated.txt", "hello")
    analyzer_empty = TranscriptAnalyzer(archive_path=empty_zip)
    assert analyzer_empty.analyze() is None


def test_find_and_get_recent_archives(tmp_path: Path) -> None:
    """Verifies archive discovery and chronological sorting by task number."""
    # Create test archives
    (tmp_path / "TASK-010-logs.zip").write_bytes(b"")
    (tmp_path / "TASK-085-logs.zip").write_bytes(b"")
    (tmp_path / "TASK-102-logs.zip").write_bytes(b"")

    # Single match lookup
    assert find_archive_path(archive_dir=tmp_path, task_id="TASK-085") == tmp_path / "TASK-085-logs.zip"
    assert find_archive_path(archive_dir=tmp_path, task_id="85") == tmp_path / "TASK-085-logs.zip"
    assert find_archive_path(archive_dir=tmp_path, task_id="TASK-999") is None

    # Recent sorting
    recent = get_recent_archives(archive_dir=tmp_path, count=2)
    assert len(recent) == 2
    assert recent[0].name == "TASK-102-logs.zip"
    assert recent[1].name == "TASK-085-logs.zip"


def test_format_report_markdown(synthetic_log_zip: Path) -> None:
    """Verifies Markdown report generator produces formatted output."""
    analyzer = TranscriptAnalyzer(archive_path=synthetic_log_zip)
    report = analyzer.analyze()
    assert report is not None

    md = format_report_markdown(reports=[report])
    assert "# Task Execution Efficiency & Audit Report" in md
    assert "## TASK-999" in md
    assert "- **AI Model Selection:** Gemini 3.8 Flash (Low)" in md
    assert "- `view_file`: 6 (60.0%)" in md
    assert "### Codebase & Test Index Utilization" in md
    assert "`module_map.md`: 1 inspections" in md
    assert "`code_index.json`: 1 inspections" in md
    assert "`test_index.json`: 1 inspections" in md
    assert "### Token Efficiency & Tooling Adoption" in md
    assert "`inspect-ast`: 1 lookups" in md
    assert "`inspect_ast.py`: 1 runs" in md
    assert "`update_module_map.py`: 1 runs" in md
    assert "- **AST-to-View Ratio:** 0.17" in md
    assert "- **Targeted Inspection Ratio:** 0.67" in md
    assert "### Top Inspected Files" in md


def test_main_cli_execution(synthetic_log_zip: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Verifies CLI execution with JSON and file output options."""
    out_file = tmp_path / "audit.json"
    exit_code = main(
        argv=[
            "--task",
            "TASK-999",
            "--archive-dir",
            str(tmp_path),
            "--json",
            "--output-file",
            str(out_file),
        ]
    )
    assert exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["task_id"] == "TASK-999"
    assert data[0]["total_steps"] == 5
    assert data[0]["skill_consultations"] == {"inspect-ast": 1}
    assert data[0]["efficiency_script_invocations"]["inspect_ast.py"] == 1
    assert data[0]["efficiency_script_invocations"]["update_module_map.py"] == 1
    assert data[0]["module_map_inspections"] == 1
    assert data[0]["ast_to_view_ratio"] == 0.17
    assert data[0]["targeted_inspection_ratio"] == 0.67


def test_token_efficiency_script_location_agnostic(tmp_path: Path) -> None:
    """Verifies that script regexes match scripts invoked from .agents/skills/ or scripts/ or bare names."""
    transcript = [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "source": "USER_EXPLICIT",
            "content": "Perform refactoring and inspection",
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "src/pacframework/core/scene/scene_manager.py"},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": ".agents/skills/refactor-symbol/SKILL.md"},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": ".agents/skills/query-task-history/SKILL.md"},
                },
                {
                    "name": "run_command",
                    "args": {
                        "CommandLine": (
                            "poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py --file src/test.py"
                        )
                    },
                },
                {
                    "name": "run_command",
                    "args": {
                        "CommandLine": (
                            "poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py "
                            "--symbol Old --new-name New"
                        )
                    },
                },
                {
                    "name": "run_command",
                    "args": {"CommandLine": "python scripts\\update_test_index.py"},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": ".agents/skills/arcade-guide/SKILL.md"},
                },
                {
                    "name": "run_command",
                    "args": {
                        "CommandLine": (
                            "poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py "
                            "arcade.draw_rect_filled"
                        )
                    },
                },
            ],
        },
    ]

    zip_path = tmp_path / "TASK-888-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.skill_consultations == {
        "refactor-symbol": 1,
        "query-task-history": 1,
        "arcade-guide": 1,
    }
    assert report.efficiency_script_invocations == {
        "inspect_ast.py": 1,
        "inspect_arcade.py": 1,
        "refactor_symbol.py": 1,
        "update_test_index.py": 1,
    }
    assert report.ast_inspection_count == 1
    # 4 total views (.agents/skills counts as view_file too)
    assert report.ast_to_view_ratio == round(1 / 4, 2)


def test_transcript_analyzer_detects_prefixed_mcp_ast_inspector_tools(tmp_path: Path) -> None:
    """Verify direct mcp_ast-inspector_ast_* tool calls populate MCP counters, AST ratio, and module_map."""
    transcript = [
        {"step_index": 0, "type": "USER_INPUT", "source": "USER", "content": "Inspect architecture"},
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {"name": "mcp_ast-inspector_ast_get_map", "args": {}},
                {"name": "mcp_ast-inspector_ast_get_body", "args": {"path": "src/a.py", "symbol": "Foo"}},
                {"name": "mcp_ast-inspector_ast_get_outline", "args": {"path": "src/b.py"}},
                {"name": "read_file", "args": {"Path": "src/a.py"}},
            ],
        },
    ]

    zip_path = tmp_path / "TASK-889-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    report = TranscriptAnalyzer(archive_path=zip_path).analyze()
    assert report is not None
    assert report.mcp_tool_calls == {"ast_get_map": 1, "ast_get_body": 1, "ast_get_outline": 1}
    assert report.ast_inspection_count == 3
    assert report.module_map_inspections == 1
    assert report.ast_to_view_ratio == 3.0


def test_merge_phase_metrics_combines_prep_and_impl_counters() -> None:
    """Verify merge_phase_metrics merges counters, preserves impl orientation, and computes modified files."""
    from collections import Counter

    from tools.task_efficiency.parsers.event_stream import TranscriptParseMetrics, merge_phase_metrics

    prep = TranscriptParseMetrics(
        total_steps=4,
        user_turns=1,
        planner_turns=2,
        tool_counter=Counter({"read_file": 2}),
        file_view_counter=Counter({"docs/a.md": 1, "docs/b.md": 1}),
        prep_tool_calls=2,
        prep_user_turns=1,
        prep_orientation_calls=2,
        impl_orientation_calls=99,  # Must not leak into merged impl_orientation_calls
        models_used=["ModelA"],
        lines_added=5,
        lines_deleted=1,
        modified_files_count=1,
        inspected_lines_count=40,
        re_edited_files_count=0,
        failed_edits_count=1,
    )
    impl = TranscriptParseMetrics(
        total_steps=6,
        user_turns=1,
        planner_turns=3,
        tool_counter=Counter({"read_file": 1, "edit_file": 2}),
        file_view_counter=Counter({"src/x.py": 1}),
        impl_tool_calls=3,
        impl_user_turns=1,
        impl_orientation_calls=1,
        models_used=["ModelB"],
        lines_added=10,
        lines_deleted=4,
        modified_files_count=2,
        inspected_lines_count=20,
        re_edited_files_count=1,
        failed_edits_count=0,
        in_implementation=True,
        first_impl_edit_encountered=True,
    )

    merged = merge_phase_metrics(prep=prep, impl=impl)
    assert merged.total_steps == 10
    assert merged.user_turns == 2
    assert merged.planner_turns == 5
    assert merged.tool_counter == Counter({"read_file": 3, "edit_file": 2})
    assert merged.prep_orientation_calls == 2
    assert merged.impl_orientation_calls == 1
    assert merged.models_used == ["ModelA", "ModelB"]
    assert merged.lines_added == 15
    assert merged.lines_deleted == 5
    assert merged.modified_files_count == 3
    assert merged.inspected_lines_count == 60
    assert merged.re_edited_files_count == 1
    assert merged.failed_edits_count == 1
    assert merged.in_implementation is True
    assert merged.first_impl_edit_encountered is True
