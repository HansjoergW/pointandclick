"""Codebase size and line count metrics extraction for working tree and git commits."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CodebaseSizeMetrics:
    """Metrics tracking codebase size and composition."""

    src_files: int = 0
    src_lines: int = 0
    src_avg_lines_per_module: float = 0.0

    test_files: int = 0
    test_lines: int = 0
    test_avg_lines_per_module: float = 0.0

    total_code_lines: int = 0
    test_to_code_ratio: float = 0.0


def measure_working_tree_codebase(*, repo_root: Path) -> CodebaseSizeMetrics:
    """Measure python file counts and lines in src/ and tests/functional/ on disk.

    Args:
        repo_root: Root directory of the repository.

    Returns:
        Populated CodebaseSizeMetrics instance.
    """
    src_dir = repo_root / "src"
    test_dir = repo_root / "tests" / "functional"

    src_files = 0
    src_lines = 0
    if src_dir.exists():
        for p in src_dir.rglob("*.py"):
            if "__pycache__" in p.parts:
                continue
            src_files += 1
            src_lines += len(p.read_text(encoding="utf-8", errors="replace").splitlines())

    test_files = 0
    test_lines = 0
    if test_dir.exists():
        for p in test_dir.rglob("*.py"):
            if "__pycache__" in p.parts:
                continue
            test_files += 1
            test_lines += len(p.read_text(encoding="utf-8", errors="replace").splitlines())

    src_avg = round(src_lines / src_files, 1) if src_files > 0 else 0.0
    test_avg = round(test_lines / test_files, 1) if test_files > 0 else 0.0
    total_lines = src_lines + test_lines
    test_to_code = round(test_lines / src_lines, 2) if src_lines > 0 else 0.0

    return CodebaseSizeMetrics(
        src_files=src_files,
        src_lines=src_lines,
        src_avg_lines_per_module=src_avg,
        test_files=test_files,
        test_lines=test_lines,
        test_avg_lines_per_module=test_avg,
        total_code_lines=total_lines,
        test_to_code_ratio=test_to_code,
    )


def measure_git_commit_codebase(*, repo_root: Path, commit_hash: str) -> CodebaseSizeMetrics:
    """Measure python file counts and lines in src/ and tests/functional/ at a git commit.

    Args:
        repo_root: Root directory of repository.
        commit_hash: Git commit hash, tag, or treeish.

    Returns:
        Populated CodebaseSizeMetrics instance.
    """
    import tarfile
    from io import BytesIO

    res = subprocess.run(
        ["git", "archive", "--format=tar", commit_hash, "src/", "tests/functional/"],
        cwd=repo_root,
        capture_output=True,
        check=False,
    )
    if res.returncode != 0 or not res.stdout:
        return CodebaseSizeMetrics()

    src_files = 0
    src_lines = 0
    test_files = 0
    test_lines = 0

    try:
        with tarfile.open(fileobj=BytesIO(res.stdout), mode="r:") as tf:
            for member in tf.getmembers():
                if not member.isfile() or not member.name.endswith(".py"):
                    continue
                if "__pycache__" in member.name:
                    continue

                f = tf.extractfile(member)
                if f:
                    content_str = f.read().decode("utf-8", errors="replace")
                    lines_count = len(content_str.splitlines())
                    if member.name.startswith("src/"):
                        src_files += 1
                        src_lines += lines_count
                    elif member.name.startswith("tests/functional/"):
                        test_files += 1
                        test_lines += lines_count
    except Exception:
        pass

    src_avg = round(src_lines / src_files, 1) if src_files > 0 else 0.0
    test_avg = round(test_lines / test_files, 1) if test_files > 0 else 0.0
    total_lines = src_lines + test_lines
    test_to_code = round(test_lines / src_lines, 2) if src_lines > 0 else 0.0

    return CodebaseSizeMetrics(
        src_files=src_files,
        src_lines=src_lines,
        src_avg_lines_per_module=src_avg,
        test_files=test_files,
        test_lines=test_lines,
        test_avg_lines_per_module=test_avg,
        total_code_lines=total_lines,
        test_to_code_ratio=test_to_code,
    )
