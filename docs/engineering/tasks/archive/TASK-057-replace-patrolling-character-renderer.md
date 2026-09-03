---
id: TASK-057
title: Replace PatrollingCharacterRenderer with MovingCharacterRenderer
type: task
status: completed
task_type: REFACTORING
description: "Remove the legacy `PatrollingCharacterRenderer` and `PatrollingCharacterDrawingModel` (`type: "patrolling_character"`). Standardize all patrolling and scenery character rendering on `MovingCharacterRe."
tags: [task, refactoring, replace, patrolling, character, renderer]
conversation_id: 4e12120f-ae47-4934-9ea2-4ad429cea068
---

# TASK-057: Replace PatrollingCharacterRenderer with MovingCharacterRenderer

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: 
  - Bug Report: 
  - ADR (Architecture Decision Record): 
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `4e12120f-ae47-4934-9ea2-4ad429cea068`
  - **Design & Thought Log:** 
  - **Execution Logs Archive:** [TASK-057-logs.zip](./TASK-057-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Remove the legacy `PatrollingCharacterRenderer` and `PatrollingCharacterDrawingModel` (`type: "patrolling_character"`). Standardize all patrolling and scenery character rendering on `MovingCharacterRenderer` and `MovingCharacterDrawingModel` with `movement.type: "patrol"`.

### 2. Functional & Technical Acceptance Criteria
- [x] `PatrollingCharacterRenderer` and `PatrollingCharacterDrawingModel` are removed from the framework codebase (`renderers.py`, `models.py`, `scene_section.py`).
- [x] `scene.schema.json` is updated so that scenery drawings only allow `static_img_object` and `moving_character`.
- [x] All scene files (e.g. `room_alley.json`) using `patrolling_character` are updated to `moving_character` with `movement: { "type": "patrol", "waypoints": [...], "mode": "..." }`.
- [x] All unit and functional tests referencing `PatrollingCharacterRenderer` or `PatrollingCharacterDrawingModel` are updated to use `MovingCharacterDrawingModel`.
- [x] Full automated test suite and QA runner (`run_qa.py`) pass with 0 errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Remove `PatrollingCharacterDrawingModel` from `src/pacframework/core/json/models.py`.
  - Update `DrawingModel` union to `StaticImageDrawingModel | MovingCharacterDrawingModel`.
  - Update `data/schemas/scene.schema.json` drawing enum and definitions.
- **Rendering & Scene Loading:**
  - In `src/pacframework/rendering/renderers.py`, remove `PatrollingCharacterRenderer`.
  - In `src/pacframework/core/scene/scene_section.py`, remove handling and imports for `PatrollingCharacterDrawingModel` and `PatrollingCharacterRenderer`.
- **Assets / Scene Data:**
  - `assets/data/scenes/room_alley.json`: migrate the `rat` drawing to `type: "moving_character"` with `movement: { "type": "patrol", "waypoints": [[200, 30], [400, 30]], "mode": "pingpong" }`.
- **Tests:**
  - Update `tests/functional/unit/test_npc_movement.py` and `tests/functional/unit/test_dynamic_hotspots.py` to use `MovingCharacterDrawingModel`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.core.json**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
- [x] **Component: pacframework.rendering**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
- [x] **Component: pacframework.core.scene**
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
- [x] **Component: data.schemas**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
- [x] **Component: assets.data.scenes**
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_alley.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_npc_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_npc_movement.py)
  - [MODIFY] [test_dynamic_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_dynamic_hotspots.py)

### 3. Execution Log / Notes
- Replaced `PatrollingCharacterDrawingModel` in models.py and removed `PatrollingCharacterRenderer` in renderers.py.
- Updated `scene.schema.json` to disallow `patrolling_character` and rely only on `moving_character` with patrol movement config.
- Migrated `room_alley.json` rat definition and updated unit tests to use `MovingCharacterDrawingModel`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets requirements.

### 3. Test & Verification Output
```bash
====================== 89 passed, 116 warnings in 14.47s ======================

========================================================================
  Point & Click Adventure - QA Check
========================================================================

========================================================================
  Ruff Format Check
========================================================================
  Command: python -m ruff format --check src/ tests/
  -> Ruff Format Check: PASSED

========================================================================
  Ruff Lint Check
========================================================================
  Command: python -m ruff check src/ tests/
  -> Ruff Lint Check: PASSED

========================================================================
  Pyright Type Check
========================================================================
  Command: python -m pyright src/
  -> Pyright Type Check: PASSED

========================================================================
  Pytest + Coverage
========================================================================
  Command: python -m pytest tests/ -v --tb=short
  -> Pytest + Coverage: PASSED

========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-057-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
