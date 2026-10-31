"""Common extraction helpers, patterns, and constants for log parsers."""

from __future__ import annotations

import re
from re import Pattern
from typing import Any

USER_IMPL_TRANSITION_PATTERN: Pattern[str] = re.compile(
    r"(?:/implement-task|\bimplement(?:iere|ation|\b)|start implementation|\bgo\b|\blos\b|\bstart\b)",
    re.IGNORECASE,
)
TASK_STATUS_IN_PROGRESS_PATTERN: Pattern[str] = re.compile(
    r"status:\s*in_progress",
    re.IGNORECASE,
)
GIT_COMMIT_PATTERN: Pattern[str] = re.compile(
    r"\bgit\s+commit\b",
    re.IGNORECASE,
)

EDIT_TOOLS: frozenset[str] = frozenset(
    {
        # Legacy V1 edit tools
        "write_to_file",
        "replace_file_content",
        "multi_replace_file_content",
        # Modern Antigravity V2 edit tools
        "write_file",
        "edit_file",
    }
)

VIEW_TOOLS: frozenset[str] = frozenset(
    {
        # Legacy V1 inspection tools
        "view_file",
        # Modern Antigravity V2 inspection tools
        "read_file",
    }
)

AST_MCP_TOOLS: frozenset[str] = frozenset(
    {
        "ast_find_symbol",
        "ast_get_outline",
        "ast_get_signature",
        "ast_get_body",
        "ast_get_callers",
        "ast_get_subclasses",
        "ast_get_impact",
        "ast_find_tests",
    }
)


def clean_arg_value(*, value: Any) -> str:
    """Normalize argument value string by stripping outer quotes and escaping."""
    if not isinstance(value, str):
        return str(value)
    val = value.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    return val.replace("\\\\", "/").replace("\\", "/")


def is_source_or_test_file(*, path: str) -> bool:
    """Check if target path represents a code source, game source, or test file."""
    clean_p = clean_arg_value(value=path).replace("\\", "/").lower()
    return any(clean_p.startswith(p) or f"/{p}" in clean_p for p in ("src/", "tests/", "demo_game/src/", "demo_game/tests/"))


def extract_target_file(*, call_args: dict[str, Any]) -> str:
    """Extract normalized file path from tool arguments across V1 and V2 tool schemas."""
    raw_path = call_args.get("Path") or call_args.get("TargetFile") or call_args.get("AbsolutePath") or ""
    return clean_arg_value(value=raw_path)


def count_lines_in_text(*, text: str) -> int:
    """Count non-empty lines or total lines in snippet, normalizing escaped newlines."""
    if not text:
        return 0
    val = text
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    if "\\n" in val or "\\r" in val:
        val = val.replace("\\r\\n", "\n").replace("\\r", "\n").replace("\\n", "\n")
    return len(val.splitlines())


def extract_edit_churn(*, call_name: str, call_args: dict[str, Any]) -> tuple[int, int]:
    """Extract lines added and deleted from an edit tool call."""
    if call_name == "replace_file_content":
        target = str(call_args.get("TargetContent", ""))
        replacement = str(call_args.get("ReplacementContent", ""))
        deleted = count_lines_in_text(text=target)
        added = count_lines_in_text(text=replacement)
        return added, deleted

    if call_name == "multi_replace_file_content":
        chunks = call_args.get("ReplacementChunks", [])
        total_added = 0
        total_deleted = 0
        if isinstance(chunks, list):
            for chunk in chunks:
                if isinstance(chunk, dict):
                    target = str(chunk.get("TargetContent", ""))
                    replacement = str(chunk.get("ReplacementContent", ""))
                    total_deleted += count_lines_in_text(text=target)
                    total_added += count_lines_in_text(text=replacement)
        return total_added, total_deleted

    if call_name == "write_to_file":
        code = str(call_args.get("CodeContent", ""))
        added = count_lines_in_text(text=code)
        return added, 0

    if call_name == "edit_file":
        target = str(call_args.get("Target", ""))
        replacement = str(call_args.get("Replacement", ""))
        deleted = count_lines_in_text(text=target)
        added = count_lines_in_text(text=replacement)
        return added, deleted

    if call_name == "write_file":
        content = str(call_args.get("Content", ""))
        added = count_lines_in_text(text=content)
        return added, 0

    return 0, 0


def estimate_viewed_lines(*, call_args: dict[str, Any]) -> int:
    """Estimate lines viewed in a view_file / read_file call."""
    start = call_args.get("StartLine")
    end = call_args.get("EndLine")
    if start is not None and end is not None:
        try:
            return max(1, int(end) - int(start) + 1)
        except (ValueError, TypeError):
            pass
    return 100
