"""Bootstrap Windows directory junctions for linked git worktree virtualenvs."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

VENV_RELATIVE_PATHS: tuple[str, ...] = (".venv", "demo_game/.venv")


def _resolve_git_path(*, cwd: Path, raw_path: str) -> Path:
    """Resolve a git path string relative to cwd."""
    candidate = Path(raw_path.strip())
    if not candidate.is_absolute():
        candidate = cwd / candidate
    return candidate.resolve()


def is_linked_worktree(*, cwd: Path) -> bool:
    """Return True when cwd is inside a linked git worktree rather than the primary checkout.

    Args:
        cwd: Directory inside a git working tree.

    Returns:
        True if ``git rev-parse --git-dir`` differs from ``--git-common-dir``.
    """
    git_dir_res = subprocess.run(
        ["git", "rev-parse", "--git-dir"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    common_dir_res = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    git_dir = _resolve_git_path(cwd=cwd, raw_path=git_dir_res.stdout)
    common_dir = _resolve_git_path(cwd=cwd, raw_path=common_dir_res.stdout)
    return git_dir != common_dir


def find_primary_worktree(*, cwd: Path) -> Path:
    """Locate the primary git worktree root via ``git worktree list --porcelain``.

    Args:
        cwd: Directory inside any worktree of the repository.

    Returns:
        Resolved path to the primary worktree root.

    Raises:
        RuntimeError: If git fails or no worktree entry is returned.
    """
    res = subprocess.run(
        ["git", "worktree", "list", "--porcelain"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    for line in res.stdout.splitlines():
        if line.startswith("worktree "):
            return Path(line.removeprefix("worktree ").strip()).resolve()
    raise RuntimeError(f"Could not determine primary git worktree from '{cwd}'.")


def create_directory_junction(*, link_path: Path, target_path: Path) -> bool:
    """Create a directory junction (Windows) or symlink (POSIX) from link_path to target_path.

    Args:
        link_path: Path of the new junction/symlink to create.
        target_path: Existing target directory to link to.

    Returns:
        True if created, False if ``link_path`` already existed.

    Raises:
        FileNotFoundError: If ``target_path`` does not exist.
    """
    if not target_path.exists():
        raise FileNotFoundError(f"Target virtualenv directory does not exist: {target_path}")

    if link_path.exists() or link_path.is_symlink() or link_path.is_junction():
        return False

    link_path.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link_path), str(target_path)],
            capture_output=True,
            text=True,
            check=True,
        )
    else:
        link_path.symlink_to(target_path, target_is_directory=True)
    return True


def setup_worktree_venvs(
    *,
    worktree_root: Path,
    primary_root: Path | None = None,
    dry_run: bool = False,
) -> dict[str, str]:
    """Idempotently link root and demo_game virtualenvs in a linked git worktree.

    Args:
        worktree_root: Root directory of the linked worktree.
        primary_root: Optional explicit primary worktree root (auto-detected if omitted).
        dry_run: When True, report planned actions without creating junctions.

    Returns:
        Mapping of relative venv paths (or ``"status"``) to outcome strings.
    """
    wt = worktree_root.resolve()
    primary = primary_root.resolve() if primary_root is not None else find_primary_worktree(cwd=wt)

    if wt == primary:
        return {"status": "skipped_primary"}

    results: dict[str, str] = {}
    for rel_path in VENV_RELATIVE_PATHS:
        target = primary / rel_path
        link = wt / rel_path
        if not target.exists():
            results[rel_path] = "missing_target"
        elif link.exists() or link.is_symlink() or link.is_junction():
            results[rel_path] = "already_exists"
        elif dry_run:
            results[rel_path] = "would_link"
        else:
            create_directory_junction(link_path=link, target_path=target)
            results[rel_path] = "linked"
    return results


def main(*, argv: list[str] | None = None) -> int:
    """CLI entrypoint for bootstrapping linked git worktree virtualenvs."""
    parser = argparse.ArgumentParser(
        description="Link root and demo_game .venv directories from the primary git worktree via junctions."
    )
    parser.add_argument(
        "--worktree-root",
        type=Path,
        default=Path.cwd(),
        help="Path to the linked git worktree root (default: current directory)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned junction actions without modifying the filesystem",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)

    try:
        results = setup_worktree_venvs(worktree_root=args.worktree_root, dry_run=args.dry_run)
    except (RuntimeError, FileNotFoundError, subprocess.CalledProcessError) as exc:
        sys.stderr.write(f"Worktree setup failed: {exc}\n")
        return 1

    if results.get("status") == "skipped_primary":
        print("Current directory is the primary worktree; no virtualenv junctions needed.")
        return 0

    for rel_path, outcome in results.items():
        print(f"  {rel_path}: {outcome}")
    print(
        "WARNING: Junctioned virtualenvs are shared with the primary worktree. "
        "Do not run 'poetry install' or mutate pyproject.toml dependencies inside a junctioned worktree."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
