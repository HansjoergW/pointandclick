---
id: TASK-007
title: Implement InkRunner Class
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement the `InkRunner` class in `src/pacframework/narrative/ink_runner.py` using `bink` to load compiled Ink story JSON files, evaluate knots/stitches, manage Ink variables, and parse embedded even."
tags: [task, feature_implementation, ink, runner, implementation]
conversation_id: 782b3da5-0448-4ce2-8b3d-fd541620f490
---

# TASK-007: Implement InkRunner Class

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md) (Task 2.1 & 2.2)
  - Bug Report: 
  - ADR (Architecture Decision Record): 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md), [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `782b3da5-0448-4ce2-8b3d-fd541620f490`
  - **Design & Thought Log:** 
  - **Execution Logs Archive:** [TASK-007-logs.zip](./TASK-007-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement the `InkRunner` class in `src/pacframework/narrative/ink_runner.py` using `bink` to load compiled Ink story JSON files, evaluate knots/stitches, manage Ink variables, and parse embedded events.

### 2. Functional & Technical Acceptance Criteria
- [x] `InkRunner` loads a compiled Ink story JSON file or raw JSON string.
- [x] `evaluate_knot(knot_name)` evaluates the specified Ink knot, returning the generated text and parsed events (e.g. `[("ADD_ITEM", "key")]`).
- [x] `get_variable(name)` and `set_variable(name, value)` read and modify Ink story state flags.
- [x] Raises `InkEvaluationError` if knot evaluation or variable access fails.
- [x] Unit tests cover story loading, knot evaluation, event parsing, and variable read/write.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** `InkRunner` class in `src/pacframework/narrative/ink_runner.py`.
- **Design Decisions & Patterns:** Use `bink.story.story_from_file` and `bink.story.Story` for narrative execution.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Narrative Framework**
  - [MODIFY] [ink_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/narrative/ink_runner.py)
  - [MODIFY] [main_story.ink](file:///c:/ieu/projects/pointAndClick/dialogue/main_story.ink)
  - [MODIFY] [main_story.json](file:///c:/ieu/projects/pointAndClick/dialogue/main_story.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Unit Tests:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
27 files already formatted
All checks passed!
0 errors, 0 warnings, 0 informations
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.1.1, pluggy-1.6.0 -- C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\ieu\projects\pointAndClick
configfile: pyproject.toml
plugins: cov-7.1.0
collecting ... collected 18 items

tests/compliance/architecture/test_layers.py::test_framework_does_not_import_game PASSED [  5%]
tests/compliance/architecture/test_layers.py::test_framework_internal_dependencies PASSED [ 11%]
tests/compliance/test_guideline_coverage.py::test_guideline_test_coverage PASSED [ 16%]
tests/functional/unit/test_gameplay.py::TestSceneManager::test_load_scene PASSED [ 22%]
tests/functional/unit/test_gameplay.py::TestSceneManager::test_point_in_walkbox PASSED [ 27%]
tests/functional/unit/test_gameplay.py::TestSceneManager::test_hotspot_detection PASSED [ 33%]
tests/functional/unit/test_gameplay.py::TestInventory::test_add_and_has_item PASSED [ 38%]
tests/functional/unit/test_gameplay.py::TestInventory::test_add_duplicate_item PASSED [ 44%]
tests/functional/unit/test_gameplay.py::TestInventory::test_remove_item PASSED [ 50%]
tests/functional/unit/test_gameplay.py::TestInventory::test_item_info PASSED [ 55%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_parse_events PASSED [ 61%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_parse_multiple_events PASSED [ 66%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_parse_no_events PASSED [ 72%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_load_story PASSED [ 77%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_load_story_not_found PASSED [ 83%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_evaluate_knot PASSED [ 88%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_get_and_set_variable PASSED [ 94%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_evaluate_knot_with_event PASSED [100%]

============================= 18 passed in 0.24s ==============================
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-007-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
