"""Unit tests for Antigravity V2 tool formats and MCP server adoption in tools.task_efficiency."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from tools.task_efficiency.parsers import TranscriptAnalyzer


def test_v2_edit_file_and_write_file_churn(tmp_path: Path) -> None:
    """Verify edit_file and write_file extract lines added, deleted, and churn properly."""
    lines = [
        {"type": "USER_INPUT", "content": "Please implement the feature."},
        {"type": "PLANNER_RESPONSE", "status": "DONE", "tool_calls": []},
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "write_file",
                    "args": {
                        "Path": "src/pacframework/sample.py",
                        "Content": "line 1\nline 2\nline 3\n",
                    },
                }
            ],
        },
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "src/pacframework/sample.py",
                        "Target": "line 2\n",
                        "Replacement": "new line 2a\nnew line 2b\nnew line 2c\n",
                    },
                }
            ],
        },
    ]

    zip_path = tmp_path / "TASK-999-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(line_entry) for line_entry in lines))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    # write_file: +3 lines, edit_file: +3 added, -1 deleted -> total: added 6, deleted 1
    assert report.lines_added == 6
    assert report.lines_deleted == 1
    assert report.net_lines_changed == 5
    assert report.modified_files_count == 1
    assert report.tool_frequencies.get("write_file") == 1
    assert report.tool_frequencies.get("edit_file") == 1


def test_v2_read_file_inspections_and_ratios(tmp_path: Path) -> None:
    """Verify read_file tracks inspected lines, file frequencies, and ratios correctly."""
    lines = [
        {"type": "USER_INPUT", "content": "Check the code."},
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "read_file",
                    "args": {
                        "Path": "src/pacframework/core/scene/scene_manager.py",
                        "StartLine": 10,
                        "EndLine": 59,
                    },
                },
                {
                    "name": "read_file",
                    "args": {
                        "Path": "docs/product/architecture/code_index.json",
                        "StartLine": 1,
                        "EndLine": 100,
                    },
                },
            ],
        },
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "write_file",
                    "args": {
                        "Path": "src/pacframework/fix.py",
                        "Content": "line 1\nline 2\n",
                    },
                }
            ],
        },
    ]

    zip_path = tmp_path / "TASK-998-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(line_entry) for line_entry in lines))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    # 50 lines (59 - 10 + 1) + 100 lines = 150 inspected lines
    assert report.inspected_lines_count == 150
    assert report.code_index_inspections == 1
    assert report.tool_frequencies.get("read_file") == 2
    assert len(report.top_inspected_files) == 2


def test_v2_mcp_ast_server_tool_tracking(tmp_path: Path) -> None:
    """Verify call_mcp_tool and direct ast_* calls are tracked under mcp_tool_calls and ast_inspections."""
    lines = [
        {"type": "USER_INPUT", "content": "Inspect symbols and implement."},
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "call_mcp_tool",
                    "args": {
                        "ServerName": "ast-inspector",
                        "ToolName": "ast_find_symbol",
                        "Arguments": {"name": "SceneManager"},
                    },
                },
                {
                    "name": "call_mcp_tool",
                    "args": {
                        "ServerName": "ast-inspector",
                        "ToolName": "ast_get_outline",
                        "Arguments": {"path": "src/pacframework/core/scene/scene_manager.py"},
                    },
                },
                {
                    "name": "ast_get_body",
                    "args": {
                        "path": "src/pacframework/core/scene/scene_manager.py",
                        "symbol": "SceneManager",
                    },
                },
                {
                    "name": "read_file",
                    "args": {
                        "Path": "src/pacframework/core/scene/scene_manager.py",
                        "StartLine": 1,
                        "EndLine": 20,
                    },
                },
            ],
        },
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "src/pacframework/core/scene/scene_manager.py",
                        "Target": "pass\n",
                        "Replacement": "return True\n",
                    },
                }
            ],
        },
    ]

    zip_path = tmp_path / "TASK-997-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(line_entry) for line_entry in lines))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.mcp_tool_calls == {
        "ast_find_symbol": 1,
        "ast_get_outline": 1,
        "ast_get_body": 1,
    }
    # 3 MCP AST inspections / 1 read_file inspection = 3.0 ratio
    assert report.ast_inspection_count == 3
    assert report.ast_to_view_ratio == 3.0


def test_v2_batched_edit_file_and_mixed_churn(tmp_path: Path) -> None:
    """Verify batched edit_file(Edits=[...]) and mixed single/batched edits compute churn and ratio."""
    lines = [
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "read_file",
                    "args": {
                        "Path": "src/pacframework/core/navigation/pathfinding.py",
                        "StartLine": 1,
                        "EndLine": 20,
                    },
                },
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "src/pacframework/core/navigation/pathfinding.py",
                        "Edits": [
                            {
                                "Target": "old_a = 1\nold_b = 2",
                                "Replacement": "new_a = 1\nnew_b = 2\nnew_c = 3\nnew_d = 4",
                            },
                            {
                                "Target": "old_x = 0",
                                "Replacement": "new_x = 10\nnew_y = 20",
                            },
                        ],
                    },
                },
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "src/pacframework/core/navigation/pathfinding.py",
                        "Target": "return None",
                        "Replacement": "return path\n# done",
                    },
                },
            ],
        },
    ]

    zip_path = tmp_path / "TASK-996-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(line_entry) for line_entry in lines))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    # Batched edit: +4/-2 and +2/-1 -> +6/-3; single edit: +2/-1 -> total +8/-4
    assert report.lines_added == 8
    assert report.lines_deleted == 4
    assert report.net_lines_changed == 4
    # 20 viewed lines / 12 total churn (8 added + 4 deleted) = 1.7 read-to-write ratio
    assert report.read_to_write_ratio == 1.7


def test_v2_prefers_transcript_full_jsonl_over_truncated_compact_transcript(tmp_path: Path) -> None:
    """Verify TranscriptAnalyzer reads untruncated transcript_full.jsonl when both exist in archive."""
    compact_lines = [
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "src/pacframework/example.py",
                        "Edits": '[{"Target":"a","Replacement":"truncated...',
                    },
                }
            ],
        }
    ]
    full_lines = [
        {
            "type": "PLANNER_RESPONSE",
            "status": "DONE",
            "tool_calls": [
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "src/pacframework/example.py",
                        "Edits": [
                            {"Target": "old1\nold2", "Replacement": "new1\nnew2\nnew3\nnew4"},
                        ],
                    },
                }
            ],
        }
    ]

    zip_path = tmp_path / "TASK-995-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(line_entry) for line_entry in compact_lines))
        zf.writestr("transcript_full.jsonl", "\n".join(json.dumps(line_entry) for line_entry in full_lines))

    report = TranscriptAnalyzer(archive_path=zip_path).analyze()
    assert report is not None
    assert report.lines_added == 4
    assert report.lines_deleted == 2
