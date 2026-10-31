"""Unit tests verifying scoped file re-edit metrics across git commit windows."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

from tests.support.paths import REPO_ROOT

SKILL_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "analyze-task-efficiency" / "scripts"
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

from tools.task_efficiency.parsers import TranscriptAnalyzer  # ruff: ignore[module-import-not-at-top-of-file]


def _build_log_zip(*, tmp_path: Path, steps: list[dict[str, object]]) -> Path:
    """Helper creating a temporary zip archive with transcript.jsonl."""
    zip_path = tmp_path / "TASK-TEST-logs.zip"
    content = "\n".join(json.dumps(s) for s in steps)
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", content)
    return zip_path


def test_multi_commit_progression_does_not_count_as_re_edit(tmp_path: Path) -> None:
    """Verifies that editing the same file across separate commit windows is NOT thrashing."""
    steps: list[dict[str, object]] = [
        # Turn 1: edit file A in WP1
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": "src/pacframework/core/scene/scene_manager.py"},
                }
            ],
        },
        # Turn 2: commit WP1
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "run_command",
                    "args": {"CommandLine": "git commit -m 'feat(scene): wp1'"},
                }
            ],
        },
        # Turn 3: edit file A in WP2
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": "src/pacframework/core/scene/scene_manager.py"},
                }
            ],
        },
        # Turn 4: commit WP2
        {
            "step_index": 3,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "run_command",
                    "args": {"CommandLine": "git commit -m 'feat(scene): wp2'"},
                }
            ],
        },
    ]

    zip_path = _build_log_zip(tmp_path=tmp_path, steps=steps)
    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.modified_files_count == 1
    assert report.re_edited_files_count == 0


def test_intra_window_multi_turn_edits_count_as_thrashing(tmp_path: Path) -> None:
    """Verifies that editing the same file across >= 2 turns in one commit window IS thrashing."""
    steps: list[dict[str, object]] = [
        # Turn 1: edit file A
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": "src/pacframework/core/scene/scene_manager.py"},
                }
            ],
        },
        # Turn 2: inspect / test
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "run_command",
                    "args": {"CommandLine": "poetry run pytest tests/"},
                }
            ],
        },
        # Turn 3: edit file A again before commit (thrashing/rework)
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": "src/pacframework/core/scene/scene_manager.py"},
                }
            ],
        },
        # Turn 4: commit
        {
            "step_index": 3,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "run_command",
                    "args": {"CommandLine": "git commit -m 'feat(scene): done'"},
                }
            ],
        },
    ]

    zip_path = _build_log_zip(tmp_path=tmp_path, steps=steps)
    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.modified_files_count == 1
    assert report.re_edited_files_count == 1


def test_failed_git_commit_does_not_reset_window(tmp_path: Path) -> None:
    """Verifies that a failed git commit command does not clear the active edit window."""
    steps: list[dict[str, object]] = [
        # Turn 1: edit file A
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": "src/pacframework/core/scene/scene_manager.py"},
                }
            ],
        },
        # Turn 2: commit fails
        {
            "step_index": 1,
            "type": "RUN_COMMAND",
            "source": "MODEL",
            "content": "The command exited with code 1.\nError: hook failed",
            "status": "ERROR",
            "tool_calls": [
                {
                    "name": "run_command",
                    "args": {"CommandLine": "git commit -m 'feat: fail'"},
                }
            ],
        },
        # Turn 3: edit file A again (still within uncommitted window)
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {"TargetFile": "src/pacframework/core/scene/scene_manager.py"},
                }
            ],
        },
    ]

    zip_path = _build_log_zip(tmp_path=tmp_path, steps=steps)
    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.re_edited_files_count == 1
