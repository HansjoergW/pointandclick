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

    total = src_lines + test_lines
    ratio = round(test_lines / src_lines, 2) if src_lines > 0 else 0.0
    src_avg = round(src_lines / src_files, 1) if src_files > 0 else 0.0
    test_avg = round(test_lines / test_files, 1) if test_files > 0 else 0.0

    return CodebaseSizeMetrics(
        src_files=src_files,
        src_lines=src_lines,
        src_avg_lines_per_module=src_avg,
        test_files=test_files,
        test_lines=test_lines,
        test_avg_lines_per_module=test_avg,
        total_code_lines=total,
        test_to_code_ratio=ratio,
    )


def measure_git_commit_codebase(*, repo_root: Path, commit_hash: str) -> CodebaseSizeMetrics | None:
    """Measure python file counts and lines at a specific git commit using git archive / ls-tree.

    Args:
        repo_root: Root directory of the repository.
        commit_hash: Git commit hash or revision string.

    Returns:
        Populated CodebaseSizeMetrics instance or None on failure.
    """
    try:
        cmd = ["git", "ls-tree", "-r", "--name-only", commit_hash, "src/", "tests/functional/"]
        res = subprocess.run(
            cmd, cwd=repo_root, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
        )
        py_files = [line.strip() for line in (res.stdout or "").splitlines() if line.strip().endswith(".py")]

        src_files = 0
        src_lines = 0
        test_files = 0
        test_lines = 0

        for f in py_files:
            show_res = subprocess.run(
                ["git", "show", f"{commit_hash}:{f}"],
                cwd=repo_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if show_res.returncode == 0 and show_res.stdout is not None:
                line_count = len(show_res.stdout.splitlines())
                if f.startswith("src/"):
                    src_files += 1
                    src_lines += line_count
                elif f.startswith("tests/functional/"):
                    test_files += 1
                    test_lines += line_count

        total = src_lines + test_lines
        ratio = round(test_lines / src_lines, 2) if src_lines > 0 else 0.0
        src_avg = round(src_lines / src_files, 1) if src_files > 0 else 0.0
        test_avg = round(test_lines / test_files, 1) if test_files > 0 else 0.0

        return CodebaseSizeMetrics(
            src_files=src_files,
            src_lines=src_lines,
            src_avg_lines_per_module=src_avg,
            test_files=test_files,
            test_lines=test_lines,
            test_avg_lines_per_module=test_avg,
            total_code_lines=total,
            test_to_code_ratio=ratio,
        )
    except (subprocess.SubprocessError, OSError):
        return None
