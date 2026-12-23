"""Unit tests for tools.worktree_setup Windows directory junction bootstrap."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from tools.worktree_setup import (
    create_directory_junction,
    find_primary_worktree,
    is_linked_worktree,
    main,
    setup_worktree_venvs,
)


def test_find_primary_worktree_parses_porcelain_output(*, tmp_path: Path) -> None:
    """find_primary_worktree returns the first worktree path from porcelain output."""
    primary = (tmp_path / "main_repo").resolve()
    linked = (tmp_path / "wt_288").resolve()
    porcelain = f"worktree {primary}\nHEAD abc123\nbranch refs/heads/main\n\nworktree {linked}\nHEAD def456\n"

    mock_res = MagicMock(stdout=porcelain)
    with patch("tools.worktree_setup.subprocess.run", return_value=mock_res):
        assert find_primary_worktree(cwd=linked) == primary


def test_find_primary_worktree_raises_when_empty(*, tmp_path: Path) -> None:
    """find_primary_worktree raises RuntimeError if git output contains no worktree lines."""
    mock_res = MagicMock(stdout="")
    with (
        patch("tools.worktree_setup.subprocess.run", return_value=mock_res),
        pytest.raises(RuntimeError, match="Could not determine primary git worktree"),
    ):
        find_primary_worktree(cwd=tmp_path)


def test_is_linked_worktree_compares_git_dir_and_common_dir(*, tmp_path: Path) -> None:
    """is_linked_worktree returns False for primary checkout and True for linked worktree."""
    primary_git = tmp_path / ".git"
    linked_git = tmp_path / ".git" / "worktrees" / "wt1"

    with patch(
        "tools.worktree_setup.subprocess.run",
        side_effect=[MagicMock(stdout=str(primary_git)), MagicMock(stdout=str(primary_git))],
    ):
        assert is_linked_worktree(cwd=tmp_path) is False

    with patch(
        "tools.worktree_setup.subprocess.run",
        side_effect=[MagicMock(stdout=str(linked_git)), MagicMock(stdout=str(primary_git))],
    ):
        assert is_linked_worktree(cwd=tmp_path) is True


def test_create_directory_junction_invokes_mklink_on_windows(*, tmp_path: Path) -> None:
    """create_directory_junction invokes cmd /c mklink /J on Windows and is idempotent."""
    target = tmp_path / "primary" / ".venv"
    target.mkdir(parents=True)
    link = tmp_path / "linked" / ".venv"

    with (
        patch("tools.worktree_setup.os.name", "nt"),
        patch("tools.worktree_setup.subprocess.run") as mock_run,
    ):
        created = create_directory_junction(link_path=link, target_path=target)
        assert created is True
        mock_run.assert_called_once()
        cmd = mock_run.call_args.args[0]
        assert cmd[:4] == ["cmd", "/c", "mklink", "/J"]
        assert cmd[4] == str(link)
        assert cmd[5] == str(target)

    # Already existing link path returns False without calling subprocess
    link.mkdir(parents=True)
    with patch("tools.worktree_setup.subprocess.run") as mock_run:
        assert create_directory_junction(link_path=link, target_path=target) is False
        mock_run.assert_not_called()


def test_create_directory_junction_raises_on_missing_target(*, tmp_path: Path) -> None:
    """create_directory_junction raises FileNotFoundError when target does not exist."""
    with pytest.raises(FileNotFoundError, match="does not exist"):
        create_directory_junction(link_path=tmp_path / "link", target_path=tmp_path / "missing")


def test_setup_worktree_venvs_handles_primary_dry_run_and_linking(*, tmp_path: Path) -> None:
    """setup_worktree_venvs skips primary, supports dry_run, and links available venvs."""
    primary = tmp_path / "primary"
    linked = tmp_path / "linked"
    (primary / ".venv").mkdir(parents=True)
    linked.mkdir(parents=True)

    # Primary worktree skips
    assert setup_worktree_venvs(worktree_root=primary, primary_root=primary) == {"status": "skipped_primary"}

    # Dry run reports would_link for existing target and missing_target for absent demo_game/.venv
    dry = setup_worktree_venvs(worktree_root=linked, primary_root=primary, dry_run=True)
    assert dry == {".venv": "would_link", "demo_game/.venv": "missing_target"}

    # Actual run calls create_directory_junction for .venv and reports missing_target for demo_game/.venv
    with patch("tools.worktree_setup.create_directory_junction", return_value=True) as mock_junc:
        res = setup_worktree_venvs(worktree_root=linked, primary_root=primary, dry_run=False)
        assert res == {".venv": "linked", "demo_game/.venv": "missing_target"}
        mock_junc.assert_called_once_with(link_path=linked.resolve() / ".venv", target_path=primary.resolve() / ".venv")


def test_main_prints_warning_and_handles_errors(*, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """CLI main prints shared-venv warning on success and returns 1 on error."""
    with patch("tools.worktree_setup.setup_worktree_venvs", return_value={".venv": "linked"}):
        rc = main(argv=["--worktree-root", str(tmp_path)])
        assert rc == 0
        out = capsys.readouterr().out
        assert ".venv: linked" in out
        assert "WARNING:" in out

    err = subprocess.CalledProcessError(returncode=1, cmd=["git"])
    with patch("tools.worktree_setup.setup_worktree_venvs", side_effect=err):
        rc = main(argv=["--worktree-root", str(tmp_path)])
        assert rc == 1
        assert "Worktree setup failed" in capsys.readouterr().err
