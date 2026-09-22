---
id: TASK-033
title: Implement Scenery Drawings & BoundingBox
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Introduce geometry class `BoundingBox` and polymorphic `Drawing` models (starting with `StaticImageDrawingModel`) under `scenery.drawing` in scene definitions.
tags: [task, feature_implementation, implement, scenery, drawings]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-033: Implement Scenery Drawings & BoundingBox

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-033-thoughts.md](../../../scratch/TASK-033-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-033-logs.zip](./TASK-033-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce the geometry class `BoundingBox` and polymorphic `Drawing` models (starting with `StaticImageDrawingModel`). These objects are embedded under the `scenery.drawing` node in scene definitions.

### 2. Functional & Technical Acceptance Criteria
- [x] Create geometry class `BoundingBox` (with `bottom_left: Point` and `top_right: Point`) in `geometry.py`.
- [x] Implement Pydantic models for polymorphic drawings (`DrawingModel` as Union, `StaticImageDrawingModel` with `type = "static_img_object"`).
- [x] Update JSON schema `scene.schema.json` to cover `static_img_object` data.
- [x] Scene JSON files validate cleanly against the updated schema.
- [x] All QA gate tests pass.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **BoundingBox**:
  - `bottom_left: Point`
  - `top_right: Point`
  - Pydantic Core Schema automatically parses lists of two points `[[x1, y1], [x2, y2]]`.
- **Drawing Models** (polymorphic via Union/Discriminator):
  - Base class: `DrawingBaseModel` (with `type: str`, `ground_offset: int = 0`)
  - Subclass: `StaticImageDrawingModel` (with `type: Literal["static_img_object"]`, `image: str`, `drawbox: BoundingBox`)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Geometry**
  - [MODIFY] [geometry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/geometry.py)
- [ ] **Component: Scene Models**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
- [ ] **Component: Data & Schema**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
[Developer/Agent notes]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets requirements.

### 3. Test & Verification Output
```bash
# Terminal output
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip logs to `TASK-033-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
