"""Unit tests for code churn, ratios, and precision metrics in analyze-task-efficiency."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from tools.task_efficiency.parsers import TranscriptAnalyzer
from tools.task_efficiency.renderers.formatters import format_report_markdown


def test_code_churn_and_precision_metrics(tmp_path: Path) -> None:
    """Verifies that code churn (added, deleted), ratios, and re-edit counts are accurately extracted."""
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {
                        "AbsolutePath": "src/pacframework/foo.py",
                        "StartLine": 1,
                        "EndLine": 100,
                    },
                },
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/foo.py",
                        "TargetContent": "line 1\nline 2",
                        "ReplacementContent": "line 1 modified\nline 2 modified\nline 3 added",
                    },
                },
            ],
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "multi_replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/bar.py",
                        "ReplacementChunks": [
                            {
                                "TargetContent": "old 1\nold 2\nold 3",
                                "ReplacementContent": "new 1",
                            },
                            {
                                "TargetContent": "old 4",
                                "ReplacementContent": "new 4\nnew 5",
                            },
                        ],
                    },
                },
            ],
        },
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/foo.py",
                        "TargetContent": "another line",
                        "ReplacementContent": "another replaced line",
                    },
                },
                {
                    "name": "write_to_file",
                    "args": {
                        "TargetFile": "src/pacframework/baz.py",
                        "CodeContent": "def hello():\n    return 'world'\n",
                    },
                },
            ],
        },
    ]

    zip_path = tmp_path / "TASK-775-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    # foo.py: 3 added, 2 deleted (chunk 1) + 1 added, 1 deleted (chunk 2) = 4 added, 3 deleted
    # bar.py: 1 added, 3 deleted (chunk 1) + 2 added, 1 deleted (chunk 2) = 3 added, 4 deleted
    # baz.py: 2 added, 0 deleted
    # Total added = 4 + 3 + 2 = 9
    # Total deleted = 3 + 4 + 0 = 7
    assert report.lines_added == 9
    assert report.lines_deleted == 7
    assert report.net_lines_changed == 2
    assert report.modified_files_count == 3

    # foo.py edited in step 0 (planner turn 1) and step 2 (planner turn 3) -> re-edited
    assert report.re_edited_files_count == 1

    # Inspected lines: 1 view_file with StartLine 1 and EndLine 100 = 100 lines
    assert report.inspected_lines_count == 100

    # Total churn = 9 + 7 = 16
    # read_to_write_ratio = 100 / 16 = 6.2
    assert report.read_to_write_ratio == 6.2

    # Total tools = 5 (1 view_file + 2 replace + 1 multi_replace + 1 write_to_file)
    # effort_to_churn_ratio = (5 / 16) * 100 = 31.2
    assert report.effort_to_churn_ratio == 31.2


def test_zero_churn_and_failed_edits_safety(tmp_path: Path) -> None:
    """Verifies that zero churn does not cause ZeroDivisionError and failed edits are counted."""
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "status": "ERROR",
            "content": "Error invalid tool call: TargetContent not found",
            "tool_calls": [
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/not_found.py",
                        "TargetContent": "missing",
                        "ReplacementContent": "new",
                    },
                }
            ],
        },
        {
            "step_index": 1,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "src/pacframework/foo.py"},
                }
            ],
        },
    ]

    zip_path = tmp_path / "TASK-774-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.failed_edits_count == 1
    # Check that ratios handle zero churn safely:
    assert report.lines_added == 1
    assert report.lines_deleted == 1

    # Format check in markdown
    md = format_report_markdown(reports=[report])
    assert "### Code Churn & Precision" in md
    assert "**Line Churn:** +1 / -1" in md
    assert "**Failed Edits:** 1 failed modification calls" in md


def test_escaped_newlines_churn(tmp_path: Path) -> None:
    """Verifies that literal escaped newlines (\\n) in tool arguments are properly counted as multiple lines."""
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "write_to_file",
                    "args": {
                        "TargetFile": "src/pacframework/hello.py",
                        # Serialized string containing literal backslash-n
                        "CodeContent": '"line 1\\nline 2\\nline 3\\nline 4\\n"',
                    },
                },
                {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "src/pacframework/hello.py",
                        "TargetContent": '"line 2\\nline 3"',
                        "ReplacementContent": '"line 2 modified\\nline 3 modified\\nline 3.5 added"',
                    },
                },
            ],
        },
    ]

    zip_path = tmp_path / "TASK-776-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    # write_to_file: 4 lines added
    # replace_file_content: 2 deleted, 3 added
    # Total added = 4 + 3 = 7, deleted = 2
    assert report.lines_added == 7
    assert report.lines_deleted == 2
    assert report.net_lines_changed == 5


def test_extract_edit_churn_batched_and_malformed_edits() -> None:
    """Verify extract_edit_churn handles batched Edits, empty Edits, and malformed entries safely."""
    from tools.task_efficiency.parsers.tool_extractors import extract_edit_churn

    # Batched Edits with mixed valid and malformed entries
    added, deleted = extract_edit_churn(
        call_name="edit_file",
        call_args={
            "Path": "src/example.py",
            "Edits": [
                {"Target": "a\nb", "Replacement": "c\nd\ne"},
                "not-a-dict",
                None,
                {"Target": None, "Replacement": "only_added"},
                {"Target": "only_deleted", "Replacement": ""},
            ],
        },
    )
    assert added == 4
    assert deleted == 3

    # Empty Edits falls back to top-level Target/Replacement
    added_fb, deleted_fb = extract_edit_churn(
        call_name="edit_file",
        call_args={"Path": "src/example.py", "Edits": [], "Target": "x", "Replacement": "y\nz"},
    )
    assert added_fb == 2
    assert deleted_fb == 1

    # Empty Edits without Target/Replacement returns (0, 0)
    assert extract_edit_churn(call_name="edit_file", call_args={"Path": "src/example.py", "Edits": []}) == (0, 0)

    # JSON-stringified Edits (compact transcript.jsonl format)
    json_edits = json.dumps([{"Target": "old1\nold2", "Replacement": "new1\nnew2\nnew3"}])
    assert extract_edit_churn(call_name="edit_file", call_args={"Path": "src/example.py", "Edits": json_edits}) == (
        3,
        2,
    )

    # JSON-stringified empty Edits ("[]") falls back to top-level Target/Replacement
    assert extract_edit_churn(
        call_name="edit_file",
        call_args={"Path": "src/example.py", "Edits": "[]", "Target": "x", "Replacement": "y\nz"},
    ) == (2, 1)

    # Truncated/invalid JSON string Edits returns (0, 0) without raising
    assert extract_edit_churn(call_name="edit_file", call_args={"Path": "src/example.py", "Edits": "[{invalid"}) == (
        0,
        0,
    )
