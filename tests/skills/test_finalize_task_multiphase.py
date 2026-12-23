"""Unit tests for finalize_task script multi-phase conversation ID and metadata updates."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from tests.support.paths import REPO_ROOT

from tools.ase_compliance.governance.task.qa_hash import compute_qa_content_hash

FINALIZE_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "finalize-task" / "scripts"
if str(FINALIZE_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(FINALIZE_SCRIPTS_DIR))

import finalize_task as finalize_task_mod  # ruff: ignore[module-import-not-at-top-of-file]
from finalize_task import (  # ruff: ignore[module-import-not-at-top-of-file]
    extract_conversation_id,
    update_task_metadata,
    validate_archive_gate,
)


def test_extract_conversation_id_prefers_implementation_id() -> None:
    content = """
## metadata
- **Preparation Conversation ID:** `conv-prep-1111`
- **Implementation Conversation ID:** `conv-impl-2222`
- **Retrospective Conversation ID:** None
"""
    cid = extract_conversation_id(content)
    assert cid == "conv-impl-2222"


def test_extract_conversation_id_falls_back_to_preparation_id() -> None:
    content = """
## metadata
- **Preparation Conversation ID:** `conv-prep-1111`
- **Implementation Conversation ID:** None
- **Retrospective Conversation ID:** None
"""
    cid = extract_conversation_id(content)
    assert cid == "conv-prep-1111"


def test_extract_conversation_id_falls_back_to_legacy_id() -> None:
    content = """
## metadata
- **Conversation ID:** `legacy-conv-3333`
"""
    cid = extract_conversation_id(content)
    assert cid == "legacy-conv-3333"


def test_update_task_metadata_updates_implementation_id_and_logs() -> None:
    content = """---
status: ready_to_implement
---
# TASK-999: Test Task

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Preparation Conversation ID:** `conv-prep-1111`
- **Implementation Conversation ID:** None
- **Retrospective Conversation ID:** None
- **Execution Logs Archive:**
  - Preparation Logs: [TASK-999-preparation-logs.zip](./TASK-999-preparation-logs.zip)
  - Implementation Logs: None
  - Retrospective Logs: None
"""
    updated = update_task_metadata(
        task_content=content,
        task_id="TASK-999",
        conversation_id="conv-impl-2222",
    )
    assert "status: COMPLETED" in updated
    assert "- **Status:** COMPLETED" in updated
    assert "- **Implementation Conversation ID:** `conv-impl-2222`" in updated
    assert "- Implementation Logs: [TASK-999-logs.zip](./TASK-999-logs.zip)" in updated
    assert "- Preparation Logs: [TASK-999-preparation-logs.zip](./TASK-999-preparation-logs.zip)" in updated


def test_validate_archive_gate_rejects_incomplete_task(tmp_path: Path) -> None:
    incomplete = """---
id: TASK-998
title: Incomplete
type: task
status: in_progress
task_type: GENERAL
---
## I. WHAT (Definition & Scope)
### 1. Goal
Do thing.
### 2. Functional & Technical Acceptance Criteria
- [ ] Unchecked AC
### 3. Architecture & Design Specification (The "Design-Freeze")
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required |
  | :--- | :--- | :--- | :--- | :--- |
  | N/A — docs/markdown only | - | 0 | 0 | Keep |
## II. HOW (Implementation Log)
- [ ] Not done
## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`
### 3. Test & Verification Output
```bash
# empty
```
## IV. Retrospective & Efficiency Analysis
## V. Post-Implementation & Archiving
"""
    with pytest.raises(RuntimeError, match="Archive Gate Failure"):
        validate_archive_gate(content=incomplete, task_file=tmp_path / "TASK-998.md", repo_root=tmp_path)


def test_validate_archive_gate_passes_complete_general_task(tmp_path: Path) -> None:
    complete = """---
id: TASK-998
title: Complete
type: task
status: in_progress
task_type: GENERAL
---
## I. WHAT (Definition & Scope)
### 1. Goal
Do thing.
### 2. Functional & Technical Acceptance Criteria
- [x] Checked AC
### 3. Architecture & Design Specification (The "Design-Freeze")
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required |
  | :--- | :--- | :--- | :--- | :--- |
  | N/A — docs/markdown only | - | 0 | 0 | Keep |
## II. HOW (Implementation Log)
- [x] Done
## III. QA (Validation & Quality Gate)
- [x] `poetry run python run_qa.py`
### 3. Test & Verification Output
```bash
All checks passed.
```
## IV. Retrospective & Efficiency Analysis
## V. Post-Implementation & Archiving
"""
    stamp_path = tmp_path / "build" / "qa_last_run.json"
    stamp_path.parent.mkdir(parents=True, exist_ok=True)
    content_hash = compute_qa_content_hash(repo_root=tmp_path)
    stamp_path.write_text(
        json.dumps({"mode": "full", "passed": True, "git_head": None, "content_hash": content_hash}) + "\n",
        encoding="utf-8",
    )
    validate_archive_gate(content=complete, task_file=tmp_path / "TASK-998.md", repo_root=tmp_path)


def test_main_exits_cleanly_on_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify CLI main() prints clean error message to stderr and exits 1 without traceback."""
    monkeypatch.setattr(sys, "argv", ["finalize_task.py", "TASK-999"])
    monkeypatch.setattr(
        finalize_task_mod,
        "finalize_task",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("Archive gate failed cleanly.")),
    )

    with pytest.raises(SystemExit) as exc_info:
        finalize_task_mod.main()

    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "Archive gate failed cleanly." in captured.err
    assert "Traceback" not in captured.err


def test_is_linked_worktree_detects_primary_vs_linked(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify is_linked_worktree distinguishes primary checkout from linked worktree."""
    primary_git = tmp_path / ".git"
    linked_git = tmp_path / ".git" / "worktrees" / "wt-288"

    class _DummyRes:
        def __init__(self, *, stdout: str, returncode: int = 0) -> None:
            self.stdout = stdout
            self.returncode = returncode

    primary_calls = iter([_DummyRes(stdout=str(primary_git)), _DummyRes(stdout=str(primary_git))])
    monkeypatch.setattr(finalize_task_mod, "run_git_cmd", lambda *_a, **_kw: next(primary_calls))
    assert finalize_task_mod.is_linked_worktree(repo_root=tmp_path) is False

    linked_calls = iter([_DummyRes(stdout=str(linked_git)), _DummyRes(stdout=str(primary_git))])
    monkeypatch.setattr(finalize_task_mod, "run_git_cmd", lambda *_a, **_kw: next(linked_calls))
    assert finalize_task_mod.is_linked_worktree(repo_root=tmp_path) is True


def test_resolve_worktree_finalization_options_disables_merge_and_global_reports_in_linked_worktree(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Linked worktrees auto-disable merge_to_main and global report rendering; primary preserves flags."""
    monkeypatch.setattr(finalize_task_mod, "is_linked_worktree", lambda **_kw: True)
    assert finalize_task_mod.resolve_worktree_finalization_options(repo_root=tmp_path, merge_to_main=True) == (
        True,
        False,
        False,
    )

    monkeypatch.setattr(finalize_task_mod, "is_linked_worktree", lambda **_kw: False)
    assert finalize_task_mod.resolve_worktree_finalization_options(repo_root=tmp_path, merge_to_main=True) == (
        False,
        True,
        True,
    )
    assert finalize_task_mod.resolve_worktree_finalization_options(repo_root=tmp_path, merge_to_main=False) == (
        False,
        False,
        True,
    )
