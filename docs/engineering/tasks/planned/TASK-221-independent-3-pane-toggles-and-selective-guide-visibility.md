---
id: TASK-221
title: Independent 3-Pane Toggles, Selective Guide Visibility, and E2E Tests
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Replace Show Guide Lines toolbar button with independent 3-pane toggles (Game, Guide, Edit), decouple and enable selective GuidePane visibility checkboxes in Scene Hierarchy for all elements, and implement comprehensive E2E tests."
tags: [task, feature, designer, canvas, panes, hierarchy, visibility, guide_pane, e2e]
---

# TASK-221: Independent 3-Pane Toggles, Selective Guide Visibility, and E2E Tests

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Active Specifications:
    - [SPEC-SESSION-009: Independent 3-Pane Toggles and Selective Guide Visibility](../../specs/active/SPEC-SESSION-009-independent-panes-and-selective-guide-visibility.md)
    - [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-003-C-003`, `F-DSN-SHELL-003-C-004`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-001-C-003`, `F-DSN-CANVAS-001-C-004`, `F-DSN-CANVAS-001-C-005`)
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-003-C-009`, `F-DSN-HIERARCHY-003-C-010`)
    - [UC-DSN-002: Independent 3-Pane and Hierarchy Selective Visibility Toggles](../../../product/usecases/UC-DSN-002-pane-and-hierarchy-visibility-toggles.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `b944d99a-14e4-4ca7-90d9-013913ce0ba2`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

---

## SECTION I: WHAT (Design & Scope)

### 1. Goal & Context
Replace the single "Show Guide Lines" toolbar button in Scene Designer (`pacdesigner`) with 3 independent pane visibility toggles (GamePane, GuidePane, EditorPane), decouple and enable selective GuidePane visibility checkboxes in the Scene Hierarchy tree for all scene elements, and implement comprehensive End-to-End (E2E) automated tests.

### 2. Frozen Design Decisions
1. **Toolbar & View Menu 3-Pane Actions:**
   - Toolbar replaces single "Show Guide Lines" action with three toggle actions:
     - `action_toggle_game_pane`: Toggles `GamePane` visibility (`CanvasPaneManager.set_game_pane_visible`). Shortcut `Ctrl+1`.
     - `action_toggle_guide_pane`: Toggles `GuidePane` visibility (`CanvasPaneManager.set_guide_pane_visible`). Shortcut `Ctrl+2` (or `G`).
     - `action_toggle_edit_pane`: Toggles `EditorPane` visibility (`CanvasPaneManager.set_edit_pane_visible`). Shortcut `Ctrl+3`.
   - Also wire into `View -> Panes` menu actions.
   - Master pane toggles override individual element visibility: when a master pane is disabled, its content is hidden without altering hierarchy checkbox states or forcing master panes visible on selection.
2. **Selective Guide Visibility in Hierarchy:**
   - Hierarchy tree `[🧭 Guide]` column checkbox toggles dispatch strictly to `GuidePane` (`pane='guide'`) without coupling to or mutating `GamePane` visual state.
   - Canvas elements implement uniform polymorphic visibility setters (`set_visible_in_guide_pane`, `set_visible_in_game_pane`).
   - Covers: Environment hotspots, player start, perspective guide, entrances, walkbox, static obstacles, and composite drawing components (Movement trajectory, Hotspot, Obstacle, Audio).
3. **E2E Test Suite:**
   - File: `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` using `DesignerAppDriver` verifying all pane and hierarchy toggles (`UC-DSN-002`).

---

## SECTION II: HOW (Implementation Details)

### 1. Affected Files
- `src/pacdesigner/app/main_window.py`
- `src/pacdesigner/canvaspane/pane_manager.py`
- `src/pacdesigner/canvaspane/protocols.py`
- `src/pacdesigner/canvaspane/projection_builder.py`
- `src/pacdesigner/hierarchy/scene_tree_model.py`
- `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py`

### 2. Step-by-Step Execution Plan
1. Extend `CanvasElement` protocol and concrete elements with uniform `set_visible_in_guide_pane` / `set_visible_in_game_pane`.
2. Implement independent pane visibility methods on `CanvasPaneManager` (`set_game_pane_visible`, `set_guide_pane_visible`, `set_edit_pane_visible`).
3. Update `MainWindow` toolbar and menu actions to provide 3 dedicated pane toggles replacing "Show Guide Lines".
4. Refactor `SceneTreeModel._set_guide_visibility` to cleanly dispatch selective visibility strictly to `pane="guide"`.
5. Implement `test_e2e_pane_and_hierarchy_visibility.py` following `UC-DSN-002` and verify via full QA gate.

---

## SECTION III: QA (Quality Assurance Gate)

### 1. Targeted Verification
- `poetry run pytest tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py`
- `poetry run python run_qa.py --preflight`

### 2. Full QA Gate
- `poetry run python run_qa.py`
