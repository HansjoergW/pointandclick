---
id: TASK-051
title: Add Perspective Scaling to Moving Characters
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Introduce a perspective scaling system for moving scenery characters. This allows entities to dynamically change size based on their Y coordinate (closer = larger, further = smaller) and scale their m.
tags: [task, feature_implementation, add, perspective, scaling, moving]
conversation_id: aa293e05-a675-4e7b-87cb-df20e8600c21
---

# TASK-051: Add Perspective Scaling to Moving Characters

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `aa293e05-a675-4e7b-87cb-df20e8600c21`
  - **Design & Thought Log:** [TASK-051-thoughts.md](../../../scratch/TASK-051-thoughts.md)
  - **Execution Logs Archive:** [TASK-051-logs.zip](./TASK-051-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce a perspective scaling system for moving scenery characters. This allows entities to dynamically change size based on their Y coordinate (closer = larger, further = smaller) and scale their movement speed proportionally to simulate realistic depth perspective.

### 2. Functional & Technical Acceptance Criteria
- [ ] Scenery characters support configuring perspective scaling parameters (`y_near`, `scale_near`, `y_far`, `scale_far`).
- [ ] During movement, the character's scale is dynamically interpolated based on its current Y position.
- [ ] The entity's speed (step size) is scaled proportionally to its current perspective scale relative to its base scale.
- [ ] The JSON validation schema `scene.schema.json` and Pydantic models are updated to support this new configuration.
- [ ] A rat character is added to `room_street.json` running back and forth near the left iron gate with perspective scaling enabled.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic Model Updates:**
  - Create `PerspectiveScalingModel` in `models.py` with fields `y_near`, `scale_near`, `y_far`, and `scale_far`.
  - Add optional `perspective_scaling: PerspectiveScalingModel | None = None` to `MovingCharacterDrawingModel`.
- **Entity Updates:**
  - Add optional `perspective_scaling` attribute to `MovingEntity`.
  - Calculate `current_scale` dynamically in `MovingEntity.update()` based on its current `y` coordinate (clamped between `y_near` and `y_far`).
  - Use a non-linear perspective mapping: `scale(y) = 1.0 / (a * y + b)` where:
    `a = (1.0 / scale_far - 1.0 / scale_near) / (y_far - y_near)`
    `b = 1.0 / scale_near - a * y_near`
  - Modify movement update logic (or the movement controllers) to scale the movement delta (speed) by `self.current_scale / self.scale`.
- **Renderer Updates:**
  - In `MovingEntityRenderer.draw()`, use `entity.current_scale` (if available, falling back to `entity.scale`) to determine `draw_width` and `draw_height`.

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
- [x] **Component: Navigation & Entities**
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)
  - [MODIFY] [movement_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/movement_controller.py)
- [x] **Component: Scene Setup & Renderers**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
- [x] **Component: Game Data**
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_perspective_scaling.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_perspective_scaling.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
Implemented non-linear perspective scaling for moving characters (1/Y relationship) and integrated velocity scaling. Added the rat example near the left iron gate in the street scene.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Functional Tests:** `poetry run pytest tests/`
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements.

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
- [ ] Zip the conversation log folder to `TASK-051-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
