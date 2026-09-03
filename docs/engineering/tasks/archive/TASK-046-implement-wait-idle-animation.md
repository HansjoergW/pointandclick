---
id: TASK-046
title: Implement Idle Wait Animation for LPC Sprites
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Add a dedicated `WAIT` action to the animation system so that standing/waiting characters do not just show a static frame but play a subtle "on-the-spot" idle animation (for example, the first two fra."
tags: [task, feature_implementation, implement, wait, idle, animation]
conversation_id: a0e7cfc5-8ac1-4ea8-bf42-9131623213f4
---

# TASK-046: Implement Idle Wait Animation for LPC Sprites

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a0e7cfc5-8ac1-4ea8-bf42-9131623213f4`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-046-logs.zip](./TASK-046-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Add a dedicated `WAIT` action to the animation system so that standing/waiting characters do not just show a static frame but play a subtle "on-the-spot" idle animation (for example, the first two frames of the `CAST` animation block in the LPC layout).

### 2. Functional & Technical Acceptance Criteria
- [x] `AnimationAction` enum contains a `WAIT` action.
- [x] `LPCSpriteSheet` dynamically creates the `WAIT` action by taking the first 2 frames of the `CAST` action.
- [x] If a character is not moving, the renderer plays the `WAIT` animation cycle over time rather than a single static frame.
- [x] `get_idle_texture` still returns the first frame of the walk animation or the first frame of the wait action for simple static draws if needed.
- [x] Existing tests still pass, and new tests are added to verify the idle animation cycle.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Enum Changes:**
  - Add `WAIT = "wait"` to `AnimationAction` in `src/pacframework/rendering/animation/provider.py`.
- **LPC Spritesheet Changes:**
  - In `LPCSpriteSheet._load_textures()`, dynamically construct `LPCAction.WAIT` using the first 2 frames of the loaded `LPCAction.CAST` textures.
- **Rendering Changes:**
  - In `MovingEntityRenderer.draw()` (`src/pacframework/rendering/renderers.py`), when `entity.is_moving` is `False`, retrieve the `WAIT` action textures and animate them using `entity.anim_time` and a default frame rate (e.g. 2-3 fps for a slow breath). If `WAIT` is unavailable, fall back to the single `get_idle_texture`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework**
  - [MODIFY] [provider.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/provider.py)
  - [MODIFY] [lpc.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/lpc.py)
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_lpc.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_lpc.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite Run:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] No hardcoded application-level paths are introduced in the framework.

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
- [x] Review and update relevant documents under `docs/product/` if necessary.
- [ ] Zip the conversation log folder to `TASK-046-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
