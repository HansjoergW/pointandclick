"""Additional tests for analyze-task-efficiency skill (heuristics and loops)."""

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


def test_direct_index_view_recommendations(tmp_path: Path) -> None:
    """Verifies that direct views on code_index.json and test_index.json trigger recommendations."""
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "docs/product/architecture/code_index.json"},
                },
                {
                    "name": "view_file",
                    "args": {"AbsolutePath": "docs/product/architecture/test_index.json"},
                },
            ],
        }
    ]

    zip_path = tmp_path / "TASK-777-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.code_index_inspections == 1
    assert report.test_index_inspections == 1
    assert any("inspect_ast.py find <symbol>" in r for r in report.recommendations)
    assert any("inspect_ast.py tests <target>" in r for r in report.recommendations)


def test_inspection_loop_detection(tmp_path: Path) -> None:
    """Verifies that consecutive identical view_file invocations trigger a loop warning."""
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "view_file",
                    "args": {
                        "AbsolutePath": "src/pacframework/core/scene/scene_manager.py",
                        "StartLine": 50,
                        "EndLine": 120,
                    },
                },
                {
                    "name": "view_file",
                    "args": {
                        "AbsolutePath": "src/pacframework/core/scene/scene_manager.py",
                        "StartLine": 50,
                        "EndLine": 120,
                    },
                },
                {
                    "name": "view_file",
                    "args": {
                        "AbsolutePath": "src/pacframework/core/scene/scene_manager.py",
                        "StartLine": 50,
                        "EndLine": 120,
                    },
                },
            ],
        }
    ]

    zip_path = tmp_path / "TASK-776-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert len(report.inspection_loops) == 1
    assert "Repetitive file inspection loop on 'scene_manager.py' lines 50-120" in report.inspection_loops[0]


def test_mcp_index_tools_suppress_missing_index_warnings(tmp_path: Path) -> None:
    """Verify ast-inspector MCP index calls suppress false-positive missing-index recommendations."""
    read_calls = [
        {
            "name": "read_file",
            "args": {"Path": f"src/pacframework/module_{idx}.py", "StartLine": 1, "EndLine": 40},
        }
        for idx in range(13)
    ]
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "call_mcp_tool",
                    "args": {
                        "ServerName": "ast-inspector",
                        "ToolName": "ast_find_symbol",
                        "Arguments": {"name": "SceneManager"},
                    },
                },
                *read_calls,
            ],
        }
    ]

    zip_path = tmp_path / "TASK-778-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert report.mcp_tool_calls == {"ast_find_symbol": 1}
    assert not any("without consulting architectural indexes" in r for r in report.recommendations)
    assert not any("High orientation overhead without index consultation" in r for r in report.recommendations)


def test_missing_index_warning_still_emitted_without_mcp_index_tools(tmp_path: Path) -> None:
    """Verify extensive reads without index or MCP index consultation still emit the warning."""
    read_calls = [
        {
            "name": "read_file",
            "args": {"Path": f"src/pacframework/module_{idx}.py", "StartLine": 1, "EndLine": 40},
        }
        for idx in range(8)
    ]
    transcript = [
        {
            "step_index": 0,
            "type": "PLANNER_RESPONSE",
            "source": "MODEL",
            "tool_calls": [
                {
                    "name": "call_mcp_tool",
                    "args": {
                        "ServerName": "ast-inspector",
                        "ToolName": "ast_get_body",
                        "Arguments": {"path": "src/pacframework/module_0.py", "symbol": "Foo"},
                    },
                },
                *read_calls,
            ],
        }
    ]

    zip_path = tmp_path / "TASK-779-logs.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("transcript.jsonl", "\n".join(json.dumps(s) for s in transcript))

    analyzer = TranscriptAnalyzer(archive_path=zip_path)
    report = analyzer.analyze()

    assert report is not None
    assert any("without consulting architectural indexes" in r for r in report.recommendations)
