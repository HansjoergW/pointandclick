---
id: TASK-076
title: Enforce Single Active Task & Branch Name Matching in QA Suite
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Enhance the QA check runner (`run_qa.py`) to verify workflow hygiene: 1. Exactly **zero or one active task** exists in `docs/engineering/tasks/active/`. If more than 1 task is found, the QA check fail."
tags: [task, feature_implementation, qa, active, branch, check]
conversation_id: b40571c3-2939-4373-affe-e89214a06b9c
---

# TASK-076: Enforce Single Active Task & Branch Name Matching in QA Suite

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b40571c3-2939-4373-affe-e89214a06b9c`
  - **Design & Thought Log:** [TASK-076-thoughts.md](../../../scratch/TASK-076-thoughts.md)
  - **Execution Logs Archive:** [TASK-076-logs.zip](./TASK-076-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Enhance the QA check runner (`run_qa.py`) to verify workflow hygiene:
1. Exactly **zero or one active task** exists in `docs/engineering/tasks/active/`. If more than 1 task is found, the QA check fails.
2. If an active task exists (e.g. `TASK-076-qa-active-task-and-branch-check.md`), the current git branch name must contain the matching task ID prefix (case-insensitive, e.g. `task-076` or `TASK-076`).
3. If no active task exists and there are changes in `src/` or `tests/`, the check warns or enforces dedicated task creation.

### 2. Functional & Technical Acceptance Criteria
- [x] **Single Active Task Enforcement:**
  - `run_qa.py` scans `docs/engineering/tasks/active/*.md`.
  - If $>1$ markdown task file is present in `docs/engineering/tasks/active/`, fail with `[FAIL] Multiple active tasks detected: ...`.
- [x] **Branch Name Matching:**
  - When 1 active task exists (e.g. `TASK-076-...`), extract the task ID (e.g. `TASK-076`).
  - Verify that the current git branch includes `task-076` (e.g. `feat/task-076-...`, `fix/task-076-...`, `task-076_...`).
  - If on `main` while an active task exists or if the branch name does not match the active task ID, fail with a clear diagnostic message.
- [x] **Clean Main Branch Check:**
  - If on `main` and 0 active tasks exist, verify that `src/` and `tests/` have no uncommitted changes (preserving existing safety).
- [x] **Verification & Tests:**
  - `run_qa.py` succeeds on correctly named branches with exactly one active task.
  - Failures produce clear, actionable feedback.

### 3. Architecture & Design Specification (The "Design-Freeze")
- Update `check_branch_safety()` in `run_qa.py` to `check_task_and_branch_hygiene()`.
- Add parsing for `docs/engineering/tasks/active/` to identify active task files.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Documentation
- [x] **Component: Guidelines**
  - [NEW] [task_workflow_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/task_workflow_guideline.md) (DOC-TSK-001)

#### Test Code Changes
- [x] **Component: Compliance Tests**
  - [NEW] [test_tasks.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/document/test_tasks.py) (`DOC-TSK-001-C-01`)

#### Runner Code Changes
- [x] **Component: QA Runner (`run_qa.py`)**
  - [MODIFY] [run_qa.py](file:///c:/ieu/projects/pointAndClick/run_qa.py)

### 3. Execution Log / Notes
- Created guideline rule `DOC-TSK-001` in `docs/engineering/guidelines/document/task_workflow_guideline.md`.
- Implemented compliance test `test_active_task_and_branch_matching` in `tests/compliance/document/test_tasks.py` decorated with `@pytest.mark.compliance("DOC-TSK-001-C-01")`.
  - Condition: Only enforces branch naming/safety if changes in `src/` or `tests/` are present or if an active task branch is being worked on.
  - Automatically covered by `test_guideline_coverage.py`.
- Synchronized `run_qa.py` check summary. All 211 tests passing with 92.49% coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite Execution:** `poetry run python run_qa.py` -> All passed

### 2. Compliance Check
- [x] Layer boundaries and task workflows respected.

### 3. Test & Verification Output
```text
========================================================================
  Branch & Active Task Hygiene Check
========================================================================
  [PASS] Single active task 'TASK-076-qa-active-task-and-branch-check.md' matches branch 'feat/task-076-qa-active-task-and-branch-check'.

  -> Branch & Active Task Hygiene Check: PASSED


========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
  [PASS]  Branch & Active Task Hygiene Check
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-076-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
