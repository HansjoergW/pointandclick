---
id: TASK-020
title: Run Full MVP Game Loop QA
type: task
status: completed
task_type: HARNESS_OPTIMIZATION
description: Execute full automated QA checks (Ruff Format, Ruff Lint, Pyright Type Check, Pytest unit/integration test suite) and run a full end-to-end headless Pytest integration test covering the entire MVP gam.
tags: [task, integration_testing, run, full, mvp, game]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-020: Run Full MVP Game Loop QA

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md) (Task 6.1)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-020-logs.zip](./TASK-020-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Execute full automated QA checks (Ruff Format, Ruff Lint, Pyright Type Check, Pytest unit/integration test suite) and run a full end-to-end headless Pytest integration test covering the entire MVP game loop (Street -> talk to Old Man -> navigate to Alley -> search trash can for key -> return to Street -> select key -> unlock tavern door -> enter inside tavern -> return to street).

### 2. Functional & Technical Acceptance Criteria
- [x] Add an end-to-end integration test `test_full_mvp_game_loop` in `tests/functional/unit/test_gameplay.py` validating the entire puzzle sequence headlessly.
- [x] Automated verification script `run_qa.py` passes 100% (Ruff format, Ruff lint, Pyright, Pytest).
- [x] Manual playtest instructions provided for user in-game verification.
- [x] Mark Task 6.1 complete in `docs/mvpgame/mvp_backlog.md`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - Full headless game loop simulation to guarantee no regression in puzzle state or scene transitions.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to all engineering guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Tests & Backlog**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)
  - [MODIFY] [mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md)

### 3. Execution Log / Notes
- Added `test_full_mvp_game_loop` end-to-end headless integration test method in `tests/functional/unit/test_gameplay.py`.
- Ran full QA check via `poetry run python run_qa.py` (43 Pytest unit/integration tests passed, Ruff format clean, Ruff lint clean, Pyright type check clean).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & E2E Tests:** `poetry run pytest tests/`
- [x] **Compliance & Static Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All 43 tests pass with 100% success rate.

### 3. Test & Verification Output
```text
====================== 43 passed in 5.06s ======================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-020-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-020-run-full-mvp-game-loop-qa.md`.
