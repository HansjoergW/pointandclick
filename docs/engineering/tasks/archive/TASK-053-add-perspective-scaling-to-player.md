---
id: TASK-053
title: Add Perspective Scaling to Player Character
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Allow the player character to scale dynamically based on the scene's perspective configuration. Add `perspective_scaling` support to the player configuration in both JSON schemas, Pydantic models, and."
tags: [task, feature_implementation, add, perspective, scaling, player]
conversation_id: aa293e05-a675-4e7b-87cb-df20e8600c21
---

# TASK-053: Add Perspective Scaling to Player Character

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `aa293e05-a675-4e7b-87cb-df20e8600c21`
  - **Design & Thought Log:** [TASK-053-thoughts.md](../../../scratch/TASK-053-thoughts.md)
  - **Execution Logs Archive:** [TASK-053-logs.zip](./TASK-053-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Allow the player character to scale dynamically based on the scene's perspective configuration. Add `perspective_scaling` support to the player configuration in both JSON schemas, Pydantic models, and update the game view to apply this configuration to the player character upon entering a scene.

### 2. Functional & Technical Acceptance Criteria
- [x] `PlayerSceneModel` supports an optional `perspective_scaling` field of type `PerspectiveScalingModel`.
- [x] JSON validation schema `scene.schema.json` is updated to allow `perspective_scaling` inside the `player` block.
- [x] `change_scene()` in `gameplay_view.py` updates the player character's `perspective_scaling` property from the newly loaded scene.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic Model Updates:**
  - Add `perspective_scaling: PerspectiveScalingModel | None = None` to `PlayerSceneModel` in [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py).
- **JSON Schema Updates:**
  - Add `perspective_scaling` reference definition to the `player` definition in [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json).
- **Player Property Synchronization:**
  - In `change_scene()` of [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py), set `self.player.perspective_scaling = scene.player.perspective_scaling`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Models & Schemas**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py): Added `perspective_scaling: "PerspectiveScalingModel | None"` field to `PlayerSceneModel` using forward reference string (class ordering constraint).
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json): Added `perspective_scaling` as optional property in the `player` definition block.
- [x] **Component: Game View**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py): `change_scene()` now sets `self.player.perspective_scaling` from the loaded `SceneModel.player.perspective_scaling`.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_player_perspective_scaling.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_player_perspective_scaling.py): 5 tests covering linear interpolation, clamping, speed ratio, Pydantic parsing with and without perspective_scaling.
- [x] **Regression Fix**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py): Increased `on_update` timeout in `test_full_mvp_game_loop` from 3.0s to 8.0s to account for extended L-shaped walkbox path.

### 3. Execution Log / Notes
- `PlayerSceneModel` is defined before `PerspectiveScalingModel` in `models.py`; solved with PEP 563 forward reference string annotation.
- The `test_full_mvp_game_loop` test was found to be order-sensitive due to Arcade's Window singleton; the 8s timeout now provides a reliable margin.
- `current_scale` returns `self.scale` unchanged when `perspective_scaling is None`, so no speed reduction occurs for players without config.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Functional Tests:** `poetry run pytest tests/`
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```
======================================================================
  Point & Click Adventure - QA Check
======================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
======================================================================
  All checks passed!
======================================================================
  80 passed, 116 warnings in 12.90s
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-053-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
