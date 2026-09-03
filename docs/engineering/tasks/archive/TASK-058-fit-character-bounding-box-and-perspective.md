---
id: TASK-058
title: Fit Character Bounding Box and Perspective Scaling
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Refine `Entity.get_relative_bounding_box()` and `MovingEntity.get_relative_bounding_box()` so that characters have a snug, well-fitting interaction hitbox based on body radius (`radius * current_scale."
tags: [task, feature_implementation, fit, character, bounding, box]
conversation_id: 4e12120f-ae47-4934-9ea2-4ad429cea068
---

# TASK-058: Fit Character Bounding Box and Perspective Scaling

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: 
  - Bug Report: 
  - ADR (Architecture Decision Record): 
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `4e12120f-ae47-4934-9ea2-4ad429cea068`
  - **Design & Thought Log:** 
  - **Execution Logs Archive:** [TASK-058-logs.zip](./TASK-058-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refine `Entity.get_relative_bounding_box()` and `MovingEntity.get_relative_bounding_box()` so that characters have a snug, well-fitting interaction hitbox based on body radius (`radius * current_scale`) instead of unpadded raw 64x64 spritesheet dimensions, while correctly accounting for dynamic scale and perspective scaling per scene.

### 2. Functional & Technical Acceptance Criteria
- [x] `Entity.get_relative_bounding_box()` and `MovingEntity.get_relative_bounding_box()` use `current_scale` (perspective scaling aware).
- [x] For characters/entities with animator or radius, the hitbox is calculated snugly (horizontal width based on `radius * current_scale` with minimum margin `min_size`, height based on `radius * 4 * current_scale`).
- [x] Small scaled objects (like the 0.1 scaled gem ring) remain easily clickable via `min_size=16.0`.
- [x] The debug view cyan outline and runtime click detection match the snug bounding box.
- [x] All tests pass via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Entities:**
  - `Entity.get_relative_bounding_box(min_size=16.0)`: uses `current_scale` if available, otherwise `self.scale`. Width: `[-max(r, min_size/2), max(r, min_size/2)]`, Height: `[ground_offset + render_y_offset, ground_offset + render_y_offset + max(h, min_size)]`.
  - `MovingEntity.get_relative_bounding_box(min_size=16.0)`: delegates to snug radius-based calculation using `current_scale` and `render_y_offset`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.core.scene.entities**
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_dynamic_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_dynamic_hotspots.py)

### 3. Execution Log / Notes
- Adjusted `get_relative_bounding_box` on `Entity` and `MovingEntity` to dynamically compute scaled hitbox dimensions using `current_scale` (perspective scaling).
- Character hitboxes are now snug (~48x96 px at 1.5 scale instead of full 96x96 frame square), and items with small scales (e.g., ring) retain the `min_size` clickable safety box.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets requirements.

### 3. Test & Verification Output
```bash
====================== 89 passed, 116 warnings in 15.72s ======================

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
- [ ] Zip the conversation log folder to `TASK-058-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
