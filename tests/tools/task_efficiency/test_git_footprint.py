"""Unit tests for historical git and working-tree docs/ and tools/ LOC footprint."""

from __future__ import annotations

import subprocess
from pathlib import Path

from tools.task_efficiency.git_footprint import (
    compute_git_docs_tools_loc,
    compute_working_tree_docs_tools_loc,
)


def _git(*, repo: Path, args: list[str]) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def test_working_tree_docs_tools_loc_excludes_reports_zips_and_pycache(tmp_path: Path) -> None:
    """Working-tree counter counts docs/*.md and tools/*.py while skipping excluded paths."""
    (tmp_path / "docs" / "guide").mkdir(parents=True)
    (tmp_path / "docs" / "guide" / "intro.md").write_text("line1\nline2\nline3\n", encoding="utf-8")
    (tmp_path / "docs" / "engineering" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "engineering" / "reports" / "generated.md").write_text("skip\nskip\n", encoding="utf-8")
    (tmp_path / "docs" / "archive.zip").write_bytes(b"zipbytes")

    (tmp_path / "tools" / "pkg").mkdir(parents=True)
    (tmp_path / "tools" / "pkg" / "mod.py").write_text("a = 1\nb = 2\n", encoding="utf-8")
    (tmp_path / "tools" / "pkg" / "__pycache__").mkdir(parents=True)
    (tmp_path / "tools" / "pkg" / "__pycache__" / "mod.py").write_text("skip\n", encoding="utf-8")

    docs_loc, tools_loc = compute_working_tree_docs_tools_loc(repo_root=tmp_path)
    assert docs_loc == 3
    assert tools_loc == 2


def test_git_docs_tools_loc_counts_blobs_at_specific_commit(tmp_path: Path) -> None:
    """Historical git counter measures exact docs/ and tools/ LOC at an earlier commit."""
    _git(repo=tmp_path, args=["init"])
    _git(repo=tmp_path, args=["config", "user.email", "test@example.com"])
    _git(repo=tmp_path, args=["config", "user.name", "Test User"])

    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "spec.md").write_text("a\nb\nc\nd\n", encoding="utf-8")
    (tmp_path / "docs" / "engineering" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "engineering" / "reports" / "out.md").write_text("ignored\n", encoding="utf-8")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "helper.py").write_text("x = 1\ny = 2\nz = 3\n", encoding="utf-8")

    _git(repo=tmp_path, args=["add", "."])
    _git(repo=tmp_path, args=["commit", "-m", "commit 1"])
    c1 = _git(repo=tmp_path, args=["rev-parse", "HEAD"])

    (tmp_path / "docs" / "spec.md").write_text("a\nb\n", encoding="utf-8")
    (tmp_path / "tools" / "helper.py").write_text("x = 1\n", encoding="utf-8")
    _git(repo=tmp_path, args=["add", "."])
    _git(repo=tmp_path, args=["commit", "-m", "commit 2"])
    c2 = _git(repo=tmp_path, args=["rev-parse", "HEAD"])

    assert compute_git_docs_tools_loc(commit_ref=c1, repo_root=tmp_path) == (4, 3)
    assert compute_git_docs_tools_loc(commit_ref=c2, repo_root=tmp_path) == (2, 1)
    assert compute_git_docs_tools_loc(commit_ref="", repo_root=tmp_path) == (None, None)
    assert compute_git_docs_tools_loc(commit_ref="deadbeefdeadbeef", repo_root=tmp_path) == (None, None)
