---
id: TASK-047
title: Implement Entrance Spawn Direction and Action
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Extend scene entrance configuration so that a scene can define not only the player's spawn position coordinate when transitioning from a specific scene, but also their spawn direction (facing directio.
tags: [task, feature_implementation, entrance, direction, action]
conversation_id: a0e7cfc5-8ac1-4ea8-bf42-9131623213f4
---

# TASK-047: Implement Entrance Spawn Direction and Action

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a0e7cfc5-8ac1-4ea8-bf42-9131623213f4`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-047-logs.zip](./TASK-047-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Extend scene entrance configuration so that a scene can define not only the player's spawn position coordinate when transitioning from a specific scene, but also their spawn direction (facing direction) and initial action/state.

### 2. Functional & Technical Acceptance Criteria
- [x] `PlayerSceneModel.entrances` accepts both simple coordinates `[x, y]` (for backward compatibility) and complex objects `{"position": [x, y], "direction": "right", "initial_action": "wait"}`.
- [x] Transitioning to a scene correctly configures the player's position, facing direction, and active action based on the entrance configuration.
- [x] All existing functional and compliance tests pass successfully.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic Model Changes:**
  - Create `EntranceModel` in `src/pacframework/core/json/models.py` with fields `position`, `direction`, and `initial_action`.
  - Add a before validator on `EntranceModel` to convert a coordinates array `[x, y]` into `{"position": [x, y]}`.
  - Update `PlayerSceneModel.entrances` to map scene ID strings to `EntranceModel` instances.
- **Scene Schema Changes:**
  - Update `data/schemas/scene.schema.json` to allow entrance definitions to be either a 2-element number array or an object with `position`, `direction`, and `initial_action`.
- **Gameplay View Changes:**
  - In `GameplayView.change_scene()`, retrieve the `EntranceModel` for the previous scene. Set player position, facing direction (if specified), and initial action/state (if specified).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
- [x] **Component: game**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_alley.json)
  - [MODIFY] [room_inside.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_inside.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite Run:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Verify that JSON files successfully validate against schema.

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
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Review and update relevant documents under `docs/product/` if necessary.
- [ ] Zip the conversation log folder to `TASK-047-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
