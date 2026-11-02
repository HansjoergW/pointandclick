"""Multi-tier unit tests for scratch script blocking and exploration budget guardrails.

Tests:
1. Scratch Script Blocking: Verifies that ad-hoc scratch scripts (.gemini/scratch, scratch/, repro_, tmp_)
   are blocked with diagnostic explanations.
2. Legitimate Commands: Verifies pytest, engine runners, and project tools are allowed.
3. Exploration Budget Gate: Verifies advisory at 7 calls and hard deny at 10 consecutive calls during active task.
4. Planning Exemption: Verifies that when no active task exists or when reading docs/running AST queries,
   the exploration budget is not triggered.
5. Edit Reset: Verifies that edit tools (edit_file, write_file, replace_file_content) reset the counter.
"""

from __future__ import annotations

from pathlib import Path

from scripts.loop_detector import (
    EXPLORATION_ADVISORY_THRESHOLD,
    EXPLORATION_DENY_THRESHOLD,
    _is_exempt_from_exploration_budget,
    _is_scratch_script_command,
    evaluate_tool_call,
)


def test_is_scratch_script_command_detection() -> None:
    """Verify detection of various scratch script paths and filenames."""
    # Positive matches (scratch scripts)
    assert _is_scratch_script_command("poetry run python scratch/repro.py")
    assert _is_scratch_script_command("python .gemini/scratch/debug.py")
    assert _is_scratch_script_command(r"python C:\Users\user\.gemini\antigravity\brain\123\scratch\test.py")
    assert _is_scratch_script_command("poetry run python scratch_investigate.py")
    assert _is_scratch_script_command("python repro_issue.py")
    assert _is_scratch_script_command("python tmp_fix.py")

    # Negative matches (legitimate commands)
    assert not _is_scratch_script_command("poetry run pytest tests/scripts/test_loop_detector.py")
    assert not _is_scratch_script_command("poetry run python scripts/loop_detector.py")
    assert not _is_scratch_script_command("poetry run python src/pacframework/cli/main.py")
    assert not _is_scratch_script_command("poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map")


def test_scratch_script_execution_denied(tmp_path: Path) -> None:
    """Verify that run_command payloads for scratch scripts return a deny decision."""
    hist_file = tmp_path / "scratch_hist.json"
    payload = {
        "conversationId": "test_scratch",
        "toolCall": {
            "name": "run_command",
            "args": {"CommandLine": "poetry run python scratch/reproduce_bug.py"},
        },
    }

    res = evaluate_tool_call(payload=payload, history_file=hist_file)
    assert res["decision"] == "deny"
    assert "[SCRATCH_EXECUTION_BLOCKED]" in res["reason"]


def test_exploration_budget_advisory_and_deny_during_active_task(tmp_path: Path) -> None:
    """Verify advisory triggers at 7 calls and deny triggers at 10 consecutive calls during active task."""
    workspace = tmp_path / "workspace"
    active_tasks = workspace / "docs" / "engineering" / "tasks" / "active"
    active_tasks.mkdir(parents=True, exist_ok=True)
    (active_tasks / "TASK-999-sample.md").write_text("# Active Task", encoding="utf-8")

    hist_file = tmp_path / "budget_hist.json"

    # Calls 1 to 6 should be clean allows without advisory
    for i in range(1, EXPLORATION_ADVISORY_THRESHOLD):
        payload = {
            "conversationId": "test_budget",
            "workspacePaths": [str(workspace)],
            "toolCall": {
                "name": "view_file",
                "args": {"AbsolutePath": f"src/module_{i}.py", "StartLine": 1, "EndLine": 20},
            },
        }
        res = evaluate_tool_call(payload=payload, history_file=hist_file)
        assert res["decision"] == "allow"
        assert "reason" not in res

    # Call 7 to 9 should be allowed but include advisory in reason
    for i in range(EXPLORATION_ADVISORY_THRESHOLD, EXPLORATION_DENY_THRESHOLD):
        payload = {
            "conversationId": "test_budget",
            "workspacePaths": [str(workspace)],
            "toolCall": {
                "name": "view_file",
                "args": {"AbsolutePath": f"src/module_{i}.py", "StartLine": 1, "EndLine": 20},
            },
        }
        res = evaluate_tool_call(payload=payload, history_file=hist_file)
        assert res["decision"] == "allow"
        assert "reason" in res
        assert "EXPLORATION_BUDGET" in res["reason"]

    # Call 10 should be hard denied
    payload_10 = {
        "conversationId": "test_budget",
        "workspacePaths": [str(workspace)],
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "src/module_10.py", "StartLine": 1, "EndLine": 20},
        },
    }
    res_10 = evaluate_tool_call(payload=payload_10, history_file=hist_file)
    assert res_10["decision"] == "deny"
    assert "[EXPLORATION_GATE_BLOCKED]" in res_10["reason"]


