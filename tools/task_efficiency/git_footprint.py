"""Git-history and working-tree footprint measurement for docs/ and tools/ LOC (F-TOOL-DASH-006-C-001)."""

from __future__ import annotations

import subprocess
from pathlib import Path


def _is_counted_doc_path(*, rel_path: str) -> bool:
    """Return True if path is a counted markdown doc under docs/."""
    normalized = rel_path.replace("\\", "/")
    if not normalized.startswith("docs/"):
        return False
    if normalized.startswith("docs/engineering/reports/"):
        return False
    if normalized.endswith(".zip"):
        return False
    return normalized.endswith(".md")


def _is_counted_tool_path(*, rel_path: str) -> bool:
    """Return True if path is a counted Python module under tools/."""
    normalized = rel_path.replace("\\", "/")
    if not normalized.startswith("tools/"):
        return False
    if "/__pycache__/" in normalized:
        return False
    return normalized.endswith(".py")


def _count_git_blobs_lines(*, commit_ref: str, paths: list[str], repo_root: Path) -> int:
    """Count total lines across a list of paths at a specific git commit using a single batch call."""
    if not paths:
        return 0
    batch_input = "".join(f"{commit_ref}:{p}\n" for p in paths).encode("utf-8")
    proc = subprocess.run(
        ["git", "cat-file", "--batch"],
        input=batch_input,
        cwd=repo_root,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return 0

    data = proc.stdout
    total_lines = 0
    pos = 0
    data_len = len(data)
    while pos < data_len:
        nl = data.find(b"\n", pos)
        if nl == -1:
            break
        header = data[pos:nl].decode("utf-8", errors="replace").split()
        pos = nl + 1
        if len(header) >= 3 and header[1] == "blob":
            size = int(header[2])
            blob = data[pos : pos + size]
            if blob:
                total_lines += blob.count(b"\n") + (0 if blob.endswith(b"\n") else 1)
            pos += size + 1  # skip trailing newline after blob payload
    return total_lines


def compute_git_docs_tools_loc(
    *,
    commit_ref: str,
    repo_root: Path,
) -> tuple[int | None, int | None]:
    """Compute historical docs/ (.md) and tools/ (.py) LOC at a specific git commit.

    Excludes ``docs/engineering/reports/``, ``*.zip`` archives, and ``__pycache__``.

    Args:
        commit_ref: Git commit hash or ref.
        repo_root: Repository root directory.

    Returns:
        Tuple ``(docs_lines, tools_lines)``, or ``(None, None)`` if git inspection fails.
    """
    if not commit_ref:
        return (None, None)
    try:
        ls_proc = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", commit_ref, "--", "docs", "tools"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError:
        return (None, None)

    if ls_proc.returncode != 0:
        return (None, None)

    doc_paths: list[str] = []
    tool_paths: list[str] = []
    for raw in ls_proc.stdout.splitlines():
        rel = raw.strip()
        if not rel:
            continue
        if _is_counted_doc_path(rel_path=rel):
            doc_paths.append(rel)
        elif _is_counted_tool_path(rel_path=rel):
            tool_paths.append(rel)

    docs_loc = _count_git_blobs_lines(commit_ref=commit_ref, paths=doc_paths, repo_root=repo_root)
    tools_loc = _count_git_blobs_lines(commit_ref=commit_ref, paths=tool_paths, repo_root=repo_root)
    return (docs_loc, tools_loc)


def compute_working_tree_docs_tools_loc(*, repo_root: Path) -> tuple[int, int]:
    """Compute live working-tree docs/ (.md) and tools/ (.py) LOC.

    Args:
        repo_root: Repository root directory.

    Returns:
        Tuple ``(docs_lines, tools_lines)``.
    """
    docs_loc = 0
    docs_dir = repo_root / "docs"
    if docs_dir.exists():
        for path in docs_dir.rglob("*.md"):
            rel = path.relative_to(repo_root).as_posix()
            if _is_counted_doc_path(rel_path=rel):
                try:
                    docs_loc += len(path.read_text(encoding="utf-8", errors="replace").splitlines())
                except OSError:
                    continue

    tools_loc = 0
    tools_dir = repo_root / "tools"
    if tools_dir.exists():
        for path in tools_dir.rglob("*.py"):
            rel = path.relative_to(repo_root).as_posix()
            if _is_counted_tool_path(rel_path=rel):
                try:
                    tools_loc += len(path.read_text(encoding="utf-8", errors="replace").splitlines())
                except OSError:
                    continue

    return (docs_loc, tools_loc)
