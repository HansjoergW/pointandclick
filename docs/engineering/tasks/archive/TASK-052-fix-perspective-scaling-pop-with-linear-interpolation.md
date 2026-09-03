---
id: TASK-052
title: Fix Perspective Scaling Popping with Linear Scale Interpolation
type: task
status: completed
task_type: BUG_FIX
description: Fix the abrupt visual shrinking/growing (popping) of characters when crossing perspective boundaries. Replace the steep non-linear 1/Y projection curve with a smooth linear interpolation for scale cal.
tags: [task, bug_fix, fix, perspective, scaling, pop]
conversation_id: aa293e05-a675-4e7b-87cb-df20e8600c21
---

# TASK-052: Fix Perspective Scaling Popping with Linear Scale Interpolation

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `aa293e05-a675-4e7b-87cb-df20e8600c21`
  - **Design & Thought Log:** [TASK-052-thoughts.md](../../../scratch/TASK-052-thoughts.md)
  - **Execution Logs Archive:** [TASK-052-logs.zip](./TASK-052-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Fix the abrupt visual shrinking/growing (popping) of characters when crossing perspective boundaries. Replace the steep non-linear 1/Y projection curve with a smooth linear interpolation for scale calculation, which yields a more natural and gradual visual transition for the room's shallow camera angle.

### 2. Functional & Technical Acceptance Criteria
- [ ] Character scale calculation is changed from 1/Y to linear interpolation between `scale_near` and `scale_far` based on `y_near` and `y_far`.
- [ ] Clamping is preserved so that scale remains constant outside the `y_near` and `y_far` boundary range.
- [ ] Speed scaling remains proportional to `current_scale / base_scale` to keep velocity and size transitions synchronized.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Linear Interpolation Formula:**
  - Given $y$ clamped between $y_{near}$ and $y_{far}$:
    $$t = \frac{y - y_{near}}{y_{far} - y_{near}}$$
    $$scale(y) = scale_{near} + t \cdot (scale_{far} - scale_{near})$$
- **Code Modifications:**
  - Update the `current_scale` property in `MovingEntity` ([entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)) to use this linear interpolation formula.
  - Remove the non-linear `_perspective_a` and `_perspective_b` setup logic.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Navigation & Entities**
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_perspective_scaling.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_perspective_scaling.py)

### 3. Execution Log / Notes
Changed perspective scaling to use linear scale interpolation to eliminate popping/abrupt shrinking transitions near the near plane.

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
- [ ] Zip the conversation log folder to `TASK-052-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
