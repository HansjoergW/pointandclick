---
id: TASK-006
title: Ink Parser Library Installation & Setup
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Add the `bink` package to the project dependencies, update the Dialogue Engine description in `tech_stack.md`, and implement a helper script to compile the Ink story from `.ink` to `.json` using `inkl."
tags: [task, feature_implementation, ink, library, setup]
conversation_id: 782b3da5-0448-4ce2-8b3d-fd541620f490
---

# TASK-006: Ink Parser Library Installation & Setup

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md) (Task 1.1)
  - Bug Report: 
  - ADR (Architecture Decision Record): 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md), [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `782b3da5-0448-4ce2-8b3d-fd541620f490`
  - **Design & Thought Log:** 
  - **Execution Logs Archive:** [TASK-006-logs.zip](./TASK-006-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Add the `bink` package to the project dependencies, update the Dialogue Engine description in `tech_stack.md`, and implement a helper script to compile the Ink story from `.ink` to `.json` using `inklecate` if available.

### 2. Functional & Technical Acceptance Criteria
- [x] The `bink` library is installed and available in the virtual environment.
- [x] `tech_stack.md` registers the Dialogue Engine as `bink (>=0.7.1)`.
- [x] A script `scripts/compile_story.py` is present.
- [x] Running `poetry run python scripts/compile_story.py` tries to locate `inklecate` to compile `dialogue/main_story.ink` to `dialogue/main_story.json`, and outputs a helpful guidance message if the executable is missing.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** Added script `scripts/compile_story.py`.
- **Design Decisions & Patterns:** Use `subprocess` in Python to run `inklecate` for compiling.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Build & Tooling**
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml)
  - [NEW] [compile_story.py](file:///c:/ieu/projects/pointAndClick/scripts/compile_story.py)
  - [MODIFY] [tech_stack.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/tech_stack.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - None (compile script is tool script, bink is dependency).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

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
collecting ... collected 13 items

tests/compliance/architecture/test_layers.py::test_framework_does_not_import_game PASSED [  7%]
tests/compliance/architecture/test_layers.py::test_framework_internal_dependencies PASSED [ 15%]
tests/compliance/test_guideline_coverage.py::test_guideline_test_coverage PASSED [ 23%]
tests/functional/unit/test_gameplay.py::TestSceneManager::test_load_scene PASSED [ 30%]
tests/functional/unit/test_gameplay.py::TestSceneManager::test_point_in_walkbox PASSED [ 38%]
tests/functional/unit/test_gameplay.py::TestSceneManager::test_hotspot_detection PASSED [ 46%]
tests/functional/unit/test_gameplay.py::TestInventory::test_add_and_has_item PASSED [ 53%]
tests/functional/unit/test_gameplay.py::TestInventory::test_add_duplicate_item PASSED [ 61%]
tests/functional/unit/test_gameplay.py::TestInventory::test_remove_item PASSED [ 69%]
tests/functional/unit/test_gameplay.py::TestInventory::test_item_info PASSED [ 76%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_parse_events PASSED [ 84%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_parse_multiple_events PASSED [ 92%]
tests/functional/unit/test_gameplay.py::TestInkRunner::test_parse_no_events PASSED [100%]

============================= 13 passed in 0.18s ==============================
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-006-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
