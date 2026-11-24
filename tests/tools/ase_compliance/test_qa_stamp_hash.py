"""Unit tests for deterministic working-tree QA content hashing and TSK-ARCH-006 validation."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from tools.ase_compliance.governance.task.archive_checks import _validate_qa_stamp
from tools.ase_compliance.governance.task.contracts import ValidationIssue
from tools.ase_compliance.governance.task.qa_hash import compute_qa_content_hash, is_bookkeeping_path
from tools.runqa.cli import write_qa_stamp


def _git(*, repo_root: Path, args: list[str]) -> None:
    """Run a git command in a temporary test repository."""
    subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )


def _init_git_repo(*, repo_root: Path) -> None:
    """Initialize a minimal git repository with local user identity."""
    _git(repo_root=repo_root, args=["init"])
    _git(repo_root=repo_root, args=["config", "user.email", "test@example.com"])
    _git(repo_root=repo_root, args=["config", "user.name", "Test User"])


class TestQaContentHash:
    """Tests for compute_qa_content_hash and is_bookkeeping_path."""

    def test_bookkeeping_paths_are_exempt(self) -> None:
        assert is_bookkeeping_path(rel_path="docs/engineering/tasks/active/TASK-273.md")
        assert is_bookkeeping_path(rel_path="docs\\engineering\\tasks\\archive\\TASK-273-logs.zip")
        assert is_bookkeeping_path(rel_path="docs/engineering/lessons_learned.md")
        assert is_bookkeeping_path(rel_path="notes.txt")
        assert is_bookkeeping_path(rel_path="docs/product/architecture/code_index.json")
        assert is_bookkeeping_path(rel_path="build/qa_last_run.json")
        assert not is_bookkeeping_path(rel_path="src/pacframework/core/game.py")
        assert not is_bookkeeping_path(rel_path="tools/runqa/cli.py")

    def test_hash_is_deterministic_and_ignores_bookkeeping_edits(self, tmp_path: Path) -> None:
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")

        baseline = compute_qa_content_hash(repo_root=tmp_path)
        assert len(baseline) == 64
        assert compute_qa_content_hash(repo_root=tmp_path) == baseline

        # Bookkeeping mutations must not alter the digest
        (tmp_path / "notes.txt").write_text("scratch note\n", encoding="utf-8")
        task_dir = tmp_path / "docs" / "engineering" / "tasks" / "active"
        task_dir.mkdir(parents=True)
        (task_dir / "TASK-999.md").write_text("# task\n", encoding="utf-8")
        (tmp_path / "build").mkdir()
        (tmp_path / "build" / "qa_last_run.json").write_text("{}", encoding="utf-8")

        assert compute_qa_content_hash(repo_root=tmp_path) == baseline

    def test_hash_changes_on_edit_add_delete_and_rename(self, tmp_path: Path) -> None:
        file_a = tmp_path / "a.py"
        file_a.write_text("x = 1\n", encoding="utf-8")
        h_initial = compute_qa_content_hash(repo_root=tmp_path)

        # Edit
        file_a.write_text("x = 2\n", encoding="utf-8")
        h_edited = compute_qa_content_hash(repo_root=tmp_path)
        assert h_edited != h_initial

        # Add
        file_b = tmp_path / "b.py"
        file_b.write_text("y = 3\n", encoding="utf-8")
        h_added = compute_qa_content_hash(repo_root=tmp_path)
        assert h_added != h_edited

        # Rename (same content, different path)
        file_c = tmp_path / "c.py"
        file_b.rename(file_c)
        h_renamed = compute_qa_content_hash(repo_root=tmp_path)
        assert h_renamed != h_added

        # Delete
        file_c.unlink()
        h_deleted = compute_qa_content_hash(repo_root=tmp_path)
        assert h_deleted == h_edited


class TestQaStampArchiveValidation:
    """Tests for commit-invariant content_hash validation in _validate_qa_stamp."""

    def test_committing_already_tested_changes_keeps_stamp_valid(self, tmp_path: Path) -> None:
        _init_git_repo(repo_root=tmp_path)
        (tmp_path / ".gitignore").write_text("build/\nignored.tmp\n", encoding="utf-8")
        src_file = tmp_path / "module.py"
        src_file.write_text("VAL = 1\n", encoding="utf-8")
        _git(repo_root=tmp_path, args=["add", "."])
        _git(repo_root=tmp_path, args=["commit", "-m", "init"])

        # Edit file in working tree, run QA stamp BEFORE committing (TASK-271 scenario)
        src_file.write_text("VAL = 2\n", encoding="utf-8")
        write_qa_stamp(
            mode="full",
            passed=True,
            stamp_path=tmp_path / "build" / "qa_last_run.json",
            repo_root=tmp_path,
        )

        # Commit those exact already-tested edits + touch gitignored and bookkeeping files
        _git(repo_root=tmp_path, args=["add", "module.py"])
        _git(repo_root=tmp_path, args=["commit", "-m", "commit tested edits"])
        (tmp_path / "ignored.tmp").write_text("temp\n", encoding="utf-8")
        (tmp_path / "notes.txt").write_text("post-qa note\n", encoding="utf-8")

        issues: list[ValidationIssue] = []
        _validate_qa_stamp(repo_root=tmp_path, issues=issues)
        assert issues == []

    def test_post_qa_uncommitted_and_committed_edits_fail_stamp(self, tmp_path: Path) -> None:
        _init_git_repo(repo_root=tmp_path)
        src_file = tmp_path / "module.py"
        src_file.write_text("VAL = 1\n", encoding="utf-8")
        _git(repo_root=tmp_path, args=["add", "module.py"])
        _git(repo_root=tmp_path, args=["commit", "-m", "init"])

        write_qa_stamp(
            mode="full",
            passed=True,
            stamp_path=tmp_path / "build" / "qa_last_run.json",
            repo_root=tmp_path,
        )

        # Uncommitted edit after QA must fail
        src_file.write_text("VAL = 99\n", encoding="utf-8")
        issues_dirty: list[ValidationIssue] = []
        _validate_qa_stamp(repo_root=tmp_path, issues=issues_dirty)
        assert any(i.code == "TSK-ARCH-006" for i in issues_dirty)

        # Committing that post-QA edit must still fail
        _git(repo_root=tmp_path, args=["add", "module.py"])
        _git(repo_root=tmp_path, args=["commit", "-m", "post-qa edit"])
        issues_committed: list[ValidationIssue] = []
        _validate_qa_stamp(repo_root=tmp_path, issues=issues_committed)
        assert any(i.code == "TSK-ARCH-006" for i in issues_committed)

    def test_missing_or_empty_content_hash_fails_without_fallback(self, tmp_path: Path) -> None:
        stamp_path = tmp_path / "build" / "qa_last_run.json"
        stamp_path.parent.mkdir(parents=True)
        for bad_payload in (
            {"mode": "full", "passed": True, "git_head": "abc123"},
            {"mode": "full", "passed": True, "git_head": "abc123", "content_hash": ""},
        ):
            stamp_path.write_text(json.dumps(bad_payload), encoding="utf-8")
            issues: list[ValidationIssue] = []
            _validate_qa_stamp(repo_root=tmp_path, issues=issues)
            assert any(i.code == "TSK-ARCH-006" and "content_hash" in i.message for i in issues)
