"""Unit tests for .agents/skills/create-task/scripts/create_task.py (HRN-TSK-001)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
from tests.support.paths import REPO_ROOT

from tools.ase_compliance.governance.task.validator import (
    BUG_FIX_QA_CHECKBOX,
    HARNESS_QA_CHECKBOX,
    REFACTORING_QA_CHECKBOX,
    SUBAGENT_AUDIT_QA_CHECKBOX,
    VALID_TASK_TYPES,
    validate_task_file,
)

CREATE_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "create-task" / "scripts"
if str(CREATE_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(CREATE_SCRIPTS_DIR))

from create_task import (  # pyright: ignore[reportMissingImports]  # ruff: ignore[module-import-not-at-top-of-file]
    compute_next_task_number,
    scaffold_task,
    slugify_title,
)


def _init_fake_repo(tmp_path: Path) -> Path:
    tasks_root = tmp_path / "docs" / "engineering" / "tasks"
    for sub in ("planned", "active", "archive"):
        (tasks_root / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT / "docs" / "engineering" / "tasks" / "task_template.md", tasks_root / "task_template.md")
    return tmp_path


def test_slugify_and_next_task_number(tmp_path: Path) -> None:
    repo = _init_fake_repo(tmp_path)
    tasks_root = repo / "docs" / "engineering" / "tasks"
    (tasks_root / "archive" / "TASK-042-old.md").write_text("", encoding="utf-8")
    (tasks_root / "planned" / "TASK-050-plan.md").write_text("", encoding="utf-8")
    (tasks_root / "active" / "TASK-049-act.md").write_text("", encoding="utf-8")

    assert compute_next_task_number(tasks_root=tasks_root) == 51
    assert slugify_title(title="Fix: Canvas Zoom & Scroll!") == "fix-canvas-zoom-scroll"


@pytest.mark.parametrize("task_type", VALID_TASK_TYPES)
def test_scaffold_task_all_types_pass_draft_validation(tmp_path: Path, task_type: str) -> None:
    repo = _init_fake_repo(tmp_path)
    created = scaffold_task(
        title=f"Sample {task_type} Work",
        task_type=task_type,
        repo_root=repo,
        conversation_id="conv-test-123",
    )
    assert created.is_file()
    assert created.name.startswith("TASK-001-")

    result = validate_task_file(task_path=created, stage="draft", repo_root=repo)
    assert result.is_valid
    assert result.task_type == task_type

    content = created.read_text(encoding="utf-8")
    assert "`conv-test-123`" in content
    if task_type == "FEATURE_IMPLEMENTATION":
        assert "#### Spec Traceability Matrix" in content
        assert SUBAGENT_AUDIT_QA_CHECKBOX in content
    elif task_type == "BUG_FIX":
        assert "#### Bug Reproduction & Root Cause" in content
        assert BUG_FIX_QA_CHECKBOX in content
        assert SUBAGENT_AUDIT_QA_CHECKBOX not in content
    elif task_type == "REFACTORING":
        assert "#### Behavior-Preservation Invariants" in content
        assert REFACTORING_QA_CHECKBOX in content
        assert SUBAGENT_AUDIT_QA_CHECKBOX in content
    elif task_type == "HARNESS_OPTIMIZATION":
        assert "#### Target Friction / Governance Scope" in content
        assert HARNESS_QA_CHECKBOX in content
        assert SUBAGENT_AUDIT_QA_CHECKBOX in content
    elif task_type == "GENERAL":
        assert SUBAGENT_AUDIT_QA_CHECKBOX not in content
