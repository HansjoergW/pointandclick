---
id: TASK-036
title: Implement Z-Order Sorting in SceneSection
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Extend `SceneSection` to collect declared scenery drawings alongside the player entity, sorting them by ground pivot depth (`get_ground_pivot()`) during drawing.
tags: [task, feature_implementation, implement, z, order, sorting]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-036: Implement Z-Order Sorting in SceneSection

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-036-thoughts.md](../../../scratch/TASK-036-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-036-logs.zip](./TASK-036-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Extend `SceneSection` to load declared scenery drawings (`drawings`) from scene definitions and render them sorted together with `player` based on their z-order ground depth (`get_ground_pivot()`).

### 2. Functional & Technical Acceptance Criteria
- [x] Collection/registration of `drawings` (from `current_scene.scenery.drawing`) in `SceneSection`.
- [x] In `on_draw` of `SceneSection`, combine `player` (if present) and `drawings` into a single list.
- [x] Sort this list by `get_ground_pivot()` descending (highest Y value first, so distant objects are drawn first and occluded by nearer foreground objects).
- [x] Invoke `draw()` on all elements in the sorted list.
- [x] Unit tests checking z-order sorting order.
- [x] No automatic commits.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Sorting Logic**:
  - `drawables: list[Drawable] = []`
  - If `player` is present: append `player`.
  - If scene is active: append all `scene.scenery.drawing` objects.
  - Sort: `drawables.sort(key=lambda d: d.get_ground_pivot(), reverse=True)`
  - Render each object in order.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene Section**
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)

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
- [ ] Zip logs to `TASK-036-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
