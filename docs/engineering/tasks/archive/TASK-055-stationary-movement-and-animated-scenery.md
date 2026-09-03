---
id: TASK-055
title: Stationary Movement Pattern and Animated Scenery Objects
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Support stationary animated scenery objects (e.g. chimney smoke, flickering lanterns, open fires) by introducing a `stationary` movement pattern for `moving_character` entities. This allows fixed-posi."
tags: [task, feature_implementation, stationary, movement, animated, scenery]
conversation_id: 7291ac20-934d-491f-98eb-90f79ce4d5cc
---

# TASK-055: Stationary Movement Pattern and Animated Scenery Objects

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [Link to doc/product/requirements/...] (Optional)
  - Bug Report: 
  - ADR (Architecture Decision Record): 
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `7291ac20-934d-491f-98eb-90f79ce4d5cc`
  - **Design & Thought Log:** [TASK-055-thoughts.md](../../../scratch/TASK-055-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-055-logs.zip](./TASK-055-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Support stationary animated scenery objects (e.g. chimney smoke, flickering lanterns, open fires) by introducing a `stationary` movement pattern for `moving_character` entities. This allows fixed-position entities to loop an animation action continuously without requiring waypoint navigation.

### 2. Functional & Technical Acceptance Criteria
- [x] `data/schemas/scene.schema.json` validates movement pattern `type: "stationary"` with required `position: [x, y]` and optional `action: string` (default: `"run"` or `"idle"`).
- [x] Pydantic model `StationaryMovementConfigModel` is added to `MovementConfigModel` in `src/pacframework/core/json/models.py`.
- [x] `StationaryMovementController` in `src/pacframework/core/navigation/movement_controller.py` keeps the entity fixed at `position` and allows looping the configured `action`.
- [x] `MovingEntityRenderer` and `MovingCharacterRenderer` in `src/pacframework/rendering/renderers.py` resolve and loop custom action names from `ManifestSpriteSheet` / `LPCSpriteSheet` for stationary entities.
- [x] The chimney smoke animation (`assets/sprites/objects/smoke.json`) is integrated into `assets/data/scenes/room_street.json` using the stationary movement pattern.
- [x] Automated tests cover stationary movement schema validation, controller behavior, and rendering setup.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Add `StationaryMovementConfigModel` to `src/pacframework/core/json/models.py` with fields:
    - `movement_type: Literal["stationary"]` (alias `"type"`)
    - `position: Point`
    - `action: str = Field(default="run")`
    - `fps: float | None = Field(default=None)`
  - Add `stationary` type definition under `movement` in `data/schemas/scene.schema.json`.
- **Interface & API Changes:**
  - `StationaryMovementController(position: Point, action: str = "run", fps: float | None = None)` implementing `MovementController`.
  - `MovingEntity` or `SceneryCharacter` exposes `current_action: str | AnimationAction` so renderers know which action sequence to query and loop from the animator.
- **Design Decisions & Patterns:**
  - Strategy Pattern via `MovementController`: Reuses existing entity lifecycle, Z-ordering, scale, ground offset, and rendering pipeline without duplicating code into a new drawing top-level type.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Schemas & Models**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
- [x] **Component: Movement & Entities**
  - [MODIFY] [movement_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/movement_controller.py)
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)
- [x] **Component: Rendering & Animation**
  - [MODIFY] [provider.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/provider.py)
  - [MODIFY] [manifest.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/manifest.py)
  - [MODIFY] [lpc.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/lpc.py)
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
- [x] **Component: Scene Data**
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
  - [NEW] [smoke.json](file:///c:/ieu/projects/pointAndClick/assets/sprites/objects/smoke.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_stationary_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_stationary_movement.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Added `StationaryMovementConfigModel` to Pydantic models and updated `scene.schema.json`.
- Implemented `StationaryMovementController` to maintain static positions and advance `anim_time`.
- Extended `SpriteSheetAnimationProvider`, `ManifestSpriteSheet`, and `LPCSpriteSheet` to allow string-based custom animation names alongside `AnimationAction` enums.
- Added `chimney_smoke` entity to `room_street.json` positioned over the tavern chimney (`[410, 360]`).
- Created unit tests verifying parsing, controller behavior, and rendering setup.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/ -v`
- [x] **Static Code Analysis & Linting:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets threshold (>= 90%).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — QA Check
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
  -> Pytest + Coverage: PASSED (85 passed)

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
- [ ] Zip the conversation log folder to `TASK-055-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
