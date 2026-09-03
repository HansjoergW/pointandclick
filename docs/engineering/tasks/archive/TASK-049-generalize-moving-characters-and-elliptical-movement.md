---
id: TASK-049
title: Generalize Moving Characters and Implement Elliptical Movement
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Generalize moving scenery characters from the specific `patrolling_character` type to a general character drawing model that supports different movement configurations (e.g. patrol or elliptical). Imp."
tags: [task, feature_implementation, generalize, moving, characters, elliptical]
conversation_id: aa293e05-a675-4e7b-87cb-df20e8600c21
---

# TASK-049: Generalize Moving Characters and Implement Elliptical Movement

## metadata
- **Status:** VALIDATING
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `aa293e05-a675-4e7b-87cb-df20e8600c21`
  - **Design & Thought Log:** [TASK-049-thoughts.md](../../../scratch/TASK-049-thoughts.md)
  - **Execution Logs Archive:** [TASK-049-logs.zip](./TASK-049-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Generalize moving scenery characters from the specific `patrolling_character` type to a general character drawing model that supports different movement configurations (e.g. patrol or elliptical). Implement an `EllipseMovementController` to allow entities (like a bat) to fly along custom circular or elliptical orbits, specifying the center, x-radius, and y-radius.

### 2. Functional & Technical Acceptance Criteria
- [ ] A generalised character drawing model is supported in JSON scenes.
- [ ] The `EllipseMovementController` is implemented and updates coordinates along an elliptical path.
- [ ] The character facing direction (angle) automatically aligns with the tangent of the ellipse at its current position.
- [ ] Pydantic models and JSON schemas are updated to support the generalised format.
- [ ] All existing scenes (using patrol paths) still load correctly using the generalised model.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **JSON Format Changes:**
  Instead of:
  ```json
  {
    "type": "patrolling_character",
    "patrol": { ... }
  }
  ```
  We support:
  ```json
  {
    "type": "moving_character",
    "image": "...",
    "speed": 50.0,
    "movement": {
      "type": "patrol",
      "waypoints": [...],
      "mode": "pingpong"
    }
  }
  ```
  and:
  ```json
  {
    "type": "moving_character",
    "image": "...",
    "speed": 50.0,
    "movement": {
      "type": "ellipse",
      "center": [300, 150],
      "radius_x": 100,
      "radius_y": 50
    }
  }
  ```
- **Pydantic Model Updates:**
  - Create sub-models for `PatrolMovementConfigModel` and `EllipseMovementConfigModel` in `src/pacframework/core/json/models.py`.
  - Update `MovingCharacterDrawingModel` (or generalize `PatrollingCharacterDrawingModel`) to parse this configuration.
- **Controller Implementation:**
  - Implement `EllipseMovementController` in `movement_controller.py`.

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
- [x] **Component: Scene Setup & Renderers**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_elliptical_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_elliptical_movement.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
Generalised scenery characters to type "moving_character" which supports different movement patterns, and added the EllipseMovementController. Configured the bat in room_street.json as a demonstration.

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
- [ ] Zip the conversation log folder to `TASK-049-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
