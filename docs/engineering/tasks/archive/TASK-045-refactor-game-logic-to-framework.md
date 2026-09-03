---
id: TASK-045
title: Refactor Game-Specific Logic to Pacframework
type: task
status: completed
task_type: REFACTORING
description: "Refactor gameplay view logic to comply with the `ARC-LAY-001` guideline (Reusable Framework vs. Game Application). Specifically, move hardcoded spawn/transition logic, story variable synchronization (."
tags: [task, refactoring, refactor, game, logic, framework]
conversation_id: a0e7cfc5-8ac1-4ea8-bf42-9131623213f4
---

# TASK-045: Refactor Game-Specific Logic to Pacframework

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a0e7cfc5-8ac1-4ea8-bf42-9131623213f4`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-045-logs.zip](./TASK-045-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor gameplay view logic to comply with the `ARC-LAY-001` guideline (Reusable Framework vs. Game Application). Specifically, move hardcoded spawn/transition logic, story variable synchronization (e.g. `has_key`), and standard narrative events (`ADD_ITEM`, `CHANGE_SCENE`) from the `game` package into the generic `pacframework` package. This reduces the game package to a minimal initialization wrapper.

### 2. Functional & Technical Acceptance Criteria
- [x] Scene JSONs can specify spawn coordinates/positions or transition targets directly (or scene entrance points are resolved dynamically).
- [x] `game/views/gameplay_view.py` has no hardcoded scene-to-scene coordinate mapping during scene changes.
- [x] Ink event actions (`ADD_ITEM`, `CHANGE_SCENE`) and variable synchronization are handled generically in the framework.
- [x] All existing functional and compliance tests pass successfully.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Scene Schema Changes:**
  - Update `data/schemas/scene.schema.json` to allow specifying exit destinations and matching entrance points or spawn coordinates.
- **Framework Core Changes:**
  - Move the Ink event parsing and handling logic into the framework (e.g., inside `InkRunner` or a framework-level scene transition handler).
  - Provide a generic mechanism for synchronizing the inventory items with Ink story variables.
- **Game View Clean-up:**
  - Remove game-specific conditional branches in `GameplayView.change_scene` and `GameplayView.trigger_dialog_or_knot`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework**
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [ink_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/ink_runner.py)
- [x] **Component: game**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite Run:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] No hardcoded scene transition positions remain in `GameplayView`.
- [x] Framework modules do not import from the `game` package.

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
- [x] Review and update relevant documents under `docs/product/` (such as `module_dependencies.md`, `tech_stack.md`, etc.) to align with architecture changes.
- [ ] Zip the conversation log folder to `TASK-045-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
