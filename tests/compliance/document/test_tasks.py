"""Compliance tests for task lifecycle and git branch hygiene (DOC-TSK-001)."""

import re
import subprocess

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT


@pytest.mark.compliance("DOC-TSK-001-C-01")
def test_active_task_and_branch_matching() -> None:
    """Verifies that only 1 active task exists and branch matches active task ID if src/ or tests/ are modified."""
    active_tasks_dir = PROJECT_ROOT / "docs" / "engineering" / "tasks" / "active"

    active_tasks = [f for f in active_tasks_dir.glob("*.md") if f.name.startswith("TASK-") and f.name != ".gitkeep"]

    # Rule 1: At most 1 active task is allowed at any time
    assert len(active_tasks) <= 1, (
        f"Multiple active tasks detected in '{active_tasks_dir.relative_to(PROJECT_ROOT)}': "
        f"{[t.name for t in active_tasks]}. Only one task may be active at a time."
    )

    # Determine current git branch
    try:
        branch_proc = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True,
            text=True,
            check=True,
            cwd=str(PROJECT_ROOT),
        )
        current_branch = branch_proc.stdout.strip()
    except Exception:
        # Graceful fallback if git is unavailable
        return

    # Determine modified files in src/ or tests/ (working tree changes or commits diverged from main)
    try:
        status_proc = subprocess.run(
            ["git", "status", "--porcelain", "src", "tests"],
            capture_output=True,
            text=True,
            check=True,
            cwd=str(PROJECT_ROOT),
        )
        dirty_code_files = [line.strip() for line in status_proc.stdout.splitlines() if line.strip()]
    except Exception:
        dirty_code_files = []

    # If an active task exists:
    if len(active_tasks) == 1:
        active_task_file = active_tasks[0]
        # Extract task ID (e.g. TASK-076 from TASK-076-slug.md)
        parts = active_task_file.stem.split("-")
        task_id = f"{parts[0]}-{parts[1]}".lower()

        # If code in src/ or tests/ was touched:
        if dirty_code_files or current_branch != "main":
            assert current_branch.lower() != "main", (
                f"Active task '{active_task_file.name}' is in progress with code modifications, "
                f"but current branch is 'main'. Please use a feature/fix branch containing '{task_id}'."
            )
            assert task_id in current_branch.lower(), (
                f"Branch name mismatch: Current branch '{current_branch}' does not contain "
                f"the active task ID prefix '{task_id}' (e.g. 'feat/{task_id}-...')."
            )
    else:
        # No active task: forbid uncommitted changes in src/ or tests/ on main
        if current_branch.lower() == "main":
            assert not dirty_code_files, (
                f"Uncommitted code modifications detected on branch 'main' without an active task: "
                f"{dirty_code_files}. Create an active task and branch first."
            )


@pytest.mark.compliance("DOC-TSK-001-C-02")
def test_task_template_structure_compliance() -> None:
    """Verifies that task_template.md defines Section IV Retrospective and Section V Archiving."""
    template_path = PROJECT_ROOT / "docs" / "engineering" / "tasks" / "task_template.md"
    assert template_path.exists(), "task_template.md must exist."

    content = template_path.read_text(encoding="utf-8")
    assert "## IV. Retrospective & Efficiency Analysis" in content, (
        "task_template.md must include Section IV: Retrospective & Efficiency Analysis"
    )
    assert "## V. Post-Implementation & Archiving" in content, (
        "task_template.md must include Section V: Post-Implementation & Archiving"
    )
    assert "Preparation Conversation ID:" in content, (
        "task_template.md must include Preparation Conversation ID in metadata"
    )
    assert "Implementation Conversation ID:" in content, (
        "task_template.md must include Implementation Conversation ID in metadata"
    )
    assert "Retrospective Conversation ID:" in content, (
        "task_template.md must include Retrospective Conversation ID in metadata"
    )


@pytest.mark.compliance("DOC-TSK-004-C-01")
def test_loop_detector_advisories_compliance() -> None:
    """Verifies that loop detector hook and tests exist and cover AST advisories (DOC-TSK-004-C-01)."""
    script_path = PROJECT_ROOT / "scripts" / "loop_detector.py"
    test_path = PROJECT_ROOT / "tests" / "scripts" / "test_loop_detector.py"
    hooks_path = PROJECT_ROOT / ".agents" / "hooks.json"

    assert script_path.exists(), "scripts/loop_detector.py must exist."
    assert test_path.exists(), "tests/scripts/test_loop_detector.py must exist."
    assert hooks_path.exists(), ".agents/hooks.json must exist."

    content = script_path.read_text(encoding="utf-8")
    assert "_check_broad_view_advisory" in content, "loop_detector.py must check broad view advisory."
    assert "ADVISORY: BROAD_VIEW" in content, "loop_detector.py must contain broad view advisory identifier."
    assert "ADVISORY: MULTI_VIEW" in content, "loop_detector.py must contain multi view advisory identifier."


@pytest.mark.compliance("DOC-TSK-005-C-01")
def test_bugfix_tasks_require_reproduction_test_workpackage() -> None:
    """Verifies that active and planned BUG_FIX tasks dedicate WP1 to bug reproduction / regression testing."""
    tasks_dir = PROJECT_ROOT / "docs" / "engineering" / "tasks"
    candidate_files = list((tasks_dir / "active").glob("*.md")) + list((tasks_dir / "planned").glob("*.md"))

    reproduction_keywords = ("reproduc", "regression", "test")

    for task_file in candidate_files:
        content = task_file.read_text(encoding="utf-8")
        if "task_type: BUG_FIX" not in content and "task_type: 'BUG_FIX'" not in content:
            continue

        # Look for Work Package 1 declaration
        wp1_match = re.search(r"\*\*(?:WP1|Work Package 1)[^:]*:\s*([^\n]+)\*\*", content, re.IGNORECASE)
        if not wp1_match:
            continue

        wp1_title = wp1_match.group(1).lower()
        has_repro_intent = any(keyword in wp1_title for keyword in reproduction_keywords)

        assert has_repro_intent, (
            f"{task_file.name}: Task of type BUG_FIX with Work Packages must dedicate WP1 "
            f"to bug reproduction/regression testing (DOC-TSK-005). Found WP1: '{wp1_match.group(1)}'"
        )
