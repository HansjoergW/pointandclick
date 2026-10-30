---
id: SPEC-SESSION-009
session_id: SPEC-SESSION-009
title: "Scene Designer Independent 3-Pane Toggles and Selective Guide Visibility"
type: specification
status: completed
description: "SpecSession defining independent toolbar and menu toggles for the 3 main canvas panes (Game, Guide, Edit), decoupling and enabling selective GuidePane visibility checkboxes in Scene Hierarchy, and comprehensive E2E test verification."
created_at: 2026-10-30
conversation_ids:
  - b944d99a-14e4-4ca7-90d9-013913ce0ba2
tags: [spec_session, designer, canvas, panes, toolbar, hierarchy, visibility, guide_pane, game_pane, edit_pane, e2e]
---

# SPEC-SESSION-009: Scene Designer Independent 3-Pane Toggles and Selective Guide Visibility

## Metadata
- **Session ID:** `SPEC-SESSION-009`
- **Status:** COMPLETED
- **Conversation ID:** `b944d99a-14e4-4ca7-90d9-013913ce0ba2`
- **Related Tasks:**
  - `TASK-221`: [TASK-221-independent-3-pane-toggles-and-selective-guide-visibility.md](../../tasks/planned/TASK-221-independent-3-pane-toggles-and-selective-guide-visibility.md) (Planned Implementation Task)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-003-C-003`, `F-DSN-SHELL-003-C-004`)
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-001-C-003`, `F-DSN-CANVAS-001-C-004`, `F-DSN-CANVAS-001-C-005`)
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-003-C-009`, `F-DSN-HIERARCHY-003-C-010`)
  - [docs/product/usecases/UC-DSN-002-pane-and-hierarchy-visibility-toggles.md](../../../product/usecases/UC-DSN-002-pane-and-hierarchy-visibility-toggles.md) (`UC-DSN-002`)

---

## I. Context & Motivation

In the current Scene Designer (`pacdesigner`):
1. **Toolbar Button Limitation:** The toolbar contains a single toggle button ("Show Guide Lines") which only controls whether guide lines are shown. Users cannot independently toggle visibility of the three primary rendering planes:
   - **GamePane:** In-game visual rendering (background, foreground, visible sprite drawings).
   - **GuidePane:** Static/dynamic reference guides (walkbox outlines, trajectories, hotspots, entrances, player start, obstacle bounds).
   - **EditPane (EditorPane):** Interactive selection handles, vertex manipulation gizmos, active transformation bounding boxes.
2. **Coupled Hierarchy Guide Checkboxes:** In the Scene Hierarchy tree, the Guide column checkboxes are currently tied to or coupled with the GamePane visibility state, preventing designers from selectively viewing guide overlays for elements whose visual representation is hidden, or viewing visuals without their reference guide gizmos.
3. **E2E Test Coverage Gap:** There are no automated End-to-End (E2E) UI tests validating independent pane toggling and selective element visibility across all supported element types in both the GamePane and GuidePane.

---

## II. Aligned Architectural Decisions

### 1. Toolbar 3-Pane Toggles (DSN-SHELL & DSN-CANVAS)
- Replace single "Show Guide Lines" toolbar button with 3 dedicated toggle actions:
  - 🎮 **Game Pane** (`action_toggle_game_pane`): Toggles visibility of `GamePane`. Default: `True`. Shortcut: `Ctrl+1`.
  - 🧭 **Guide Pane** (`action_toggle_guide_pane`): Toggles visibility of `GuidePane`. Default: `True`. Shortcut: `Ctrl+2` (or `G`).
  - ✏️ **Edit Pane** (`action_toggle_edit_pane`): Toggles visibility of `EditorPane`. Default: `True`. Shortcut: `Ctrl+3`.
- Also expose these three toggles under the **View** menu (`View -> Panes -> Game Pane / Guide Pane / Edit Pane`).
- `CanvasPaneManager` coordinates three independent visibility flags (`game_pane_visible`, `guide_pane_visible`, `edit_pane_visible`). Toggling a pane preserves scene item positions and model state.
- Master pane toggles override individual element visibility: when a master pane is disabled globally, its items are hidden without mutating hierarchy checkbox states or forcing master panes visible on selection.
- All canvas elements implement uniform polymorphic visibility setters (`set_visible_in_guide_pane`, `set_visible_in_game_pane`).

### 2. Selective Guide Column Checkboxes in Hierarchy (DSN-HIERARCHY)
- Independent dispatch: Checkbox changes in the `[🧭 Guide]` column dispatch strictly to `GuidePane` item visibility without mutating or referencing `GamePane` visibility.
- Support all hierarchy element types:
  - **Environment:**
    - Background: GamePane toggle only.
    - Foreground: GamePane toggle only.
    - Scenery Hotspots: GuidePane toggle for each hotspot entry.
  - **Player & Navigation:**
    - Player: GuidePane toggle (start position & sprite outline).
    - Perspective Scaling: GuidePane toggle (horizon & perspective lines).
    - Entrances: GuidePane toggle for each entrance.
    - Walkbox: GuidePane toggle (walkbox wireframe outline).
    - Static Obstacles: GuidePane toggle for each obstacle boundary.
  - **Drawings (Composite Entities):**
    - Parent Drawing Node: Master GamePane toggle and Master GuidePane toggle.
    - Child Components:
      - `Visual`: GamePane toggle only.
      - `Movement`: GuidePane toggle (trajectory path & waypoints).
      - `Hotspot`: GuidePane toggle (interaction polygon/rectangle).
      - `Obstacle`: GuidePane toggle (collision box footprint).
      - `Perspective`: GuidePane toggle.
      - `Audio`: GuidePane toggle.

### 3. Automated E2E Test Suite (PySide6 / Action-State DSL)
Create `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` using `DesignerAppDriver` covering:
- Pane toggling (Game, Guide, Edit independently).
- Selective GamePane hierarchy element toggling.
- Selective GuidePane hierarchy element toggling.

---

## III. Execution Strategy

1. Update domain specs:
   - `docs/product/specs/dsn/DSN-SHELL.md`
   - `docs/product/specs/dsn/DSN-CANVAS.md`
   - `docs/product/specs/dsn/DSN-HIERARCHY.md`
2. Create Use Case:
   - `docs/product/specs/dsn/usecases/UC-DSN-002-pane-and-hierarchy-visibility-toggles.md`
3. Verify spec compliance via `poetry run pytest -m spec_compliance`.
4. Initialize implementation task in `docs/engineering/tasks/planned/`.

