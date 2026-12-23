"""Unit tests for tools.ase_compliance.governance.task.validator (HRN-TSK-001)."""

from __future__ import annotations

import json
from pathlib import Path

from tools.ase_compliance.governance.task.qa_hash import compute_qa_content_hash
from tools.ase_compliance.governance.task.validator import (
    BUG_FIX_QA_CHECKBOX,
    HARNESS_QA_CHECKBOX,
    REFACTORING_QA_CHECKBOX,
    SUBAGENT_AUDIT_QA_CHECKBOX,
    main,
    validate_task_content,
    validate_task_file,
)


def _make_base_task(
    *,
    task_id: str = "TASK-999",
    task_type: str = "GENERAL",
    goal: str = "Deliver a clean, bounded improvement.",
    ac_checked: bool = False,
    extra_i3: str = "",
    module_row: str = "| `tools/example.py` | Source | 10 | ~5 | Keep |",
    how_checked: bool = False,
    qa_checked: bool = False,
    extra_qa: str = "",
    qa_output: str = "All checks passed.",
) -> str:
    ac_box = "x" if ac_checked else " "
    how_box = "x" if how_checked else " "
    qa_box = "x" if qa_checked else " "
    return f"""---
id: {task_id}
title: Sample Task
type: task
status: planned
task_type: {task_type}
description: "Sample task."
tags: [task]
---

# {task_id}: Sample Task

## I. WHAT (Definition & Scope)

### 1. Goal
{goal}

### 2. Functional & Technical Acceptance Criteria
- [{ac_box}] Concrete observable criterion verified.

### 3. Architecture & Design Specification (The "Design-Freeze")
{extra_i3}
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required |
  | :--- | :--- | :--- | :--- | :--- |
  {module_row}

## II. HOW (Implementation Log)
- [{how_box}] Implemented changes.

## III. QA (Validation & Quality Gate)
### 1. Automated Verification
- [{qa_box}] **Static Code Analysis:** `poetry run python run_qa.py`
{extra_qa}

### 3. Test & Verification Output
```bash
{qa_output}
```

## IV. Retrospective & Efficiency Analysis
- None

## V. Post-Implementation & Archiving
- [ ] Archive logs.
"""


def _write_fake_spec(*, repo_root: Path, spec_id: str = "F-DSN-SHELL-001") -> None:
    spec_dir = repo_root / "docs" / "product" / "specs" / "dsn"
    spec_dir.mkdir(parents=True, exist_ok=True)
    spec_file = spec_dir / "DSN-SHELL.md"
    spec_file.write_text(
        f"""---
id: SPEC-DSN-SHELL
title: Shell Spec
type: specification
status: active
context_id: DSN-SHELL
---

### {spec_id}: Shell Feature
- **Status:** DEFINED
- **Hash:** `abcde`

Feature description text.

| ID | Constraint | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `{spec_id}-C-001` | Must display coordinates. | `DEFINED` | `false` | `12345` |
""",
        encoding="utf-8",
    )


def _write_lessons(*, repo_root: Path, content: str) -> None:
    ll_dir = repo_root / "docs" / "engineering"
    ll_dir.mkdir(parents=True, exist_ok=True)
    (ll_dir / "lessons_learned.md").write_text(content, encoding="utf-8")


class TestDraftStage:
    """Tests for --stage draft validation."""

    def test_valid_general_draft_passes(self, tmp_path: Path) -> None:
        content = _make_base_task(task_type="GENERAL")
        result = validate_task_content(content=content, task_path=tmp_path / "TASK-999.md", stage="draft")
        assert result.is_valid
        assert result.task_type == "GENERAL"

    def test_invalid_task_type_fails_draft(self, tmp_path: Path) -> None:
        content = _make_base_task(task_type="UNKNOWN_TYPE")
        result = validate_task_content(content=content, task_path=tmp_path / "TASK-999.md", stage="draft")
        assert not result.is_valid
        assert any(i.code == "TSK-DRAFT-004" for i in result.issues)

    def test_missing_top_section_fails_draft(self, tmp_path: Path) -> None:
        content = _make_base_task().replace("## V. Post-Implementation & Archiving", "## V. Missing")
        result = validate_task_content(content=content, task_path=tmp_path / "TASK-999.md", stage="draft")
        assert not result.is_valid
        assert any(i.code == "TSK-DRAFT-005" for i in result.issues)

    def test_invalid_task_id_format_fails_draft(self, tmp_path: Path) -> None:
        content = _make_base_task(task_id="FOO-1")
        result = validate_task_content(content=content, task_path=tmp_path / "FOO-1.md", stage="draft")
        assert not result.is_valid
        assert any(i.code == "TSK-DRAFT-006" for i in result.issues)


