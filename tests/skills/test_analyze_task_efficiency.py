"""Unit tests for analyze-task-efficiency skill and log parsing functionality."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import pytest

SKILL_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "analyze-task-efficiency" / "scripts"
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

from analyze_task_efficiency import (  # ruff: ignore[module-import-not-at-top-of-file]
    TranscriptAnalyzer,
    clean_arg_value,
    find_archive_path,
    format_report_markdown,
    get_recent_archives,
    main,
)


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
            ],
        },
        {
            "step_index": 2,
            "type": "RUN_COMMAND",
            "source": "MODEL",
            "content": "The command exited with code 1.\nError: failure",
        },
        {
            "step_index": 3,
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
    assert report.total_steps == 4
    assert report.user_turns == 1
    assert report.planner_turns == 2
    assert report.total_tool_calls == 5
    assert report.tool_frequencies.get("view_file") == 4
    assert report.tool_frequencies.get("replace_file_content") == 1
    assert report.failed_commands_count == 1
    assert report.orientation_tool_calls_before_first_edit == 4
    assert report.code_index_inspections == 1
    assert report.test_index_inspections == 1
    assert report.models_used == ["Gemini 3.8 Flash (Low)"]

    # Check top inspected files
    assert len(report.top_inspected_files) == 3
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
    assert "- `view_file`: 4 (80.0%)" in md
    assert "### Codebase & Test Index Utilization" in md
    assert "`code_index.json`: 1 inspections" in md
    assert "`test_index.json`: 1 inspections" in md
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
    assert data[0]["total_steps"] == 4
