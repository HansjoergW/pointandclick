---
id: TASK-054
title: Dynamic Stochastic Y-Drift for Ellipse Movement Controller
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Refactor `render_y_offset` into the `movement` configuration (with backwards-compatible fallback) and add `render_y_offset_random` to `EllipseMovementConfigModel` / `EllipseMovementController`. This e."
tags: [task, feature_implementation, dynamic, stochastic, y, drift]
conversation_id: ad18d16f-485c-4b7f-87e6-d287285b69e3
---

# TASK-054: Dynamic Stochastic Y-Drift for Ellipse Movement Controller

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ad18d16f-485c-4b7f-87e6-d287285b69e3`
  - **Design & Thought Log:** [TASK-054-thoughts.md](../../../scratch/TASK-054-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-054-logs.zip](./TASK-054-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor `render_y_offset` into the `movement` configuration (with backwards-compatible fallback) and add `render_y_offset_random` to `EllipseMovementConfigModel` / `EllipseMovementController`. This ensures the ground coordinate `(x, y)` strictly adheres to the base ellipse (preserving 100% stable Z-sorting / draw-order relative to scenery objects like lampposts) while applying the stochastic vertical variation solely to the visual `entity.render_y_offset`.

### 2. Functional & Technical Acceptance Criteria
- [x] `EllipseMovementConfigModel` supports `render_y_offset: float = 0.0` and `render_y_offset_random: float = 0.0` (with alias/backwards compatibility for `y_random_max`).
- [x] `MovingCharacterDrawingModel` falls back to `movement.render_y_offset` if `render_y_offset` is defined within the movement block.
- [x] `scene.schema.json` validates optional `render_y_offset` and `render_y_offset_random` in `movement.ellipse`.
- [x] `EllipseMovementController` updates `entity.x` and `entity.y` strictly on the 2D ground ellipse (no random offset on `entity.y`).
- [x] `EllipseMovementController` dynamically updates `entity.render_y_offset = base_render_y_offset + current_random_offset`, keeping the stochastic drift strictly bounded within $[\text{base} - r, \text{base} + r]$.
- [x] In `room_street.json`, `render_y_offset: 110` and `render_y_offset_random: 30.0` are configured inside `movement` for the bat.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic Model Updates (`src/pacframework/core/json/models.py`):**
  - Update `EllipseMovementConfigModel`:
    - `render_y_offset: float = Field(default=0.0, description="Base visual Y offset in pixels.")`
    - `render_y_offset_random: float = Field(default=0.0, ge=0.0, description="Maximum random vertical variation band in pixels.")`
  - Update `MovingCharacterDrawingModel`:
    - `render_y_offset: float = Field(default=0.0, ...)` (kept for backward compatibility or character-level fallback).
- **JSON Schema Updates (`data/schemas/scene.schema.json`):**
  - In `movement` (ellipse branch), add optional `render_y_offset` and `render_y_offset_random`.
- **Controller Implementation (`src/pacframework/core/navigation/movement_controller.py`):**
  - `EllipseMovementController.__init__(center, radius_x, radius_y, render_y_offset=0.0, render_y_offset_random=0.0)`
  - `update(delta_time, entity)`:
    - `entity.x = center.x + radius_x * cos(theta)`
    - `entity.y = center.y + radius_y * sin(theta)` (Z-order sorting is completely untouched!)
    - `entity.render_y_offset = self.base_render_y_offset + self._current_y_offset`
- **Scene Instantiation (`src/pacframework/rendering/renderers.py`):**
  - Pass `render_y_offset` and `render_y_offset_random` from `movement_model` to `EllipseMovementController`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Models & Schemas**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
- [x] **Component: Navigation**
  - [MODIFY] [movement_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/movement_controller.py)
- [x] **Component: Rendering Setup**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
- [x] **Component: Game Data**
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Functional Tests**
  - [MODIFY] [test_elliptical_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_elliptical_movement.py)

### 3. Execution Log / Notes
Refactored `render_y_offset` and `render_y_offset_random` into the movement model & controller. Ground coordinates `(x, y)` strictly trace the base ellipse without noise, preventing Z-sorting glitches around scenery objects (like lampposts). Vertical fluttering is purely applied to `entity.render_y_offset`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/test_elliptical_movement.py`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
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
- [x] Move task to archive upon completion.


