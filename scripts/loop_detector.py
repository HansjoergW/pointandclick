"""Programmatic anti-loop detector hook for Antigravity agent lifecycle.

Intercepts PreToolUse tool calls (e.g. view_file, run_command) and prevents repetitive
thrashing loops by tracking sliding window tool invocations and denying execution if an
agent spins on the same target without intervening code edits.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

# Default configuration thresholds
MAX_REPEATED_CALLS = 3
HISTORY_WINDOW_SIZE = 10

# Tools that represent genuine code modifications and should clear or reset the loop window
EDIT_TOOL_NAMES = {
    "replace_file_content",
    "multi_replace_file_content",
    "write_to_file",
}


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
    # Sanitize conversation_id for safe filenames
    safe_id = "".join(c for c in conversation_id if c.isalnum() or c in ("-", "_")) or "default"
    return root / f".tool_history_{safe_id}.json"


def _normalize_path(raw_path: str) -> str:
    """Normalize file path for cross-platform comparison."""
    clean = str(raw_path).strip("\"' \t\r\n")
    try:
        return Path(clean).resolve().as_posix().lower()
    except Exception:
        return clean.replace("\\", "/").lower()


def _extract_tool_signature(*, tool_name: str, args: dict[str, Any]) -> str:
    """Extract a canonical identity signature for a tool call to detect repetitions."""
    if tool_name == "view_file":
        raw_path = str(args.get("AbsolutePath", ""))
        norm_path = _normalize_path(raw_path)
        start_line = str(args.get("StartLine", "")).strip("\"'")
        end_line = str(args.get("EndLine", "")).strip("\"'")
        return f"view_file:{norm_path}:{start_line}:{end_line}"

    if tool_name == "run_command":
        cmd = str(args.get("CommandLine", "")).strip("\"' \t\r\n")
        return f"run_command:{cmd}"

    return f"{tool_name}:{sorted(args.items())}"


def _extract_target_key(*, tool_name: str, args: dict[str, Any]) -> str:
    """Extract high-level target resource key (e.g. file path or command base)."""
    if tool_name == "view_file":
        return f"view_file:{_normalize_path(str(args.get('AbsolutePath', '')))}"
    if tool_name == "run_command":
        return f"run_command:{str(args.get('CommandLine', '')).strip('\"\'')}"
    return tool_name


def _is_exempt_from_file_thrashing(target_path: str) -> bool:
    """Check if the target path is a markdown document or task/spec scratchpad exempt from file thrashing limit."""
    norm = target_path.replace("\\", "/").lower()
    return norm.endswith(".md") or norm.endswith(".txt") or "/docs/" in norm


def evaluate_tool_call(
    *,
    payload: dict[str, Any],
    history_file: Path | None = None,
    threshold: int = MAX_REPEATED_CALLS,
) -> dict[str, Any]:
    """Evaluate an incoming PreToolUse payload against tool history.

    Args:
        payload: JSON dictionary from PreToolUse hook stdin.
        history_file: Optional explicit path to history JSON file.
        threshold: Number of consecutive identical calls before triggering deny.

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

    # 1. If an edit tool is invoked, reset or clear repetition history
    if tool_name in EDIT_TOOL_NAMES:
        if hist_path.exists():
            try:
                hist_path.unlink()
            except OSError:
                pass
        return {"decision": "allow"}

    # 2. Only enforce anti-loop detection on view_file and run_command
    if tool_name not in ("view_file", "run_command"):
        return {"decision": "allow"}

    current_sig = _extract_tool_signature(tool_name=tool_name, args=args)
    current_target = _extract_target_key(tool_name=tool_name, args=args)

    # Load existing history: list of [sig, target_key]
    history: list[dict[str, str]] = []
    if hist_path.is_file():
        try:
            data = json.loads(hist_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                history = [item for item in data if isinstance(item, dict)]
        except Exception:
            history = []

    # Check consecutive exact matches
    consecutive_exact = 0
    for prev in reversed(history):
        if prev.get("sig") == current_sig:
            consecutive_exact += 1
        else:
            break

    # Check file/resource thrashing in recent window without edits
    recent_target_views = sum(1 for prev in history if prev.get("target") == current_target)

    raw_target_path = str(args.get("AbsolutePath", ""))
    is_exempt_thrashing = (tool_name == "view_file") and _is_exempt_from_file_thrashing(raw_target_path)

    # Trigger if exact slice is called threshold times OR non-exempt file viewed >= (threshold * 2) times without edits
    trigger_exact = consecutive_exact >= (threshold - 1)
    trigger_file_thrashing = (
        (tool_name == "view_file")
        and not is_exempt_thrashing
        and (recent_target_views >= (threshold * 2))
    )

    if trigger_exact or trigger_file_thrashing:
        target_info = str(args.get("AbsolutePath", args.get("CommandLine", "target")))
        count = (consecutive_exact + 1) if trigger_exact else (recent_target_views + 1)
        if target_info.endswith(".md") or target_info.endswith(".txt"):
            hint = "Please proceed with editing the document, update requirements/tasks, or consult the user."
        else:
            hint = "Please use targeted AST tools (inspect_ast.py), apply code edits, or request user feedback."
        reason = (
            f"[LOOP_PREVENTION_HOOK]: You have executed '{tool_name}' on '{target_info}' "
            f"{count} times without intervening code modifications. "
            f"Execution is blocked to prevent runaway loops. {hint}"
        )
        return {"decision": "deny", "reason": reason}

    # Record current call in history
    history.append({"sig": current_sig, "target": current_target})
    if len(history) > HISTORY_WINDOW_SIZE:
        history = history[-HISTORY_WINDOW_SIZE:]

    try:
        hist_path.write_text(json.dumps(history), encoding="utf-8")
    except OSError:
        pass

    return {"decision": "allow"}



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
        # Fallback gracefully to allow in case of hook script errors
        print(json.dumps({"decision": "allow", "reason": f"Hook fallback: {exc}"}))
        return 0


if __name__ == "__main__":
    sys.exit(main())