def test_exploration_budget_exempt_during_planning_phase(tmp_path: Path) -> None:
    """Verify that when no active task exists, inspection calls do not trigger the 10-call exploration gate."""
    workspace = tmp_path / "workspace_empty"
    active_tasks = workspace / "docs" / "engineering" / "tasks" / "active"
    active_tasks.mkdir(parents=True, exist_ok=True)
    # Only .gitkeep, no actual active task file
    (active_tasks / ".gitkeep").write_text("", encoding="utf-8")

    hist_file = tmp_path / "planning_hist.json"

    # Make 15 consecutive reads of different files (planning/research)
    for i in range(15):
        payload = {
            "conversationId": "test_planning",
            "workspacePaths": [str(workspace)],
            "toolCall": {
                "name": "view_file",
                "args": {"AbsolutePath": f"src/module_{i}.py", "StartLine": 1, "EndLine": 20},
            },
        }
        res = evaluate_tool_call(payload=payload, history_file=hist_file)
        # Should remain allowed without tripping exploration gate
        assert res["decision"] == "allow", f"Failed at call {i}: {res.get('reason')}"


def test_exploration_budget_exemptions_for_docs_and_ast_tools() -> None:
    """Verify that docs, ast tools, and git commands are recognized as exempt."""
    assert _is_exempt_from_exploration_budget(
        tool_name="view_file", args={"AbsolutePath": "docs/product/specs/DSN-01.md"}
    )
    assert _is_exempt_from_exploration_budget(tool_name="read_file", args={"Path": "notes.txt"})
    assert _is_exempt_from_exploration_budget(
        tool_name="run_command",
        args={"CommandLine": "poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map"},
    )
    assert _is_exempt_from_exploration_budget(tool_name="run_command", args={"CommandLine": "git status"})
    assert _is_exempt_from_exploration_budget(tool_name="run_command", args={"CommandLine": "poetry run pytest tests/"})

    # Source code inspections are NOT exempt
    assert not _is_exempt_from_exploration_budget(
        tool_name="view_file", args={"AbsolutePath": "src/pacframework/core/scene/scene_manager.py"}
    )


def test_exploration_budget_resets_on_edit_tools(tmp_path: Path) -> None:
    """Verify that edit tools (edit_file, write_file) reset the exploration counter."""
    workspace = tmp_path / "workspace_edit"
    active_tasks = workspace / "docs" / "engineering" / "tasks" / "active"
    active_tasks.mkdir(parents=True, exist_ok=True)
    (active_tasks / "TASK-999-active.md").write_text("# Active Task", encoding="utf-8")

    hist_file = tmp_path / "budget_reset_hist.json"

    # Make 8 consecutive calls (triggering advisory)
    for i in range(1, 9):
        payload = {
            "conversationId": "test_budget_reset",
            "workspacePaths": [str(workspace)],
            "toolCall": {
                "name": "view_file",
                "args": {"AbsolutePath": f"src/module_{i}.py", "StartLine": 1, "EndLine": 20},
            },
        }
        evaluate_tool_call(payload=payload, history_file=hist_file)

    # Perform an edit tool call
    edit_payload = {
        "conversationId": "test_budget_reset",
        "workspacePaths": [str(workspace)],
        "toolCall": {
            "name": "edit_file",
            "args": {"Path": "src/module_1.py", "Target": "old", "Replacement": "new"},
        },
    }
    edit_res = evaluate_tool_call(payload=edit_payload, history_file=hist_file)
    assert edit_res["decision"] == "allow"
    assert not hist_file.exists()

    # Next view should be allowed without any advisory (count reset to 1)
    next_view = {
        "conversationId": "test_budget_reset",
        "workspacePaths": [str(workspace)],
        "toolCall": {
            "name": "view_file",
            "args": {"AbsolutePath": "src/module_1.py", "StartLine": 1, "EndLine": 20},
        },
    }
    next_res = evaluate_tool_call(payload=next_view, history_file=hist_file)
    assert next_res["decision"] == "allow"
    assert "reason" not in next_res
