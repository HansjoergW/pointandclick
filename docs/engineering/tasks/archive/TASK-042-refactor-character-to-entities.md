---
id: TASK-042
title: Refactor Character to Entities and Separate Rendering
type: task
status: completed
task_type: REFACTORING
description: "Refactor `src/pacframework/core/navigation/character.py` by renaming it to `entities.py` and moving it to `src/pacframework/core/scene/` to better reflect its role in the scene graph. Additionally, se."
tags: [task, refactoring, refactor, character, entities]
conversation_id: 18095052-03db-44c7-8bd3-6e7e1fb27a34
---

# TASK-042: Refactor Character to Entities and Separate Rendering

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `18095052-03db-44c7-8bd3-6e7e1fb27a34`
  - **Design & Thought Log:** [TASK-042-thoughts.md](../../../scratch/TASK-042-thoughts.md)
  - **Execution Logs Archive:** [TASK-042-logs.zip](./TASK-042-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor `src/pacframework/core/navigation/character.py` by renaming it to `entities.py` and moving it to `src/pacframework/core/scene/` to better reflect its role in the scene graph. Additionally, separate Arcade-based rendering logic from `entities.py` into `src/pacframework/rendering/renderers.py` to maintain a strict decoupled architecture under `pacframework/core` as defined by `ARC-LAY-005`.

### 2. Functional & Technical Acceptance Criteria
- [x] Rename `character.py` to `entities.py` and move it to `src/pacframework/core/scene/`.
- [x] Remove all `arcade` imports and direct rendering method implementations (e.g. `draw()`) from `entities.py`.
- [x] Move the `draw()` logic of `MovingEntity` and any derived classes to a dedicated renderer class or function under `src/pacframework/rendering/renderers.py`.
- [x] Update all import references across `src/pacframework/`, `src/game/`, and all tests.
- [x] Ensure all compliance tests (including `test_layers.py`) and functional tests pass without errors.
- [x] Verify that no `arcade` dependency remains under `src/pacframework/core/scene/entities.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **File Movement & Renaming:**
  - Move `src/pacframework/core/navigation/character.py` -> `src/pacframework/core/scene/entities.py`
- **Class decoupling:**
  - `Entity`, `MovingEntity`, `PlayerCharacter`, and `SceneryCharacter` remain in `entities.py` but will not contain arcade-specific code (e.g., no `draw` methods using `arcade`).
  - Introduce `EntityRenderer` (or extensions in existing rendering modules) in `src/pacframework/rendering/renderers.py` to handle the rendering of `MovingEntity` instances.
- **Import Rules & Compliance:**
  - Strict lint check that `src/pacframework/core/` does not import `arcade` except in allowed exceptions (none for `entities.py`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework**
  - [NEW] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)
  - [DELETE] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/character.py)
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [x] [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py)
- [x] **Functional Tests**
  - [x] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)
  - [x] [test_npc_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_npc_movement.py)
  - [x] [test_lpc.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_lpc.py)

### 3. Execution Log / Notes
- Successfully decoupled `PlayerCharacter` and `SceneryCharacter` from Arcade rendering.
- Standardized character drawings on the new `MovingEntityRenderer` class under `src/pacframework/rendering/renderers.py`.
- Fixed gameplay and z-order test assertions to distinguish between player and npc entity renderers.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (no arcade dependency in `entities.py`).

### 3. Test & Verification Output
```bash
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-042-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
