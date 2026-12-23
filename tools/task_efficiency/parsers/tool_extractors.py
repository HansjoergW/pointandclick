"""Stateless tool-argument and line-churn extractors for transcript analysis."""

from __future__ import annotations

import json
from typing import Any

EDIT_TOOLS: frozenset[str] = frozenset(
    {
        "write_to_file",
        "replace_file_content",
        "multi_replace_file_content",
        "write_file",
        "edit_file",
    }
)
VIEW_TOOLS: frozenset[str] = frozenset({"view_file", "read_file"})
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
        "ast_get_map",
        "ast_get_modules",
        "ast_get_imports",
        "ast_get_test_func",
    }
)


def clean_arg_value(*, value: Any) -> str:
    """Normalize argument value string by stripping outer quotes and escaping.

    Args:
        value: Raw argument value from transcript jsonl.

    Returns:
        Cleaned string value.
    """
    if not isinstance(value, str):
        return str(value)
    val = value.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    return val.replace("\\\\", "/").replace("\\", "/")


def is_source_or_test_file(*, path: str) -> bool:
    """Check if target path represents a code source, tooling, game source, or test file.

    Args:
        path: Path string from tool call argument.

    Returns:
        True if the file is part of src, tests, tools, or demo_game source directories.
    """
    clean_p = clean_arg_value(value=path).replace("\\", "/").lower()
    return any(
        clean_p.startswith(p) or f"/{p}" in clean_p
        for p in ("src/", "tests/", "tools/", "demo_game/src/", "demo_game/tests/")
    )


def extract_target_file(*, call_args: dict[str, Any]) -> str:
    """Extract normalized file path from tool arguments across V1 and V2 tool schemas.

    Args:
        call_args: Arguments dictionary of tool call.

    Returns:
        Cleaned, forward-slash normalized file path string.
    """
    raw_path = call_args.get("Path") or call_args.get("TargetFile") or call_args.get("AbsolutePath") or ""
    return clean_arg_value(value=raw_path)


def count_lines_in_text(*, text: str) -> int:
    """Count lines in a text snippet, normalizing outer quotes and escaped newlines.

    Args:
        text: Text snippet.

    Returns:
        Line count.
    """
    if not text:
        return 0
    val = text
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    # Unescape escaped newlines commonly found in serialized JSON tool calls
    if "\\n" in val or "\\r" in val:
        val = val.replace("\\r\\n", "\n").replace("\\r", "\n").replace("\\n", "\n")
    return len(val.splitlines())


def _parse_batched_entries(*, entries: Any) -> list[Any] | None:
    """Normalize a batched edits argument from a list or JSON-encoded string."""
    if isinstance(entries, list):
        return entries
    if isinstance(entries, str) and entries:
        try:
            parsed = json.loads(entries)
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, list) else None
    return None


def _extract_batched_entries_churn(
    *,
    entries: list[Any],
    target_key: str,
    replacement_key: str,
) -> tuple[int, int]:
    """Sum added and deleted lines across a list of target/replacement dict entries.

    Args:
        entries: Parsed list of edit dicts.
        target_key: Key name for the replaced text.
        replacement_key: Key name for the replacement text.

    Returns:
        Tuple of (lines_added, lines_deleted).
    """
    total_added = 0
    total_deleted = 0
    for entry in entries:
        if isinstance(entry, dict):
            target = str(entry.get(target_key) or "")
            replacement = str(entry.get(replacement_key) or "")
            total_deleted += count_lines_in_text(text=target)
            total_added += count_lines_in_text(text=replacement)
    return total_added, total_deleted


def extract_edit_churn(
    *,
    call_name: str,
    call_args: dict[str, Any],
) -> tuple[int, int]:
    """Extract lines added and deleted from an edit tool call.

    Supports legacy V1 tools (`replace_file_content`, `multi_replace_file_content`,
    `write_to_file`) and V2 tools (`edit_file` with single `Target`/`Replacement`
    or batched `Edits`, and `write_file`).

    Args:
        call_name: Name of the tool invoked.
        call_args: Arguments dictionary of the tool call.

    Returns:
        Tuple of (lines_added, lines_deleted).
    """
    if call_name == "replace_file_content":
        target = str(call_args.get("TargetContent") or "")
        replacement = str(call_args.get("ReplacementContent") or "")
        return count_lines_in_text(text=replacement), count_lines_in_text(text=target)

    if call_name == "multi_replace_file_content":
        chunks = _parse_batched_entries(entries=call_args.get("ReplacementChunks"))
        if not chunks:
            return 0, 0
        return _extract_batched_entries_churn(
            entries=chunks,
            target_key="TargetContent",
            replacement_key="ReplacementContent",
        )

    if call_name == "write_to_file":
        code = str(call_args.get("CodeContent") or "")
        return count_lines_in_text(text=code), 0

    if call_name == "edit_file":
        parsed_edits = _parse_batched_entries(entries=call_args.get("Edits"))
        if parsed_edits:
            return _extract_batched_entries_churn(
                entries=parsed_edits,
                target_key="Target",
                replacement_key="Replacement",
            )
        target = str(call_args.get("Target") or "")
        replacement = str(call_args.get("Replacement") or "")
        return count_lines_in_text(text=replacement), count_lines_in_text(text=target)

    if call_name == "write_file":
        content = str(call_args.get("Content") or "")
        return count_lines_in_text(text=content), 0

    return 0, 0


def estimate_viewed_lines(*, call_args: dict[str, Any]) -> int:
    """Estimate lines viewed in a `view_file` or `read_file` call.

    Args:
        call_args: Arguments dict of the view/read tool call.

    Returns:
        Estimated line count viewed.
    """
    start = call_args.get("StartLine")
    end = call_args.get("EndLine")
    if start is not None and end is not None:
        try:
            s = int(start)
            e = int(end)
            if e >= s:
                return e - s + 1
        except (ValueError, TypeError):
            pass
    return 50  # Default heuristic slice if unspecific
