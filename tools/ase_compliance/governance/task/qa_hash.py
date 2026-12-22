"""Deterministic working-tree content hashing for QA stamp validation (HRN-TSK-001)."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

AUTO_GENERATED_BOOKKEEPING: tuple[str, ...] = (
    "docs/engineering/lessons_learned.md",
    "docs/engineering/reports/qa_runs.jsonl",
    "notes.txt",
    "docs/product/architecture/code_index.json",
    "docs/product/architecture/test_index.json",
    "docs/product/architecture/module_map.md",
    "docs/product/architecture/module_dependencies_graph.md",
    "docs/product/architecture/dependency_graph.html",
)

_BOOKKEEPING_PREFIXES: tuple[str, ...] = (
    "docs/engineering/tasks/",
    "build/",
)

_FALLBACK_SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        "build",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        ".venv",
        "node_modules",
    }
)


def is_bookkeeping_path(*, rel_path: str) -> bool:
    """Return True if path is a task, build, lessons, or auto-generated index file exempt from QA hashing.

    Args:
        rel_path: Repository-relative file path (POSIX or Windows separators).

    Returns:
        True when changes to this path must not invalidate the QA content hash.
    """
    norm = rel_path.replace("\\", "/").strip()
    if norm.startswith("./"):
        norm = norm[2:]
    return norm.startswith(_BOOKKEEPING_PREFIXES) or norm in AUTO_GENERATED_BOOKKEEPING


def _discover_repo_files(*, repo_root: Path) -> list[str]:
    """Return sorted POSIX relative paths of tracked and untracked non-ignored files in repo_root."""
    try:
        res = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=repo_root,
            capture_output=True,
            check=False,
        )
    except OSError:
        res = None
    if res is not None and res.returncode == 0:
        entries = res.stdout.decode("utf-8", errors="surrogateescape").split("\0")
        normalized = {entry.replace("\\", "/").strip() for entry in entries if entry}
        return sorted(normalized)

    discovered: list[str] = []
    for path in repo_root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(repo_root)
        if any(part in _FALLBACK_SKIP_DIRS for part in rel.parts):
            continue
        discovered.append(rel.as_posix())
    return sorted(discovered)


def compute_qa_content_hash(*, repo_root: Path) -> str:
    """Compute a deterministic SHA-256 hex digest over all non-exempt repository files.

    Includes each file's normalized POSIX relative path, byte length, and raw content so
    edits, additions, deletions, and renames deterministically alter the digest, while
    staging or committing identical working-tree contents preserves the digest.

    Args:
        repo_root: Root directory of the repository to hash.

    Returns:
        64-character lowercase SHA-256 hex digest.
    """
    hasher = hashlib.sha256()
    for rel_posix in _discover_repo_files(repo_root=repo_root):
        if is_bookkeeping_path(rel_path=rel_posix):
            continue
        full_path = repo_root / rel_posix
        if not full_path.is_file():
            continue
        raw = full_path.read_bytes()
        hasher.update(f"{rel_posix}\0{len(raw)}\0".encode("utf-8", errors="surrogateescape"))
        hasher.update(raw)
        hasher.update(b"\0")
    return hasher.hexdigest()
