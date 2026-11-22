"""Archive-stage completion proofs and QA stamp validation (HRN-TSK-001)."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from tools.ase_compliance.governance.spec.drift import audit_spec_drift, scan_specification_items
from tools.ase_compliance.governance.task.contracts import (
    BUG_FIX_QA_CHECKBOX,
    CHECKBOX_PATTERN,
    HARNESS_QA_CHECKBOX,
    REFACTORING_QA_CHECKBOX,
    SUBAGENT_AUDIT_QA_CHECKBOX,
    SUBAGENT_AUDIT_TASK_TYPES,
    WP1_CHECKED_PATTERN,
    ValidationIssue,
    extract_section,
    has_checked_box,
    parse_spec_matrix_rows,
)

_AUTO_GENERATED_BOOKKEEPING: tuple[str, ...] = (
    "docs/engineering/lessons_learned.md",
    "notes.txt",
    "docs/product/architecture/code_index.json",
    "docs/product/architecture/test_index.json",
    "docs/product/architecture/module_map.md",
    "docs/product/architecture/module_dependencies_graph.md",
    "docs/product/architecture/dependency_graph.html",
)


def _is_bookkeeping_path(*, rel_path: str) -> bool:
    """Return True if path is a task/lessons/auto-generated index file allowed to change after QA."""
    norm = rel_path.replace("\\", "/").strip()
    return norm.startswith("docs/engineering/tasks/") or norm in _AUTO_GENERATED_BOOKKEEPING


def _validate_qa_stamp(*, repo_root: Path, issues: list[ValidationIssue]) -> None:
    """Verify build/qa_last_run.json records a passing full QA run matching latest code state."""
    stamp_path = repo_root / "build" / "qa_last_run.json"
    if not stamp_path.is_file():
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message="Missing build/qa_last_run.json. Run 'poetry run python run_qa.py' before archiving.",
                stage="archive",
            )
        )
        return

    try:
        data = json.loads(stamp_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message=f"Invalid build/qa_last_run.json: {exc}",
                stage="archive",
            )
        )
        return

    mode = data.get("mode")
    passed = data.get("passed")
    stamp_head = data.get("git_head")
    if mode != "full" or passed is not True:
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message=(
                    f"build/qa_last_run.json is not a passing full QA run "
                    f"(mode={mode!r}, passed={passed!r}). Run 'poetry run python run_qa.py'."
                ),
                stage="archive",
            )
        )
        return

    if not stamp_head:
        return

    diff_res = subprocess.run(
        ["git", "diff", "--name-only", str(stamp_head), "HEAD"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    status_res = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    changed_files: list[str] = []
    if diff_res.returncode == 0:
        changed_files.extend(ln.strip() for ln in diff_res.stdout.splitlines() if ln.strip())
    if status_res.returncode == 0:
        for raw_ln in status_res.stdout.splitlines():
            if len(raw_ln) > 3:
                changed_files.append(raw_ln[3:].strip())

    stale_files = sorted({p for p in changed_files if not _is_bookkeeping_path(rel_path=p)})
    if stale_files:
        preview = ", ".join(stale_files[:5])
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message=(
                    f"build/qa_last_run.json is stale (git_head={stamp_head[:8]}): "
                    f"non-task files changed ({preview}). Re-run 'poetry run python run_qa.py'."
                ),
                stage="archive",
            )
        )


def _validate_archive_type_specific(
    *,
    content: str,
    section_i3: str,
    section_iii: str,
    task_type: str | None,
    repo_root: Path,
    check_spec_drift: bool,
    issues: list[ValidationIssue],
) -> None:
    """Validate type-specific completion proofs for --stage archive."""
    if task_type == "FEATURE_IMPLEMENTATION":
        matrix_block = extract_section(content=content, heading="#### Spec Traceability Matrix")
        rows = parse_spec_matrix_rows(matrix_block=matrix_block)
        for spec_id, _, _, impl, tested, synced in rows:
            for col_name, col_val in (("Implemented", impl), ("Tested", tested), ("Spec Synced", synced)):
                if col_val.strip().lower() != "[x]":
                    issues.append(
                        ValidationIssue(
                            code="TSK-ARCH-FEAT-001",
                            message=f"Spec Traceability Matrix row '{spec_id}' has unchecked '{col_name}' column.",
                            stage="archive",
                        )
                    )
        if check_spec_drift:
            spec_items = scan_specification_items(
                specs_dir=repo_root / "docs" / "product" / "specs",
                repo_root=repo_root,
            )
            drift_records = audit_spec_drift(spec_items=spec_items)
            if drift_records:
                issues.append(
                    ValidationIssue(
                        code="TSK-ARCH-FEAT-002",
                        message=f"Specification drift detected ({len(drift_records)} drifted items); resolve before archiving.",
                        stage="archive",
                    )
                )
    elif task_type == "BUG_FIX":
        if not WP1_CHECKED_PATTERN.search(section_i3):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-BUG-001",
                    message="BUG_FIX requires WP1 checkbox (- [x] **WP1...) to be checked before archiving.",
                    stage="archive",
                )
            )
        if not has_checked_box(section=section_iii, substring=BUG_FIX_QA_CHECKBOX):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-BUG-002",
                    message=f"BUG_FIX Section III must check off '{BUG_FIX_QA_CHECKBOX}'.",
                    stage="archive",
                )
            )
    elif task_type == "REFACTORING":
        if not has_checked_box(section=section_iii, substring=REFACTORING_QA_CHECKBOX):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-REF-001",
                    message=f"REFACTORING Section III must check off '{REFACTORING_QA_CHECKBOX}'.",
                    stage="archive",
                )
            )
    elif task_type == "HARNESS_OPTIMIZATION":
        if not has_checked_box(section=section_iii, substring=HARNESS_QA_CHECKBOX):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-HRN-001",
                    message=f"HARNESS_OPTIMIZATION Section III must check off '{HARNESS_QA_CHECKBOX}'.",
                    stage="archive",
                )
            )

    if task_type in SUBAGENT_AUDIT_TASK_TYPES and not has_checked_box(
        section=section_iii, substring=SUBAGENT_AUDIT_QA_CHECKBOX
    ):
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-AUDIT-001",
                message=f"{task_type} Section III must check off '{SUBAGENT_AUDIT_QA_CHECKBOX}'.",
                stage="archive",
            )
        )


def validate_archive_stage(
    *,
    content: str,
    section_i2: str,
    section_i3: str,
    task_id: str | None,
    task_type: str | None,
    repo_root: Path,
    check_lessons_learned: bool,
    check_spec_drift: bool,
    check_qa_stamp: bool,
    issues: list[ValidationIssue],
) -> None:
    """Validate common and type-specific completion proofs for --stage archive."""
    for state, label in CHECKBOX_PATTERN.findall(section_i2):
        if state.lower() != "x":
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-001",
                    message=f"Unchecked Acceptance Criterion in Section I.2: '{label}'.",
                    stage="archive",
                )
            )

    section_ii = extract_section(content=content, heading="## II. HOW (Implementation Log)")
    if not any(state.lower() == "x" for state, _ in CHECKBOX_PATTERN.findall(section_ii)):
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-002",
                message="Section II (HOW) must have at least one checked implementation item (- [x]).",
                stage="archive",
            )
        )

    section_iii = extract_section(content=content, heading="## III. QA (Validation & Quality Gate)")
    if not has_checked_box(section=section_iii, substring="poetry run python run_qa.py"):
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-003",
                message="Section III (QA) must check off 'poetry run python run_qa.py'.",
                stage="archive",
            )
        )

    qa_output = extract_section(content=content, heading="### 3. Test & Verification Output")
    cleaned_output = re.sub(r"```[a-zA-Z]*", "", qa_output).strip()
    output_lines = [ln.strip() for ln in cleaned_output.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not output_lines:
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-004",
                message="Section III.3 (Test & Verification Output) must contain recorded test output.",
                stage="archive",
            )
        )

    if check_lessons_learned and task_id:
        ll_path = repo_root / "docs" / "engineering" / "lessons_learned.md"
        if ll_path.exists():
            ll_content = ll_path.read_text(encoding="utf-8")
            if task_id not in ll_content:
                issues.append(
                    ValidationIssue(
                        code="TSK-ARCH-005",
                        message=f"docs/engineering/lessons_learned.md has not been updated or audited for {task_id}.",
                        stage="archive",
                    )
                )

    if check_qa_stamp:
        _validate_qa_stamp(repo_root=repo_root, issues=issues)

    _validate_archive_type_specific(
        content=content,
        section_i3=section_i3,
        section_iii=section_iii,
        task_type=task_type,
        repo_root=repo_root,
        check_spec_drift=check_spec_drift,
        issues=issues,
    )