class TestReadyStage:
    """Tests for --stage ready validation across all 5 task types."""

    def test_general_allows_docs_only_module_size(self, tmp_path: Path) -> None:
        content = _make_base_task(
            task_type="GENERAL",
            module_row="| N/A — docs/markdown only | - | 0 | 0 | Keep |",
        )
        result = validate_task_content(content=content, task_path=tmp_path / "TASK-999.md", stage="ready")
        assert result.is_valid

    def test_bug_fix_rejects_docs_only_module_size_and_bold_ellipsis(self, tmp_path: Path) -> None:
        unedited_bug = """
#### Bug Reproduction & Root Cause
- **Observed Behavior:** ...
- **Expected Behavior:** ...
- **Root Cause Hypothesis:** ...

- [ ] **WP1: Reproduction**
  - Tests: `tests/functional/unit/test_demo.py`
"""
        content = _make_base_task(
            task_type="BUG_FIX",
            extra_i3=unedited_bug,
            module_row="| N/A — docs/markdown only | - | 0 | 0 | Keep |",
        )
        result = validate_task_content(content=content, task_path=tmp_path / "TASK-999.md", stage="ready")
        assert not result.is_valid
        codes = {i.code for i in result.issues}
        assert "TSK-READY-007" in codes
        assert "TSK-READY-BUG-001" in codes

    def test_placeholder_module_size_fails_ready(self, tmp_path: Path) -> None:
        content = _make_base_task(module_row="| [To be populated during review] | - | - | - | - |")
        result = validate_task_content(content=content, task_path=tmp_path / "TASK-999.md", stage="ready")
        assert not result.is_valid
        assert any(i.code == "TSK-READY-006" for i in result.issues)

    def test_feature_implementation_requires_valid_spec_matrix(self, tmp_path: Path) -> None:
        _write_fake_spec(repo_root=tmp_path, spec_id="F-DSN-SHELL-001")
        valid_matrix = """
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-SHELL-001-C-001` | Constraint | Coordinates | [ ] | [ ] | [ ] |
"""
        ok_res = validate_task_content(
            content=_make_base_task(task_type="FEATURE_IMPLEMENTATION", extra_i3=valid_matrix),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
            repo_root=tmp_path,
        )
        assert ok_res.is_valid

        bad_matrix = valid_matrix.replace("F-DSN-SHELL-001-C-001", "F-DOES-NOT-EXIST-001")
        bad_res = validate_task_content(
            content=_make_base_task(task_type="FEATURE_IMPLEMENTATION", extra_i3=bad_matrix),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
            repo_root=tmp_path,
        )
        assert not bad_res.is_valid
        assert any(i.code == "TSK-READY-FEAT-003" for i in bad_res.issues)

    def test_bug_fix_requires_repro_section_and_wp1_test(self, tmp_path: Path) -> None:
        bug_i3 = """
#### Bug Reproduction & Root Cause
- **Observed Behavior:** Crash on click.
- **Expected Behavior:** Opens dialog.
- **Root Cause Hypothesis:** Missing null check.

- [ ] **WP1: Reproduction Test**
  - Tests: `tests/functional/unit/pacdesigner/test_dialog.py`
"""
        ok_res = validate_task_content(
            content=_make_base_task(task_type="BUG_FIX", extra_i3=bug_i3),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
        )
        assert ok_res.is_valid

        missing_wp1 = validate_task_content(
            content=_make_base_task(task_type="BUG_FIX"),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
        )
        assert not missing_wp1.is_valid
        codes = {i.code for i in missing_wp1.issues}
        assert "TSK-READY-BUG-001" in codes
        assert "TSK-READY-BUG-002" in codes

    def test_refactoring_requires_invariants(self, tmp_path: Path) -> None:
        ref_i3 = """
#### Behavior-Preservation Invariants
- Public API signatures remain unchanged.
"""
        assert validate_task_content(
            content=_make_base_task(task_type="REFACTORING", extra_i3=ref_i3),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
        ).is_valid

        fail = validate_task_content(
            content=_make_base_task(task_type="REFACTORING"),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
        )
        assert not fail.is_valid
        assert any(i.code == "TSK-READY-REF-001" for i in fail.issues)

    def test_harness_optimization_requires_scope(self, tmp_path: Path) -> None:
        hrn_i3 = """
#### Target Friction / Governance Scope
- **Source / Trigger:** LL-IMP-017
- **Affected Skills / Scripts / Rules:** tools/task_governance/validator.py
"""
        assert validate_task_content(
            content=_make_base_task(task_type="HARNESS_OPTIMIZATION", extra_i3=hrn_i3),
            task_path=tmp_path / "TASK-999.md",
            stage="ready",
        ).is_valid


