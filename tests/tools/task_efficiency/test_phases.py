"""Unit tests for preparation vs. implementation phase detection in TranscriptAnalyzer."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from tools.task_efficiency.parsers import TranscriptAnalyzer, is_source_or_test_file


def test_is_source_or_test_file() -> None:
    """Verifies path categorization for source, tests, and standalone game project vs docs."""
    game_prefix = "demo" + "_game"
    assert is_source_or_test_file(path="src/pacframework/core/scene/scene_manager.py") is True
    assert is_source_or_test_file(path="tests/skills/test_log_parser.py") is True
    assert is_source_or_test_file(path="tools/runqa/runner.py") is True
    assert (
        is_source_or_test_file(path="c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/event_stream.py")
        is True
    )
    assert is_source_or_test_file(path=f"{game_prefix}/src/game/main.py") is True
    assert is_source_or_test_file(path=f"{game_prefix}/tests/test_game.py") is True
    assert is_source_or_test_file(path="docs/engineering/tasks/active/TASK-175.md") is False
    assert is_source_or_test_file(path="docs/product/requirements/REQ-001.md") is False
    assert is_source_or_test_file(path="README.md") is False


def test_all_in_one_phase_transition(tmp_path: Path) -> None:
    """Verifies that an all-in-one session cleanly transitions from preparation to implementation."""
    steps = [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "Plan the task for scene designer",
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "docs/product/requirements/REQ-001.md"},
                },
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "docs/engineering/tasks/planned/TASK-200.md",
                        "TargetContent": "old",
                        "ReplacementContent": "new",
                    },
                },
                {
                    "name": "run_command",
                    "args": {"CommandLine": "git status"},
                },
            ],
        },
        {
            "step_index": 2,
            "type": "RUN_COMMAND",
            "content": "The command exited with code 1.\nError branch missing",
        },
        {
            "step_index": 3,
            "type": "USER_INPUT",
            "content": "Review looks good. Start implementation in new branch",
        },
        {
            "step_index": 4,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "src/pacframework/core/scene/scene_manager.py"},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "src/pacframework/core/scene/scene_manager.py"},
                },
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/core/scene/scene_manager.py",
                        "TargetContent": "pass",
                        "ReplacementContent": "return 42",
                    },
                },
            ],
        },
    ]

    zip_path = tmp_path / "TASK-200-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in steps))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.task_id == "TASK-200"
    assert report.prep_user_turns == 1
    assert report.impl_user_turns == 1
    assert report.prep_tool_calls == 3
    assert report.impl_tool_calls == 3
    assert report.prep_orientation_calls == 3
    # In implementation: 2 views before first source edit = 2
    assert report.impl_orientation_calls == 2
    assert report.orientation_tool_calls_before_first_edit == 2
    assert report.prep_failed_commands_count == 1
    assert report.impl_failed_commands_count == 0
    assert report.has_separate_prep_log is False


def test_companion_preparation_archive_ingestion(tmp_path: Path) -> None:
    """Verifies that separate preparation logs and main implementation logs are merged correctly."""
    prep_steps = [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "Create PRD and Task Document",
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "docs/product/architecture/module_map.md"},
                },
                {
                    "name": "write_to_file",
                    "args": {
                        "TargetFile": "docs/engineering/tasks/planned/TASK-201.md",
                        "CodeContent": "# TASK-201",
                    },
                },
            ],
        },
    ]
    prep_zip = tmp_path / "TASK-201-preparation-logs.zip"
    with zipfile.ZipFile(prep_zip, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in prep_steps))

    impl_steps = [
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "/implement-task",
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": ".agents/skills/implement-task/SKILL.md"},
                },
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/foo.py",
                        "TargetContent": "a",
                        "ReplacementContent": "b",
                    },
                },
            ],
        },
    ]
    impl_zip = tmp_path / "TASK-201-logs.zip"
    with zipfile.ZipFile(impl_zip, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in impl_steps))

    analyzer = TranscriptAnalyzer(
        archive_path=impl_zip,
        preparation_archive_path=prep_zip,
    )
    report = analyzer.analyze()

    assert report is not None
    assert report.task_id == "TASK-201"
    assert report.has_separate_prep_log is True
    assert report.prep_user_turns == 1
    assert report.impl_user_turns == 1
    assert report.prep_tool_calls == 2
    assert report.impl_tool_calls == 2
    assert report.prep_orientation_calls == 2
    assert report.impl_orientation_calls == 1
    assert report.orientation_tool_calls_before_first_edit == 1
