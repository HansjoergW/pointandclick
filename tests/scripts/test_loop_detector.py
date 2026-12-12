"""Multi-tier unit tests for loop_detector.py hook and real-world log replay.

Tests:
1. Subprocess Contract: Negative test (alternating / intervening edits allow) and positive test
   (repetitive same-target calls trigger 'deny').
2. Intervening Edits: Verifies edit tools clear the history window.
3. Real-World Replay: Replays actual inspection sequence from TASK-158-logs.zip to verify
   that runaway loop is caught and denied.
4. Live CLI Tier: If agy CLI binary is present in environment, exercises live CLI execution.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from scripts.loop_detector import evaluate_tool_call
from tests.support.paths import REPO_ROOT as PROJECT_ROOT


def test_loop_detector_negative_scenario(tmp_path: Path) -> None:
    """Verify that distinct file inspections or varied commands are allowed."""
    hist_file = tmp_path / "hist.json"

    call1 = {
        "conversationId": "test_neg",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "src/pacframework/core/engine/game_config.py", "StartLine": 1, "EndLine": 50},
        },
    }
    call2 = {
        "conversationId": "test_neg",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "src/pacframework/core/scene/scene_manager.py", "StartLine": 1, "EndLine": 50},
        },
    }

    res1 = evaluate_tool_call(payload=call1, history_file=hist_file, threshold=3)
    assert res1["decision"] == "allow"

    res2 = evaluate_tool_call(payload=call2, history_file=hist_file, threshold=3)
    assert res2["decision"] == "allow"


def test_loop_detector_positive_scenario_triggers_deny(tmp_path: Path) -> None:
    """Verify that 3 consecutive identical file reads trigger a deny decision."""
    hist_file = tmp_path / "hist.json"

    call = {
        "conversationId": "test_pos",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "tests/test_editor.py", "StartLine": 1, "EndLine": 50},
        },
    }

    # First call: allow
    res1 = evaluate_tool_call(payload=call, history_file=hist_file, threshold=3)
    assert res1["decision"] == "allow"

    # Second call: allow
    res2 = evaluate_tool_call(payload=call, history_file=hist_file, threshold=3)
    assert res2["decision"] == "allow"

    # Third call: TRIGGERED deny!
    res3 = evaluate_tool_call(payload=call, history_file=hist_file, threshold=3)
    assert res3["decision"] == "deny"
    assert "[LOOP_PREVENTION_HOOK]" in res3["reason"]


def test_loop_detector_resets_on_code_edit(tmp_path: Path) -> None:
    """Verify that invoking an edit tool (replace_file_content) resets the repetition window."""
    hist_file = tmp_path / "hist.json"

    view_call = {
        "conversationId": "test_reset",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "tests/test_editor.py", "StartLine": 1, "EndLine": 50},
        },
    }
    edit_call = {
        "conversationId": "test_reset",
        "toolCall": {
            "name": "replace_file_content",
            "args": {"TargetFile": "tests/test_editor.py", "ReplacementContent": "code"},
        },
    }

    # Two consecutive views
    evaluate_tool_call(payload=view_call, history_file=hist_file, threshold=3)
    evaluate_tool_call(payload=view_call, history_file=hist_file, threshold=3)

    # Edit occurs
    res_edit = evaluate_tool_call(payload=edit_call, history_file=hist_file, threshold=3)
    assert res_edit["decision"] == "allow"
    assert not hist_file.exists()

    # Next view should be allowed without triggering threshold
    res_post_edit = evaluate_tool_call(payload=view_call, history_file=hist_file, threshold=3)
    assert res_post_edit["decision"] == "allow"


def test_loop_detector_subprocess_contract(tmp_path: Path) -> None:
    """Verify that running loop_detector.py as a CLI subprocess matches stdin/stdout protocol."""
    import os

    script_path = PROJECT_ROOT / "scripts" / "loop_detector.py"
    payload = {
        "conversationId": "test_cli",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "tests/test_editor.py", "StartLine": 10, "EndLine": 30},
        },
    }

    env = os.environ.copy()
    env["TOOL_HISTORY_DIR"] = str(tmp_path)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    parsed = json.loads(result.stdout.strip())
    assert parsed.get("decision") == "allow"


def test_loop_detector_task158_logs_replay(tmp_path: Path) -> None:
    """Replay tool calls from TASK-158-logs.zip to verify loop detection on actual historical trace."""
    zip_path = PROJECT_ROOT / "docs" / "engineering" / "tasks" / "archive" / "TASK-158-logs.zip"
    if not zip_path.exists():
        return

    hist_file = tmp_path / "replay_hist.json"
    denied_count = 0

    with zipfile.ZipFile(zip_path) as z, z.open("transcript.jsonl") as f:
        for raw_line in f:
            line_str = raw_line.decode("utf-8").strip()
            if not line_str:
                continue
            try:
                step = json.loads(line_str)
            except Exception:
                continue

            tool_calls = step.get("tool_calls", [])
            if not isinstance(tool_calls, list):
                continue

            for tc in tool_calls:
                if not isinstance(tc, dict):
                    continue
                payload = {
                    "conversationId": "replay_158",
                    "toolCall": {
                        "name": tc.get("name", ""),
                        "args": tc.get("args", {}),
                    },
                }
                res = evaluate_tool_call(payload=payload, history_file=hist_file, threshold=3)
                if res.get("decision") == "deny":
                    denied_count += 1

    # Assert that during TASK-158 replay, the hook successfully intercepted the spinning loops
    assert denied_count > 0, "Loop detector should have intercepted repeated inspections in TASK-158 trace!"


def test_loop_detector_live_cli_tier_if_available() -> None:
    """Tier 3: Test live Antigravity CLI execution if available in environment."""
    agy_bin = shutil.which("agy") or shutil.which("antigravity")
    if not agy_bin:
        # CLI binary not in PATH on this platform, test passes gracefully
        return

    # In environments with agy installed, verify that the CLI binary is runnable
    res = subprocess.run([agy_bin, "--version"], capture_output=True, text=True, check=False)
    assert res.returncode == 0


def test_loop_detector_markdown_and_task_files_exempt_from_file_thrashing(tmp_path: Path) -> None:
    """Verify that viewing different slices of markdown/task documents > 6 times does not trigger thrashing."""
    hist_file = tmp_path / "task_hist.json"
    task_file = "docs/engineering/tasks/active/TASK-207-centralize-scene-object-geometry.md"

    # View 8 different slices of the task document
    for i in range(8):
        call = {
            "conversationId": "test_task_md",
            "toolCall": {
                "name": "view_file",
                "args": {
                    "AbsolutePath": task_file,
                    "StartLine": i * 10 + 1,
                    "EndLine": (i + 1) * 10,
                },
            },
        }
        res = evaluate_tool_call(payload=call, history_file=hist_file, threshold=3)
        assert res["decision"] == "allow", f"Failed at slice {i}: {res.get('reason')}"


def test_loop_detector_broad_view_advisory(tmp_path: Path) -> None:
    """Verify that unconstrained broad views on large Python files trigger advisory without blocking."""
    hist_file = tmp_path / "broad_hist.json"
    large_py = tmp_path / "large_module.py"
    large_py.write_text("\n".join([f"# line {i}" for i in range(250)]), encoding="utf-8")

    # 1. Unbounded read (omitted StartLine/EndLine)
    call_unbounded = {
        "conversationId": "test_broad",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": str(large_py)},
        },
    }
    res1 = evaluate_tool_call(payload=call_unbounded, history_file=hist_file, threshold=3)
    assert res1["decision"] == "allow"
    assert "reason" in res1
    assert "BROAD_VIEW" in res1["reason"]
    assert "ast_get_map" in res1["reason"]

    # 2. Broad slice (>100 lines)
    call_slice = {
        "conversationId": "test_broad",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": str(large_py), "StartLine": 1, "EndLine": 150},
        },
    }
    res2 = evaluate_tool_call(payload=call_slice, history_file=hist_file, threshold=3)
    assert res2["decision"] == "allow"
    assert "reason" in res2
    assert "BROAD_VIEW" in res2["reason"]
    assert "ast_get_body" in res2["reason"]

    # 3. Narrow slice (<= 80 lines) is silent
    call_narrow = {
        "conversationId": "test_broad",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": str(large_py), "StartLine": 10, "EndLine": 60},
        },
    }
    res3 = evaluate_tool_call(payload=call_narrow, history_file=hist_file, threshold=3)
    assert res3["decision"] == "allow"
    assert "reason" not in res3


def test_loop_detector_early_multi_view_advisory(tmp_path: Path) -> None:
    """Verify that viewing the same Python file 3+ times triggers an early multi-view advisory before deny."""
    hist_file = tmp_path / "multi_hist.json"
    dummy_py = tmp_path / "target_service.py"
    dummy_py.write_text("\n".join([f"# line {i}" for i in range(50)]), encoding="utf-8")

    # Perform 3 different slices on the same file
    for i in range(3):
        call = {
            "conversationId": "test_multi",
            "toolCall": {
                "name": "view_file",
                "args": {"AbsolutePath": str(dummy_py), "StartLine": i * 10 + 1, "EndLine": (i + 1) * 10},
            },
        }
        res = evaluate_tool_call(payload=call, history_file=hist_file, threshold=3)
        assert res["decision"] == "allow"
        assert "advisory" not in res

    # 4th view (recent_views == 3 >= threshold) triggers early advisory, but is still allowed
    call_4th = {
        "conversationId": "test_multi",
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": str(dummy_py), "StartLine": 35, "EndLine": 45},
        },
    }
    res4 = evaluate_tool_call(payload=call_4th, history_file=hist_file, threshold=3)
    assert res4["decision"] == "allow"
    assert "reason" in res4
    assert "MULTI_VIEW" in res4["reason"]
    assert "ast_get_body" in res4["reason"]


def test_loop_detector_ast_cli_advisory_prefers_mcp(tmp_path: Path) -> None:
    """Verify inspect_ast.py CLI commands trigger a non-blocking PREFER_AST_MCP advisory."""
    hist_file = tmp_path / "ast_cli_hist.json"

    cases = [
        ("poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find SceneManager", "ast_find_symbol"),
        ("poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map pacframework", "ast_get_map"),
        (
            "poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py modules pacdesigner.app",
            "ast_get_modules",
        ),
        (
            "poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py test-func tests/a.py test_x",
            "ast_get_test_func",
        ),
    ]
    for idx, (cmd, expected_tool) in enumerate(cases):
        call = {
            "conversationId": f"test_ast_cli_{idx}",
            "toolCall": {
                "name": "run_command",
                "args": {"CommandLine": cmd},
            },
        }
        res = evaluate_tool_call(payload=call, history_file=hist_file, threshold=3)
        assert res["decision"] == "allow"
        assert "reason" in res
        assert "PREFER_AST_MCP" in res["reason"]
        assert expected_tool in res["reason"]

    # Non-AST shell commands remain silent
    non_ast_call = {
        "conversationId": "test_ast_cli_other",
        "toolCall": {
            "name": "run_command",
            "args": {"CommandLine": "git status -sb"},
        },
    }
    res_other = evaluate_tool_call(payload=non_ast_call, history_file=hist_file, threshold=3)
    assert res_other["decision"] == "allow"
    assert "reason" not in res_other


def test_loop_detector_blocks_python_scratch_execution_but_allows_git_cleanup(tmp_path: Path) -> None:
    """Verify scratch blocking targets Python execution while allowing git inspection/cleanup."""
    hist_file = tmp_path / "scratch_hist.json"

    for idx, cmd in enumerate(
        [
            "poetry run python scratch/repro_bug.py",
            "python repro_scene.py",
            "python tmp_check.py",
        ]
    ):
        res = evaluate_tool_call(
            payload={
                "conversationId": f"s_block_{idx}",
                "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}},
            },
            history_file=hist_file,
            threshold=3,
        )
        assert res["decision"] == "deny"
        assert "SCRATCH_EXECUTION_BLOCKED" in res["reason"]

    for idx, cmd in enumerate(["git ls-files scratch/", "git rm scratch/process_images.py"]):
        res = evaluate_tool_call(
            payload={
                "conversationId": f"s_allow_{idx}",
                "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}},
            },
            history_file=hist_file,
            threshold=3,
        )
        assert res["decision"] == "allow"
