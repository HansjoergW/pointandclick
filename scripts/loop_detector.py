"""Programmatic anti-loop detector hook for Antigravity agent lifecycle.

Intercepts PreToolUse tool calls (e.g. view_file, read_file, run_command) and prevents repetitive
thrashing loops by tracking sliding window tool invocations, enforcing a consecutive exploration
budget (advisory at 7, hard deny at 10), and blocking execution of auxiliary scratch scripts.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

# Default configuration thresholds
MAX_REPEATED_CALLS = 3
HISTORY_WINDOW_SIZE = 15
EXPLORATION_ADVISORY_THRESHOLD = 7
EXPLORATION_DENY_THRESHOLD = 10

# Tools that represent genuine code modifications and should clear or reset the loop window
EDIT_TOOL_NAMES = {
    "replace_file_content",
    "multi_replace_file_content",
    "write_to_file",
    "edit_file",
    "write_file",
}

_SCRATCH_CMD_PATTERN = re.compile(
    r"(?:^|[\s\"'`])(?:python[0-9.]*|poetry\s+run\s+python[0-9.]*)\s+([^\";|&><\r\n]+)",
    re.IGNORECASE,
)


def _get_history_file(
    *,
    conversation_id: str,
    base_dir: Path | None = None,
    workspace_paths: list[str] | None = None,
) -> Path:
    """Determine transient history file path for a given conversation ID."""
    if base_dir is not None:
        root = base_dir
    elif os.environ.get("TOOL_HISTORY_DIR"):
        root = Path(os.environ["TOOL_HISTORY_DIR"])
    elif workspace_paths and len(workspace_paths) > 0:
        root = Path(workspace_paths[0]) / "build"
    elif Path.cwd().name == ".agents":
        root = Path.cwd().parent / "build"
    else:
        root = Path.cwd() / "build"
    root.mkdir(parents=True, exist_ok=True)
    safe_id = "".join(c for c in conversation_id if c.isalnum() or c in ("-", "_")) or "default"
    return root / f".tool_history_{safe_id}.json"


def _normalize_path(raw_path: str) -> str:
    """Normalize file path for cross-platform comparison."""
    clean = str(raw_path).strip("\"' \t\r\n")
    try:
        return Path(clean).resolve().as_posix().lower()
    except Exception:
        return clean.replace("\\", "/").lower()


def _is_scratch_script_command(command_line: str) -> bool:
    """Detect whether a command attempts to execute an auxiliary scratch script."""
    cmd_clean = command_line.strip().replace("\\", "/").lower()
    if "/scratch/" in cmd_clean or "scratch/" in cmd_clean or "/.gemini/" in cmd_clean:
        return True
    match = _SCRATCH_CMD_PATTERN.search(command_line)
    if not match:
        return False
    arg = match.group(1).strip().replace("\\", "/").lower()
    filename = arg.split("/")[-1]
    return (
        filename.startswith(("scratch_", "repro_", "tmp_")) and filename.endswith(".py")
    ) or ("/scratch/" in arg or arg.startswith("scratch/"))


def _extract_tool_signature(*, tool_name: str, args: dict[str, Any]) -> str:
    """Extract a canonical identity signature for a tool call to detect repetitions."""
    if tool_name in ("view_file", "read_file"):
        raw_path = str(args.get("AbsolutePath") or args.get("Path", ""))
        norm_path = _normalize_path(raw_path)
        start_line = str(args.get("StartLine", "")).strip("\"'")
        end_line = str(args.get("EndLine", "")).strip("\"'")
        return f"{tool_name}:{norm_path}:{start_line}:{end_line}"

    if tool_name == "run_command":
        cmd = str(args.get("CommandLine", "")).strip("\"' \t\r\n")
        return f"run_command:{cmd}"

    return f"{tool_name}:{sorted(args.items())}"


def _extract_target_key(*, tool_name: str, args: dict[str, Any]) -> str:
    """Extract high-level target resource key (e.g. file path or command base)."""
    if tool_name in ("view_file", "read_file"):
        raw_path = str(args.get("AbsolutePath") or args.get("Path", ""))
        return f"{tool_name}:{_normalize_path(raw_path)}"
    if tool_name == "run_command":
        return f"run_command:{str(args.get('CommandLine', '')).strip('\"\'')}"
    return tool_name


def _has_active_implementation_task(*, workspace_paths: list[str] | None = None) -> bool:
    """Check if there is an active implementation task under docs/engineering/tasks/active/."""
    try:
        if workspace_paths and len(workspace_paths) > 0:
            root = Path(workspace_paths[0])
        elif Path.cwd().name == ".agents":
            root = Path.cwd().parent
        else:
            root = Path.cwd()
        active_dir = root / "docs" / "engineering" / "tasks" / "active"
        if not active_dir.is_dir():
            return False
        for f in active_dir.iterdir():
            if f.is_file() and f.name.endswith(".md") and not f.name.startswith("."):
                return True
    except Exception:
        pass
    return False


def _is_exempt_from_exploration_budget(*, tool_name: str, args: dict[str, Any]) -> bool:
    """Check if an operation is exempt from the consecutive non-edit exploration budget.

    Exemptions include:
    - Reading documentation, tasks, specifications, or notes (.md, .txt, /docs/)
    - AST inspection navigation commands (inspect_ast.py)
    - Git status/log/diff inspection commands
    - Test execution commands (pytest, run_qa.py)
    """
    if tool_name in ("view_file", "read_file"):
        raw_path = str(args.get("AbsolutePath") or args.get("Path", "")).replace("\\", "/").lower()
        if raw_path.endswith((".md", ".txt", ".json")) or "/docs/" in raw_path or ".agents" in raw_path:
            return True
        return False

    if tool_name == "run_command":
        cmd_raw = str(args.get("CommandLine", "")).lower()
        if (
            "pytest" in cmd_raw
            or "run_qa.py" in cmd_raw
            or "inspect_ast.py" in cmd_raw
            or "check_spec_drift.py" in cmd_raw
            or cmd_raw.strip().startswith(("git status", "git diff", "git log", "git branch"))
        ):
            return True
        return False

    return False


def _is_exempt_from_file_thrashing(target_path: str) -> bool:
    """Check if the target path is a markdown/text document exempt from file thrashing limit."""
    norm = target_path.replace("\\", "/").lower()
    return norm.endswith(".md") or norm.endswith(".txt") or "/docs/" in norm


def _is_python_file(target_path: str) -> bool:
    """Check if the target path is a Python file under project source or tests."""
    return target_path.replace("\\", "/").lower().endswith(".py")


_AST_CLI_TO_MCP_MAP: dict[str, str] = {
    "find": "ast_find_symbol",
    "symbol": "ast_find_symbol",
    "outline": "ast_get_outline",
    "signature": "ast_get_signature",
    "body": "ast_get_body",
    "callers": "ast_get_callers",
    "subclasses": "ast_get_subclasses",
    "impact": "ast_get_impact",
    "tests": "ast_find_tests",
    "map": "ast_get_map",
    "modules": "ast_get_modules",
    "imports": "ast_get_imports",
    "test-func": "ast_get_test_func",
}

_AST_CLI_SUBCOMMAND_PATTERN = re.compile(r"inspect_ast\.py\s+([a-z-]+)", re.IGNORECASE)


def _check_ast_cli_advisory(*, cmd_line: str) -> str | None:
    """Return a non-blocking advisory when a shell command invokes inspect_ast.py CLI."""
    if "inspect_ast.py" not in cmd_line.lower():
        return None
    match = _AST_CLI_SUBCOMMAND_PATTERN.search(cmd_line)
    subcommand = match.group(1).lower() if match else ""
    mcp_tool = _AST_CLI_TO_MCP_MAP.get(subcommand, "ast_find_symbol")
    return (
        f"[ADVISORY: PREFER_AST_MCP] Avoid spawning inspect_ast.py CLI subprocesses. "
        f"Call the native MCP tool directly instead: "
        f"call_mcp_tool(ServerName='ast-inspector', ToolName='{mcp_tool}', Arguments={{...}})."
    )


def _check_broad_view_advisory(raw_target_path: str, args: dict[str, Any]) -> str | None:
    """Check if a view/read call on a large Python file is overly broad (>100 lines)."""
    if not _is_python_file(raw_target_path):
        return None

    target = Path(raw_target_path)
    if not target.is_file():
        return None

    try:
        total_lines = len(target.read_text(encoding="utf-8", errors="replace").splitlines())
    except Exception:
        return None

    if total_lines <= 120:
        return None

    start_raw = args.get("StartLine")
    end_raw = args.get("EndLine")

    if start_raw is None or end_raw is None:
        return (
            f"[ADVISORY: BROAD_VIEW] Full file inspection requested on large Python file ({total_lines} LOC). "
            "If mapping architecture or symbols, consider native ast-inspector MCP tools: "
            "call_mcp_tool(ServerName='ast-inspector', ToolName='ast_get_map'/'ast_find_symbol'/'ast_get_outline', ...)."
        )

    try:
        span = int(end_raw) - int(start_raw) + 1
        if span > 100:
            return (
                f"[ADVISORY: BROAD_VIEW] Broad line slice ({span} lines) requested on large Python file. "
                "Consider querying specific definitions or bodies directly via ast-inspector MCP: "
                "call_mcp_tool(ServerName='ast-inspector', ToolName='ast_get_body', Arguments={'path': ..., 'symbol': ...})."
            )
    except (ValueError, TypeError):
        pass

    return None


def evaluate_tool_call(
    *,
    payload: dict[str, Any],
    history_file: Path | None = None,
    threshold: int = MAX_REPEATED_CALLS,
    exploration_advisory_threshold: int = EXPLORATION_ADVISORY_THRESHOLD,
    exploration_deny_threshold: int = EXPLORATION_DENY_THRESHOLD,
) -> dict[str, Any]:
    """Evaluate an incoming PreToolUse payload against tool history and exploration guardrails.

    Args:
        payload: JSON dictionary from PreToolUse hook stdin.
        history_file: Optional explicit path to history JSON file.
        threshold: Number of consecutive identical calls before triggering deny.
        exploration_advisory_threshold: Consecutive non-edit calls triggering advisory.
        exploration_deny_threshold: Consecutive non-edit calls triggering hard intervention.

    Returns:
        Hook response dictionary: {"decision": "allow" | "deny", "reason": ...}
    """
    tool_call = payload.get("toolCall", {})
    if not isinstance(tool_call, dict):
        return {"decision": "allow"}

    tool_name = str(tool_call.get("name", "")).strip()
    args = tool_call.get("args", {})
    if not isinstance(args, dict):
        args = {}

    conversation_id = str(payload.get("conversationId", "default"))
    workspace_paths = payload.get("workspacePaths")
    if not isinstance(workspace_paths, list):
        workspace_paths = None

    hist_path = (
        history_file
        if history_file is not None
        else _get_history_file(conversation_id=conversation_id, workspace_paths=workspace_paths)
    )

    # 1. If an edit tool is invoked, reset history window and consecutive exploration count
    if tool_name in EDIT_TOOL_NAMES:
        if hist_path.exists():
            try:
                hist_path.unlink()
            except OSError:
                pass
        return {"decision": "allow"}

    # 2. Block scratch script execution immediately via run_command check
    if tool_name == "run_command":
        cmd_line = str(args.get("CommandLine", ""))
        if _is_scratch_script_command(cmd_line):
            return {
                "decision": "deny",
                "reason": (
                    "[SCRATCH_EXECUTION_BLOCKED]: Running ad-hoc scratch scripts is strictly forbidden. "
                    "Reproduce or verify faults using existing targeted pytest suites instead: "
                    "'poetry run pytest tests/path/to/test_<module>.py'."
                ),
            }

    # 3. Only track anti-loop and exploration budget on read and command tools
    if tool_name not in ("view_file", "read_file", "run_command"):
        return {"decision": "allow"}

    current_sig = _extract_tool_signature(tool_name=tool_name, args=args)
    current_target = _extract_target_key(tool_name=tool_name, args=args)

    # Load existing history: list of dicts with keys "sig", "target"
    history: list[dict[str, str]] = []
    consecutive_non_edit_calls = 0
    if hist_path.is_file():
        try:
            stored_data = json.loads(hist_path.read_text(encoding="utf-8"))
            if isinstance(stored_data, dict):
                history = stored_data.get("history", [])
                consecutive_non_edit_calls = int(stored_data.get("consecutive_non_edit", 0))
            elif isinstance(stored_data, list):
                history = [item for item in stored_data if isinstance(item, dict)]
                consecutive_non_edit_calls = len(history)
        except Exception:
            history = []
            consecutive_non_edit_calls = 0

    # Verification / test commands reset the non-edit exploration count
    if tool_name == "run_command":
        cmd_raw = str(args.get("CommandLine", "")).lower()
        if "pytest" in cmd_raw or "run_qa.py" in cmd_raw:
            consecutive_non_edit_calls = 0

    # The exploration budget is only enforced during an active implementation task
    is_active_task_mode = _has_active_implementation_task(workspace_paths=workspace_paths)

    # Check if the current call is exempt from exploration counting (docs, AST tools, git)
    is_exempt_budget = _is_exempt_from_exploration_budget(tool_name=tool_name, args=args)

    # Only increment and check exploration budget if in active task mode on non-exempt resources
    if is_active_task_mode and not is_exempt_budget:
        consecutive_non_edit_calls += 1

        # Check hard exploration gate (10 consecutive calls without an edit)
        if consecutive_non_edit_calls >= exploration_deny_threshold:
            return {
                "decision": "deny",
                "reason": (
                    f"[EXPLORATION_GATE_BLOCKED]: {consecutive_non_edit_calls} consecutive inspection/command "
                    "calls executed on source code without modifying project code or tests. Execution is halted to prevent analysis loops. "
                    "Please apply a targeted code edit or request feedback from the user."
                ),
            }

    # Check consecutive exact matches on same signature
    consecutive_exact = 0
    for prev in reversed(history):
        if prev.get("sig") == current_sig:
            consecutive_exact += 1
        else:
            break

    recent_target_views = sum(1 for prev in history if prev.get("target") == current_target)

    raw_target_path = str(args.get("AbsolutePath") or args.get("Path", ""))
    is_exempt_thrashing = (tool_name in ("view_file", "read_file")) and _is_exempt_from_file_thrashing(raw_target_path)

    trigger_exact = consecutive_exact >= (threshold - 1)
    trigger_file_thrashing = (
        (tool_name in ("view_file", "read_file"))
        and not is_exempt_thrashing
        and (recent_target_views >= (threshold * 2))
    )

    if trigger_exact or trigger_file_thrashing:
        target_info = str(args.get("AbsolutePath") or args.get("Path") or args.get("CommandLine", "target"))
        count = (consecutive_exact + 1) if trigger_exact else (recent_target_views + 1)
        hint = (
            "Please proceed with editing the document, update requirements/tasks, or consult the user."
            if target_info.endswith((".md", ".txt"))
            else "Please use native ast-inspector MCP tools (ast_get_body / ast_get_map / ast_get_impact), apply code edits, or request user feedback."
        )
        return {
            "decision": "deny",
            "reason": (
                f"[LOOP_PREVENTION_HOOK]: You have executed '{tool_name}' on '{target_info}' {count} times "
                f"without intervening code modifications. Execution is blocked to prevent runaway loops. {hint}"
            ),
        }

    # Advisories
    advisories: list[str] = []

    if tool_name == "run_command":
        ast_cli_hint = _check_ast_cli_advisory(cmd_line=str(args.get("CommandLine", "")))
        if ast_cli_hint:
            advisories.append(ast_cli_hint)

    # Exploration budget advisory (>= 7 non-edit calls on source code during active task)
    if is_active_task_mode and not is_exempt_budget and consecutive_non_edit_calls >= exploration_advisory_threshold:
        advisories.append(
            f"[ADVISORY: EXPLORATION_BUDGET] You have executed {consecutive_non_edit_calls} consecutive "
            "inspections/commands on source code without modifying code. Consider applying a targeted edit or verifying via unit tests."
        )

    if tool_name in ("view_file", "read_file"):
        broad_hint = _check_broad_view_advisory(raw_target_path, args)
        if broad_hint:
            advisories.append(broad_hint)

        if not is_exempt_thrashing and _is_python_file(raw_target_path) and recent_target_views >= threshold:
            advisories.append(
                f"[ADVISORY: MULTI_VIEW] '{Path(raw_target_path).name}' has been viewed {recent_target_views + 1} times "
                "in this session without edits. To inspect whole method bodies directly without paging, consider: "
                "call_mcp_tool(ServerName='ast-inspector', ToolName='ast_get_body', Arguments={'path': ..., 'symbol': ...}) "
                "or proceed with code modifications."
            )

    history.append({"sig": current_sig, "target": current_target})
    if len(history) > HISTORY_WINDOW_SIZE:
        history = history[-HISTORY_WINDOW_SIZE:]

    try:
        hist_path.write_text(
            json.dumps({"history": history, "consecutive_non_edit": consecutive_non_edit_calls}),
            encoding="utf-8",
            newline="\n",
        )
    except OSError:
        pass

    res: dict[str, Any] = {"decision": "allow"}
    if advisories:
        res["reason"] = "\n".join(advisories)
    return res


def main() -> int:
    """CLI entry point for hooks.json PreToolUse execution."""
    try:
        raw_input = sys.stdin.read().strip()
        if not raw_input:
            print(json.dumps({"decision": "allow"}))
            return 0

        payload = json.loads(raw_input)
        if not isinstance(payload, dict):
            print(json.dumps({"decision": "allow"}))
            return 0

        result = evaluate_tool_call(payload=payload)
        print(json.dumps(result))
        return 0
    except Exception as exc:
        print(json.dumps({"decision": "allow", "reason": f"Hook fallback: {exc}"}))
        return 0


if __name__ == "__main__":
    sys.exit(main())
