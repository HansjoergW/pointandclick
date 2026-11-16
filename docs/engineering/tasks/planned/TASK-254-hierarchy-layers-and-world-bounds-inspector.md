---
id: TASK-254
title: Hierarchy Layers Node and World Bounds / Layer Inspector
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-254: Implement Hierarchy Tree Layers node (sorted by z_index, visibility toggles, Add/Delete with QUndoCommand) and world_bounds + Layer Inspector."
tags: [task, feature_implementation, pacdesigner, hierarchy, inspector, parallax]
---

# TASK-254: Hierarchy Layers Node and World Bounds / Layer Inspector

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specifications: [DSN-HIERARCHY.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-006`), [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-012`)
  - Spec Session: [SPEC-SESSION-015](file:///c:/ieu/projects/pointAndClick/docs/engineering/specs/active/SPEC-SESSION-015-parallax-scenes-and-layers.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `101a4566-8c42-4951-93ef-b5d8e96f6b2f`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: `None`
    - Implementation Logs: `None`
    - Retrospective Logs: `None`

---

## Section I: WHAT (Requirements & Frozen Design)

### 1. Goal
Implement Level 1 parallax layer management in `pacdesigner`'s Hierarchy Tree and Inspector:
- Add a `Layers` group node in the Hierarchy Tree alongside `Background` and `Foreground`, displaying `scenery.layers` sorted by `z_index` with individual Game/Guide visibility toggles.
- Support Add/Delete layer actions via Hierarchy Tree context menu and `Del` key with `QUndoCommand` undo/redo.
- Expose `world_bounds` (`width`, `height`) editing in `EnvironmentInspector` and add a `LayerInspector` for layer properties (`image`, `z_index`, `scroll_factor_x/y`, `offset_x/y`, `repeat_x/y`) with `QUndoCommand` undo/redo.

### 2. Acceptance Criteria
- [ ] *To be elaborated before implementation.*

### 3. Design-Freeze & Work Packages
- *To be elaborated before implementation.*

---

## Section II: HOW (Execution Log)

---

## Section III: QA (Verification & Quality Gate)