class TestArchiveStage:
    """Tests for --stage archive completion proofs."""

    def test_archive_passes_for_complete_bug_fix(self, tmp_path: Path) -> None:
        _write_lessons(repo_root=tmp_path, content="Audited TASK-999.")
        bug_i3 = """
#### Bug Reproduction & Root Cause
- **Observed Behavior:** Crash on click.
- **Expected Behavior:** Opens dialog.
- **Root Cause Hypothesis:** Missing null check.

- [x] **WP1: Reproduction Test**
  - Tests: `tests/functional/unit/pacdesigner/test_dialog.py`
"""
        content = _make_base_task(
            task_type="BUG_FIX",
            ac_checked=True,
            extra_i3=bug_i3,
            how_checked=True,
            qa_checked=True,
            extra_qa=f"- [x] {BUG_FIX_QA_CHECKBOX}",
        )
        result = validate_task_content(
            content=content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
        )
        assert result.is_valid

    def test_archive_rejects_unchecked_matrix_and_missing_checkboxes(self, tmp_path: Path) -> None:
        _write_fake_spec(repo_root=tmp_path, spec_id="F-DSN-SHELL-001")
        _write_lessons(repo_root=tmp_path, content="Audited TASK-999.")
        matrix = """
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-SHELL-001` | Feature | Shell | [x] | [ ] | [x] |
"""
        content = _make_base_task(
            task_type="FEATURE_IMPLEMENTATION",
            ac_checked=True,
            extra_i3=matrix,
            how_checked=True,
            qa_checked=True,
        )
        result = validate_task_content(
            content=content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
            check_spec_drift=False,
        )
        assert not result.is_valid
        assert any(i.code == "TSK-ARCH-FEAT-001" for i in result.issues)
        assert any(i.code == "TSK-ARCH-AUDIT-001" for i in result.issues)

    def test_archive_checks_refactoring_and_harness_checkboxes(self, tmp_path: Path) -> None:
        _write_lessons(repo_root=tmp_path, content="Audited TASK-999.")
        ref_content = _make_base_task(
            task_type="REFACTORING",
            ac_checked=True,
            extra_i3="#### Behavior-Preservation Invariants\n- Keep API.",
            how_checked=True,
            qa_checked=True,
            extra_qa=f"- [x] {REFACTORING_QA_CHECKBOX}\n- [x] {SUBAGENT_AUDIT_QA_CHECKBOX}",
        )
        assert validate_task_content(
            content=ref_content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
        ).is_valid

        hrn_content = _make_base_task(
            task_type="HARNESS_OPTIMIZATION",
            ac_checked=True,
            extra_i3="#### Target Friction / Governance Scope\n- **Source:** LL-001",
            how_checked=True,
            qa_checked=True,
            extra_qa=f"- [x] {HARNESS_QA_CHECKBOX}\n- [x] {SUBAGENT_AUDIT_QA_CHECKBOX}",
        )
        assert validate_task_content(
            content=hrn_content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
        ).is_valid

    def test_archive_requires_subagent_audit_for_feature_refactoring_and_harness(self, tmp_path: Path) -> None:
        _write_fake_spec(repo_root=tmp_path, spec_id="F-DSN-SHELL-001")
        _write_lessons(repo_root=tmp_path, content="Audited TASK-999.")

        matrix = """
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-SHELL-001` | Feature | Shell | [x] | [x] | [x] |
"""
        cases = (
            ("FEATURE_IMPLEMENTATION", matrix, ""),
            ("REFACTORING", "#### Behavior-Preservation Invariants\n- Keep API.", f"- [x] {REFACTORING_QA_CHECKBOX}"),
            (
                "HARNESS_OPTIMIZATION",
                "#### Target Friction / Governance Scope\n- **Source:** LL-001",
                f"- [x] {HARNESS_QA_CHECKBOX}",
            ),
        )
        for task_type, extra_i3, base_qa in cases:
            missing_audit = _make_base_task(
                task_type=task_type,
                ac_checked=True,
                extra_i3=extra_i3,
                how_checked=True,
                qa_checked=True,
                extra_qa=f"{base_qa}\n- [ ] {SUBAGENT_AUDIT_QA_CHECKBOX}".strip(),
            )
            failed = validate_task_content(
                content=missing_audit,
                task_path=tmp_path / "TASK-999.md",
                stage="archive",
                repo_root=tmp_path,
                check_spec_drift=False,
            )
            assert not failed.is_valid
            assert any(i.code == "TSK-ARCH-AUDIT-001" for i in failed.issues)

            with_audit = _make_base_task(
                task_type=task_type,
                ac_checked=True,
                extra_i3=extra_i3,
                how_checked=True,
                qa_checked=True,
                extra_qa=f"{base_qa}\n- [x] {SUBAGENT_AUDIT_QA_CHECKBOX}".strip(),
            )
            passed = validate_task_content(
                content=with_audit,
                task_path=tmp_path / "TASK-999.md",
                stage="archive",
                repo_root=tmp_path,
                check_spec_drift=False,
            )
            assert passed.is_valid

    def test_archive_qa_stamp_validation(self, tmp_path: Path) -> None:
        _write_lessons(repo_root=tmp_path, content="Audited TASK-999.")
        content = _make_base_task(task_type="GENERAL", ac_checked=True, how_checked=True, qa_checked=True)

        # Missing stamp fails
        missing = validate_task_content(
            content=content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
            check_qa_stamp=True,
        )
        assert not missing.is_valid
        assert any(i.code == "TSK-ARCH-006" for i in missing.issues)

        # Preflight-only stamp fails
        stamp_path = tmp_path / "build" / "qa_last_run.json"
        stamp_path.parent.mkdir(parents=True, exist_ok=True)
        stamp_path.write_text(json.dumps({"mode": "preflight", "passed": True, "git_head": None}), encoding="utf-8")
        preflight = validate_task_content(
            content=content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
            check_qa_stamp=True,
        )
        assert not preflight.is_valid
        assert any(i.code == "TSK-ARCH-006" for i in preflight.issues)

        # Passing full stamp passes
        content_hash = compute_qa_content_hash(repo_root=tmp_path)
        stamp_path.write_text(
            json.dumps({"mode": "full", "passed": True, "git_head": None, "content_hash": content_hash}),
            encoding="utf-8",
        )
        ok = validate_task_content(
            content=content,
            task_path=tmp_path / "TASK-999.md",
            stage="archive",
            repo_root=tmp_path,
            check_qa_stamp=True,
        )
        assert ok.is_valid


class TestValidatorCli:
    """Tests for CLI entry point and file helper."""

    def test_cli_json_output_and_exit_code(self, tmp_path: Path, capsys: object) -> None:
        task_file = tmp_path / "TASK-999.md"
        task_file.write_text(_make_base_task(task_type="GENERAL"), encoding="utf-8")
        assert validate_task_file(task_path=task_file, stage="ready").is_valid
        code = main(argv=[str(task_file), "--stage", "ready", "--json"])
        assert code == 0
        captured = capsys.readouterr()  # type: ignore[attr-defined]
        payload = json.loads(captured.out)
        assert payload["valid"] is True
        assert payload["stage"] == "ready"
