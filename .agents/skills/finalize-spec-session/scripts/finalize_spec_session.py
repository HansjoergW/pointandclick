#!/usr/bin/env python3
"""Automated SpecSession Finalization and Archiving Script.

Usage:
    poetry run python .agents/skills/finalize-spec-session/scripts/finalize_spec_session.py SPEC-SESSION-001 [--no-push]
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

# Fix Unicode output issues on Windows terminals
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def run_cmd(*, cmd_args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    """Execute a system command and return CompletedProcess."""
    res = subprocess.run(
        cmd_args,
        capture_output=True,
        text=True,
        check=False,
    )
    if check and res.returncode != 0:
        sys.stderr.write(f"Command failed: {' '.join(cmd_args)}\nError: {res.stderr}\n")
        sys.exit(res.returncode)
    return res


def locate_spec_session_file(*, session_id_str: str) -> tuple[Path, str]:
    """Find the SPEC-SESSION file in active, planned, or archive directories."""
    normalized_id = session_id_str.upper()
    if not normalized_id.startswith("SPEC-SESSION-"):
        normalized_id = f"SPEC-SESSION-{normalized_id}"

    repo_root = Path.cwd()
    search_dirs = [
        repo_root / "docs" / "engineering" / "specs" / "active",
        repo_root / "docs" / "engineering" / "specs" / "planned",
        repo_root / "docs" / "engineering" / "specs" / "archive",
    ]

    for s_dir in search_dirs:
        if not s_dir.exists():
            continue
        for file in s_dir.glob("SPEC-SESSION-*.md"):
            if file.name.startswith(f"{normalized_id}-") or file.name == f"{normalized_id}.md":
                return file, s_dir.name

    raise FileNotFoundError(f"Could not find spec session file for {session_id_str} in active, planned, or archive.")


def extract_conversation_id(*, content: str) -> str | None:
    """Extract conversation_id from frontmatter or body."""
    match = re.search(r'conversation_id:\s*["\']?([a-zA-Z0-9\-]+)["\']?', content)
    if match and match.group(1).lower() != "none":
        return match.group(1)

    match = re.search(r'\*\*Conversation ID:\*\*\s*`([a-zA-Z0-9\-]+)`', content)
    if match and match.group(1).lower() != "none" and not match.group(1).startswith("insert"):
        return match.group(1)

    return None


def zip_conversation_logs(*, conversation_id: str, zip_destination: Path) -> bool:
    """Compress the conversation log directory into a zip archive."""
    user_home = Path.home()
    potential_log_dirs = [
        user_home / ".gemini" / "antigravity" / "brain" / conversation_id / ".system_generated" / "logs",
        user_home / ".gemini" / "antigravity-ide" / "brain" / conversation_id / ".system_generated" / "logs",
        user_home / ".gemini" / "brain" / conversation_id / ".system_generated" / "logs",
    ]
    log_dir: Path | None = None
    for p in potential_log_dirs:
        if p.exists() and p.is_dir():
            log_dir = p
            break

    if not log_dir:
        print(f"⚠️ Warning: Log directory for conversation_id '{conversation_id}' not found on disk.")
        return False

    zip_destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_destination, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(log_dir):
            root_path = Path(root)
            for file in files:
                full_path = root_path / file
                rel_path = full_path.relative_to(log_dir)
                zipf.write(full_path, rel_path)

    print(f"✅ Zipped logs: {zip_destination} ({zip_destination.stat().st_size} bytes)")
    return True


def run_spec_compliance_gate() -> bool:
    """Run compliance tests for specification documents."""
    print("🧪 Running specification compliance gate (tools.ase_compliance & spec rules)...")
    res = subprocess.run(
        [
            "poetry",
            "run",
            "pytest",
            "tests/tools/compliance_rules/test_spec_rules.py",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print("❌ Spec compliance gate failed (pytest test_spec_rules.py):")
        print(res.stdout)
        print(res.stderr)
        return False

    res_cli = subprocess.run(
        [
            "poetry",
            "run",
            "python",
            "-m",
            "tools.ase_compliance.cli",
            "check",
            "--rule",
            "DOC-SPC-001",
            "--rule",
            "DOC-SPC-002",
            "docs/product/specs/",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res_cli.returncode != 0:
        print("❌ Spec compliance gate failed (ase_compliance CLI check):")
        print(res_cli.stdout)
        print(res_cli.stderr)
        return False

    print("✅ Specification compliance gate passed cleanly.")
    return True


def update_spec_session_metadata(*, content: str, session_id: str) -> str:
    """Update status to COMPLETED and set archive link."""
    content = re.sub(
        r"^status:\s*.*$",
        "status: completed",
        content,
        flags=re.MULTILINE | re.IGNORECASE,
    )
    content = re.sub(
        r"^(\s*-\s*\*\*Status:\*\*)\s*.*$",
        r"\1 COMPLETED",
        content,
        flags=re.MULTILINE,
    )
    archive_link = f"[{session_id}-logs.zip](./{session_id}-logs.zip)"
    if re.search(r"execution_logs_archive:\s*.*", content):
        content = re.sub(
            r"execution_logs_archive:\s*.*",
            f"execution_logs_archive: {archive_link}",
            content,
        )
    return content


def get_current_branch() -> str:
    """Return the name of the current active git branch."""
    res = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, check=False)
    return res.stdout.strip() or "HEAD"


def main() -> None:
    """Main CLI entrypoint for finalizing a SpecSession."""
    parser = argparse.ArgumentParser(description="Finalize and archive a SpecSession.")
    parser.add_argument("session_id", help="Session ID, e.g. SPEC-SESSION-001")
    parser.add_argument("--conversation-id", default=None, help="Explicit conversation ID override")
    parser.add_argument("--no-push", action="store_true", help="Do not push git commit")
    parser.add_argument(
        "--merge-to-main",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Merge feature branch into main upon successful finalization (default: True).",
    )
    args = parser.parse_args()

    initial_branch = get_current_branch()
    print(f"🌿 Current branch: {initial_branch}")

    session_file, folder_type = locate_spec_session_file(session_id_str=args.session_id)
    print(f"📄 Located session file in '{folder_type}': {session_file.name}")

    if not run_spec_compliance_gate():
        sys.exit(1)

    content = session_file.read_text(encoding="utf-8")
    cid = args.conversation_id or extract_conversation_id(content=content)
    stem_parts = session_file.stem.split("-")
    session_id_clean = "-".join(stem_parts[:3])

    archive_dir = Path.cwd() / "docs" / "engineering" / "specs" / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    zip_dest = archive_dir / f"{session_id_clean}-logs.zip"

    if cid:
        print(f"📦 Zipping conversation logs for {cid}...")
        zip_conversation_logs(conversation_id=cid, zip_destination=zip_dest)

    updated_content = update_spec_session_metadata(content=content, session_id=session_id_clean)

    dest_file = archive_dir / session_file.name
    if session_file.resolve() != dest_file.resolve():
        session_file.unlink()
    dest_file.write_text(updated_content, encoding="utf-8", newline="\n")
    print(f"🚚 Moved and updated: {dest_file.relative_to(Path.cwd())}")

    # Regenerate specification catalog overviews and dependency diagrams
    print("🗺️ Regenerating specification overviews (tools.ase_compliance.governance.spec.overview)...")
    run_cmd(cmd_args=["poetry", "run", "python", "-m", "tools.ase_compliance.governance.spec.overview"])

    # Git stage and commit on current branch
    stage_targets = [str(dest_file)]
    if zip_dest.exists():
        stage_targets.append(str(zip_dest))
    specs_root = Path.cwd() / "docs" / "product" / "specs"
    for spec_md in specs_root.glob("**/*.md"):
        stage_targets.append(str(spec_md))
    backlog_path = Path.cwd() / "docs" / "engineering" / "backlogs" / "spec_process_introduction_backlog.md"
    if backlog_path.exists():
        stage_targets.append(str(backlog_path))

    run_cmd(cmd_args=["git", "add", *stage_targets])
    run_cmd(cmd_args=["git", "commit", "-m", f"docs(specs): archive {session_file.stem} and update specifications"])
    print(f"✅ Committed archive and spec overviews for {session_file.stem}")

    # Step: Push current branch
    if not args.no_push and initial_branch != "HEAD":
        print(f"🚀 Pushing branch '{initial_branch}' to origin...")
        run_cmd(cmd_args=["git", "push", "origin", initial_branch])

    # Step: Merge to main if requested
    if args.merge_to_main:
        if initial_branch == "main":
            print("ℹ️ Already on main branch. No branch merge needed.")
        else:
            print(f"🔀 Merging branch '{initial_branch}' into main...")
            run_cmd(cmd_args=["git", "checkout", "main"])
            run_cmd(cmd_args=["git", "pull", "origin", "main"])
            run_cmd(
                cmd_args=[
                    "git",
                    "merge",
                    "--no-ff",
                    initial_branch,
                    "-m",
                    f"Merge branch '{initial_branch}' into main",
                ]
            )
            if not args.no_push:
                print("🚀 Pushing updated main to origin...")
                run_cmd(cmd_args=["git", "push", "origin", "main"])
            print(f"🎉 Successfully merged '{initial_branch}' into main!")


if __name__ == "__main__":
    main()
