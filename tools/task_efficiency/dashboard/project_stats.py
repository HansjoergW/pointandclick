"""Live repository snapshot collectors for the Project Health & Task Efficiency dashboard."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_FRONTMATTER_KEY_RE = re.compile(r"^(id|title|task_type|status):\s*(.+?)\s*$")
_TASK_FILENAME_RE = re.compile(r"^(TASK-\d+)")


def _count_lines_in_files(*, root: Path, suffix: str, excluded_parts: set[str] | None = None) -> tuple[int, int]:
    """Count matching files and total lines recursively under a directory.

    Args:
        root: Directory to scan recursively.
        suffix: File extension including leading dot (e.g. ``".py"`` or ``".md"``).
        excluded_parts: Relative path segments or prefixes to skip.

    Returns:
        Tuple of ``(file_count, total_lines)``.
    """
    if not root.exists():
        return (0, 0)

    excluded = excluded_parts or set()
    file_count = 0
    total_lines = 0
    for path in root.rglob(f"*{suffix}"):
        if not path.is_file():
            continue
        rel_parts = set(path.relative_to(root).parts)
        if "__pycache__" in rel_parts or (rel_parts & excluded):
            continue
        rel_posix = path.relative_to(root).as_posix()
        if any(rel_posix == ex or rel_posix.startswith(f"{ex}/") for ex in excluded):
            continue
        file_count += 1
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        total_lines += len(text.splitlines())
    return (file_count, total_lines)


def _collect_codebase_snapshot(*, repo_root: Path) -> dict[str, int]:
    """Collect live LOC and file-count breakdown across framework, designer, tests, tools, and docs.

    Args:
        repo_root: Workspace root directory.

    Returns:
        Dictionary of file counts and LOC counts per repository area.
    """
    fw_files, fw_loc = _count_lines_in_files(root=repo_root / "src" / "pacframework", suffix=".py")
    dsn_files, dsn_loc = _count_lines_in_files(root=repo_root / "src" / "pacdesigner", suffix=".py")
    test_files, test_loc = _count_lines_in_files(root=repo_root / "tests", suffix=".py")
    tools_files, tools_loc = _count_lines_in_files(root=repo_root / "tools", suffix=".py")
    docs_files, docs_loc = _count_lines_in_files(
        root=repo_root / "docs",
        suffix=".md",
        excluded_parts={"engineering/reports"},
    )
    return {
        "framework_files": fw_files,
        "framework_loc": fw_loc,
        "designer_files": dsn_files,
        "designer_loc": dsn_loc,
        "tests_files": test_files,
        "tests_loc": test_loc,
        "tools_files": tools_files,
        "tools_loc": tools_loc,
        "docs_files": docs_files,
        "docs_loc": docs_loc,
        "module_count": fw_files + dsn_files,
        "src_total_loc": fw_loc + dsn_loc,
    }


def _collect_test_suite_counts(*, repo_root: Path) -> dict[str, int]:
    """Aggregate test case counts by category from ``docs/product/architecture/test_index.json``.

    Args:
        repo_root: Workspace root directory.

    Returns:
        Dictionary with ``unit``, ``compliance``, ``e2e``, ``other``, and ``total`` test case counts.
    """
    index_path = repo_root / "docs" / "product" / "architecture" / "test_index.json"
    counts = {"unit": 0, "compliance": 0, "e2e": 0, "other": 0, "total": 0}
    if not index_path.exists():
        return counts

    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return counts

    tests_map: dict[str, Any] = payload.get("tests", {})
    for rel_path, entry in tests_map.items():
        if not isinstance(entry, dict):
            continue
        cases = entry.get("test_cases", [])
        num_cases = len(cases) if isinstance(cases, list) else 0
        if num_cases == 0:
            continue
        norm_path = rel_path.replace("\\", "/")
        compliance_rules = entry.get("compliance_rules", [])
        if norm_path.startswith("tests/functional/e2e/"):
            counts["e2e"] += num_cases
        elif (
            (isinstance(compliance_rules, list) and len(compliance_rules) > 0)
            or norm_path.startswith("tests/compliance/")
            or norm_path.startswith("tests/tools/compliance_rules/")
            or norm_path.startswith("tests/tools/ase_compliance/")
        ):
            counts["compliance"] += num_cases
        elif norm_path.startswith("tests/functional/unit/"):
            counts["unit"] += num_cases
        else:
            counts["other"] += num_cases
        counts["total"] += num_cases
    return counts


def _parse_task_markdown(*, path: Path, status: str) -> dict[str, str]:
    """Parse lightweight metadata from an active or planned task Markdown document.

    Args:
        path: Path to the ``TASK-*.md`` file.
        status: Canonical status label (``"ACTIVE"`` or ``"PLANNED"``).

    Returns:
        Dictionary with ``task_id``, ``title``, ``task_type``, ``category``, and ``status``.
    """
    match = _TASK_FILENAME_RE.match(path.name)
    task_id = match.group(1) if match else path.stem
    title = path.stem
    task_type = "GENERAL"

    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()[:30]
    except OSError:
        lines = []

    in_frontmatter = False
    for idx, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        if idx == 0 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter and stripped == "---":
            break
        if in_frontmatter:
            kv = _FRONTMATTER_KEY_RE.match(stripped)
            if kv:
                key, val = kv.group(1), kv.group(2).strip().strip('"').strip("'")
                if key == "id" and val:
                    task_id = val
                elif key == "title" and val:
                    title = val
                elif key == "task_type" and val:
                    task_type = val

    category = "harness" if task_type == "HARNESS_OPTIMIZATION" else "framework"
    return {
        "task_id": task_id,
        "title": title,
        "task_type": task_type,
        "category": category,
        "status": status,
    }


def _collect_task_backlog(*, repo_root: Path) -> dict[str, Any]:
    """Collect active, planned, and archived task summaries from ``docs/engineering/tasks/``.

    Args:
        repo_root: Workspace root directory.

    Returns:
        Dictionary with ``active_tasks``, ``planned_tasks``, and ``archived_count``.
    """
    tasks_root = repo_root / "docs" / "engineering" / "tasks"
    active_dir = tasks_root / "active"
    planned_dir = tasks_root / "planned"
    archive_dir = tasks_root / "archive"

    active_tasks = (
        [_parse_task_markdown(path=p, status="ACTIVE") for p in sorted(active_dir.glob("TASK-*.md"))]
        if active_dir.exists()
        else []
    )
    planned_tasks = (
        [_parse_task_markdown(path=p, status="PLANNED") for p in sorted(planned_dir.glob("TASK-*.md"))]
        if planned_dir.exists()
        else []
    )
    archived_count = len(list(archive_dir.glob("TASK-*.md"))) if archive_dir.exists() else 0

    return {
        "active_tasks": active_tasks,
        "planned_tasks": planned_tasks,
        "archived_count": archived_count,
    }


def _collect_lessons_learned(*, repo_root: Path) -> dict[str, int]:
    """Count active and escalated lessons learned from ``docs/engineering/lessons_learned.md``.

    Args:
        repo_root: Workspace root directory.

    Returns:
        Dictionary with ``active_count`` and ``escalate_count``.
    """
    ll_path = repo_root / "docs" / "engineering" / "lessons_learned.md"
    if not ll_path.exists():
        return {"active_count": 0, "escalate_count": 0}

    try:
        content = ll_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {"active_count": 0, "escalate_count": 0}

    active_count = content.count("**Status:** [ACTIVE]")
    escalate_count = content.count("**Status:** [ESCALATE]")
    return {
        "active_count": active_count + escalate_count,
        "escalate_count": escalate_count,
    }


def collect_project_stats(*, repo_root: Path = Path()) -> dict[str, Any]:
    """Collect live repository health metrics for the dashboard Overview and Tasks tabs.

    Args:
        repo_root: Workspace root directory (defaults to current working directory).

    Returns:
        Structured dictionary containing ``codebase``, ``tests``, ``backlog``, and ``lessons_learned``.
    """
    return {
        "codebase": _collect_codebase_snapshot(repo_root=repo_root),
        "tests": _collect_test_suite_counts(repo_root=repo_root),
        "backlog": _collect_task_backlog(repo_root=repo_root),
        "lessons_learned": _collect_lessons_learned(repo_root=repo_root),
    }
