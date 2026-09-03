---
id: TASK-050
title: Add Render Y-Offset for Flying Entities and Orbiting Behavior
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Introduce a decoupled `render_y_offset` (or height) parameter to allow entities (like the bat) to move on a ground-based coordinate system (ensuring accurate Y-sorting/Z-order relative to other scener."
tags: [task, feature_implementation, add, render, y, offset]
conversation_id: aa293e05-a675-4e7b-87cb-df20e8600c21
---

# TASK-050: Add Render Y-Offset for Flying Entities and Orbiting Behavior

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `aa293e05-a675-4e7b-87cb-df20e8600c21`
  - **Design & Thought Log:** [TASK-050-thoughts.md](../../../scratch/TASK-050-thoughts.md)
  - **Execution Logs Archive:** [TASK-050-logs.zip](./TASK-050-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce a decoupled `render_y_offset` (or height) parameter to allow entities (like the bat) to move on a ground-based coordinate system (ensuring accurate Y-sorting/Z-order relative to other scenery objects like lampposts) while being visually rendered at a higher Y coordinate in the sky.

### 2. Functional & Technical Acceptance Criteria
- [ ] `MovingEntity` supports a `render_y_offset` attribute which defaults to `0.0`.
- [ ] `MovingEntityRenderer` uses `render_y_offset` solely for visual drawing coordinates, without affecting the sorting pivot returned by `get_ground_pivot()`.
- [ ] `MovingCharacterDrawingModel` allows specifying `render_y_offset` in JSON configs.
- [ ] The schema `scene.schema.json` is updated to validate the `render_y_offset` property.
- [ ] The bat in `room_street.json` is configured with `center` on the ground at the lamppost's base, and a positive `render_y_offset` to fly around the lamppost top.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic Model Updates:**
  - Add optional `render_y_offset: float = 0.0` to `MovingCharacterDrawingModel`.
- **MovingEntity Modifications:**
  - Add `render_y_offset: float = 0.0` property to `MovingEntity` constructor.
- **Rendering Changes:**
  - In `MovingEntityRenderer.draw()`, the draw rect Y position uses `entity.y + entity.ground_offset + entity.render_y_offset` instead of just `entity.y + entity.ground_offset`.
  - `get_ground_pivot()` continues using `entity.y + entity.ground_offset` for correct sorting.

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
- [x] **Component: Scene Setup & Renderers**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
- [x] **Component: Game Data**
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_render_y_offset.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_render_y_offset.py)

### 3. Execution Log / Notes
Implemented `render_y_offset` to decouple visual elevation from ground-plane coordinate representation, ensuring proper Z-sorting (Z-ordering) for flying objects. The bat was configured to orbit around the lamppost.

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
- [ ] Zip the conversation log folder to `TASK-050-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
