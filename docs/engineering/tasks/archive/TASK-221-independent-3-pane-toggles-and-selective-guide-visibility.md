---
id: TASK-221
title: Independent 3-Pane Toggles, Selective Guide Visibility, and E2E Tests
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Replace Show Guide Lines toolbar button with independent 3-pane toggles (Game, Guide, Edit), decouple and enable selective GuidePane visibility checkboxes in Scene Hierarchy for all elements, and implement comprehensive E2E tests."
tags: [task, feature, designer, canvas, panes, hierarchy, visibility, guide_pane, e2e]
---

# TASK-221: Independent 3-Pane Toggles, Selective Guide Visibility, and E2E Tests

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Active Specifications:
    - [SPEC-SESSION-009: Independent 3-Pane Toggles and Selective Guide Visibility](../../specs/active/SPEC-SESSION-009-independent-panes-and-selective-guide-visibility.md)
    - [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-003-C-003`, `F-DSN-SHELL-003-C-004`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-001-C-003`, `F-DSN-CANVAS-001-C-004`, `F-DSN-CANVAS-001-C-005`)
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-003-C-009`, `F-DSN-HIERARCHY-003-C-010`)
    - [UC-DSN-002: Independent 3-Pane and Hierarchy Selective Visibility Toggles](../../../product/usecases/UC-DSN-002-pane-and-hierarchy-visibility-toggles.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `ef38149f-1536-4264-bf96-bdb4b24f35dc`
  - **Implementation Conversation ID:** `ef38149f-1536-4264-bf96-bdb4b24f35dc`
  - **Retrospective Conversation ID:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-221-preparation-logs.zip](./TASK-221-preparation-logs.zip)
    - Implementation Logs: [TASK-221-logs.zip](./TASK-221-logs.zip)
    - Retrospective Logs: None

---

## SECTION I: WHAT (Design & Scope)

### 1. Goal & Context
Replace the single "Show Guide Lines" toolbar button in Scene Designer (`pacdesigner`) with 3 independent pane visibility toggles (GamePane, GuidePane, EditorPane), decouple and enable selective GuidePane visibility checkboxes in the Scene Hierarchy tree for all scene elements, and implement comprehensive End-to-End (E2E) automated tests.

### 2. Frozen Design Decisions
1. **Toolbar & View Menu 3-Pane Actions:**
   - Toolbar replaces single "Show Guide Lines" action with three dedicated toggle actions:
     - `action_toggle_game_pane`: Toggles `GamePane` visibility (`CanvasPaneManager.set_game_pane_visible`, `DocumentContext.set_game_pane_visible`). Shortcut `Ctrl+1`. Default: `True`.
     - `action_toggle_guide_pane`: Toggles `GuidePane` visibility (`CanvasPaneManager.set_guide_pane_visible`, `DocumentContext.set_guide_pane_visible`). Shortcut `Ctrl+2` (or `G`). Default: `True`.
     - `action_toggle_edit_pane`: Toggles `EditorPane` visibility (`CanvasPaneManager.set_edit_pane_visible`, `DocumentContext.set_edit_pane_visible`). Shortcut `Ctrl+3`. Default: `True`.
   - Also wire into `View -> Panes` menu actions (`Game Pane`, `Guide Pane`, `Edit Pane`).
   - **Interaction & Event Dispatch Suppression (Strict Coupling):** When a master pane is toggled off (e.g. `EditorPane`), it is hidden visually AND completely disabled for mouse event dispatch/hit-testing (does not intercept clicks destined for elements underneath).
   - Master pane toggles override individual element visibility without mutating hierarchy checkbox states or forcing master panes visible on selection.

2. **Clean Break Refactoring of Visibility State:**
   - Replace legacy `guide_lines_visible` / `guide_lines_visibility_changed` entirely across `DocumentContext`, `VisibilityManager`, `MainWindow`, and test files with explicit 3-pane states: `game_pane_visible`, `guide_pane_visible`, `edit_pane_visible` (and Qt signal `pane_visibility_changed(pane: str, visible: bool)` or individual `game_pane_visibility_changed`, `guide_pane_visibility_changed`, `edit_pane_visibility_changed`).

3. **Selective Guide Visibility in Hierarchy (Per-Component & Tri-State Reflection):**
   - Hierarchy tree `[🧭 Guide]` column checkbox toggles dispatch strictly to `GuidePane` (`pane='guide'`) without coupling to or mutating `GamePane` visual state.
   - For composite drawings:
     - Each child component (Movement, Hotspot, Obstacle, Perspective, Audio) has discrete guide visibility keying (`entity_id=f"{drawing_id}:{component_type}"`).
     - Toggling the parent Drawing node cascades to all its child components.
     - When some child components are visible and others hidden, the parent Drawing node reflects `Qt.CheckState.PartiallyChecked`.
   - Element coverage: Environment hotspots, player start, perspective scaling guide, entrances, walkbox, static obstacles, and composite drawing components.

4. **Polymorphic CanvasElement Visibility Interface:**
   - Extend `CanvasElement` base class / protocol with uniform polymorphic visibility setters:
     - `set_visible_in_game_pane(self, *, visible: bool) -> None`
     - `set_visible_in_guide_pane(self, *, visible: bool) -> None`
     - `is_visible_in_game_pane: bool`
     - `is_visible_in_guide_pane: bool`
   - Default implementations on base classes provide safe no-ops or default boolean storage for elements only applicable to one pane.

5. **E2E Test Suite:**
   - File: `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` using `DesignerAppDriver` verifying all pane and hierarchy toggles (`UC-DSN-002`).

### 3. Work Packages & Sequential Execution Plan

#### WP1: State & Master Pane Toggle Refactoring
- Clean break replacement of `guide_lines_visible` / `guide_lines_visibility_changed` with 3-pane states on `VisibilityManager` and `DocumentContext` (`game_pane_visible`, `guide_pane_visible`, `edit_pane_visible`, `pane_visibility_changed`).
- Implement independent pane visibility methods on `CanvasPaneManager` (`set_game_pane_visible`, `set_guide_pane_visible`, `set_edit_pane_visible`).
- Enforce strict coupling: inactive/hidden panes suppress both rendering AND mouse event dispatch / hit-testing.
- Update `MainWindow` actions (`action_toggle_game_pane`, `action_toggle_guide_pane`, `action_toggle_edit_pane`), toolbar, and `View -> Panes` menu actions (`Ctrl+1`, `Ctrl+2` / `G`, `Ctrl+3`).
- Update existing unit tests (`test_main_window.py`, `test_scene_canvas_view.py`, `test_document_context.py`) and synchronize spec hashes (`F-DSN-CANVAS-001-C-002`, `F-DSN-CANVAS-001-C-003`).

#### WP2: Polymorphic CanvasElement Visibility Interface
- Extend `CanvasElement` protocol in `protocols.py` with `set_visible_in_game_pane(self, *, visible: bool) -> None`, `set_visible_in_guide_pane(self, *, visible: bool) -> None`, `is_visible_in_game_pane: bool`, and `is_visible_in_guide_pane: bool`.
- Provide default safe no-op implementations in `BaseCanvasElement` / concrete elements.
- Adapt `SceneProjectionBuilder` and concrete element draw routines to filter by their respective pane visibility flag.

#### WP3: Selective Guide Column Visibility & Parent Cascade in SceneTreeModel
- Refactor `SceneTreeModel._get_guide_check_state` and `_set_guide_visibility`:
  - Support discrete child component guide visibility keys (`entity_id=f"{drawing_id}:{component_type}"`).
  - Implement cascading toggles from parent Drawing node to child components.
  - Implement tri-state reflection (`Qt.CheckState.PartiallyChecked`) when some child components are visible and others hidden.
  - Ensure all environment/navigation guide items (walkbox, static obstacles, scenery hotspots, player, perspective scaling, entrances) dispatch strictly to `pane="guide"`.

#### WP4: Automated E2E Test Suite (UC-DSN-002)
- Implement `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` using `DesignerAppDriver` covering all 12 declarative workflow steps from `UC-DSN-002`.
- Run full preflight and verification gate (`poetry run python run_qa.py`).

### 4. Module Size Pre-Flight Check (CDE-PYT-018 / CDE-TST-011)

| File Path | Current LOC | Est. Change | Expected Post LOC | Limit | Status / Decomposition Plan |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/app/main_window.py` | 270 | +25 | ~295 | 400 | OK (<400) |
| `src/pacdesigner/state/visibility_manager.py` | 75 | +20 | ~95 | 400 | OK (<400) |
| `src/pacdesigner/state/document_context.py` | 331 | +15 | ~346 | 400 | OK (<400) |
| `src/pacdesigner/canvaspane/pane_manager.py` | 81 | +30 | ~111 | 400 | OK (<400) |
| `src/pacdesigner/canvaspane/protocols.py` | 135 | +20 | ~155 | 400 | OK (<400) |
| `src/pacdesigner/hierarchy/scene_tree_model.py` | 327 | +35 | ~362 | 400 | OK (<400) |
| `tests/functional/unit/pacdesigner/app/test_main_window.py` | 145 | +10 | ~155 | 400 | OK (<400) |
| `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | 235 | 0 | ~235 | 400 | OK (<400) |
| `tests/functional/unit/pacdesigner/state/test_document_context.py` | 146 | +15 | ~161 | 400 | OK (<400) |
| `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` | 0 (New) | +180 | ~180 | 400 | OK (<400) |

---

## SECTION II: HOW (Implementation Details)

### 1. Affected Files
- `src/pacdesigner/app/main_window.py`
- `src/pacdesigner/state/visibility_manager.py`
- `src/pacdesigner/state/document_context.py`
- `src/pacdesigner/canvaspane/pane_manager.py`
- `src/pacdesigner/canvaspane/protocols.py`
- `src/pacdesigner/canvaspane/base_element.py`
- `src/pacdesigner/canvaspane/projection_builder.py`
- `src/pacdesigner/hierarchy/scene_tree_model.py`
- `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py`
- `tests/functional/unit/pacdesigner/app/test_main_window.py`
- `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
- `tests/functional/unit/pacdesigner/state/test_document_context.py`

### 2. Step-by-Step Execution Plan
1. Update `VisibilityManager` and `DocumentContext` to implement clean break 3-pane states (`game_pane_visible`, `guide_pane_visible`, `edit_pane_visible`) removing legacy `guide_lines_visible`.
2. Extend `CanvasElement` protocol and base elements with uniform polymorphic visibility setters (`set_visible_in_game_pane`, `set_visible_in_guide_pane`, `is_visible_in_game_pane`, `is_visible_in_guide_pane`).
3. Update `CanvasPaneManager` and concrete panes (`GamePane`, `GuidePane`, `EditorPane`) to enforce strict coupling: inactive/hidden panes suppress both rendering and event dispatch.
4. Update `MainWindow` actions, toolbar, and `View -> Panes` menu to expose the 3 pane toggles with shortcuts `Ctrl+1`, `Ctrl+2` (`G`), `Ctrl+3`.
5. Refactor `SceneTreeModel` guide column handling to support discrete per-component keys, parent drawing cascade, and tri-state checkbox reflection.
6. Update existing unit tests to reflect the new 3-pane context API.
7. Implement `test_e2e_pane_and_hierarchy_visibility.py` using `DesignerAppDriver` covering [UC-DSN-002].
8. Execute pre-flight checks and full QA gate (`poetry run python run_qa.py`).

### 3. Implementation Log
- **WP1 (Commit: `146cc86`)**:
  - Replaced legacy single `guide_lines_visible` property in `VisibilityManager` with 3 mutually independent pane states: `game_pane_visible`, `guide_pane_visible`, `edit_pane_visible` and `pane_visibility_changed(pane, visible)`.
  - Updated `DocumentContext` delegates and signals.
  - Added `set_game_pane_visible`, `set_guide_pane_visible`, `set_edit_pane_visible` to `CanvasPaneManager`.
  - Added `_toggle_game_pane_action`, `_toggle_guide_pane_action`, `_toggle_edit_pane_action` to `MainWindow` in toolbar and `View -> Panes` menu.
  - Cleaned up legacy `guide_lines_visible` references across `test_main_window.py`, `test_scene_canvas_view.py`, and `test_document_context.py`.
- **WP2 (Commit: `a7b03e5`)**:
  - Extended `CanvasElement` protocol in `src/pacdesigner/canvaspane/protocols.py` with `set_visible_in_game_pane`, `set_visible_in_guide_pane`, `is_visible_in_game_pane`, `is_visible_in_guide_pane`.
  - Implemented polymorphic methods on `BackgroundElement`, `ForegroundElement`, `WalkboxElement`, `HotspotElement`, `NavigationPointElement`, `PlayerCharacterElement`, and `DrawableElement`.
  - Updated `SceneProjectionBuilder._on_item_visibility_changed` to dispatch to all `CanvasElement` instances.
  - Updated test stubs across `test_editor_pane.py`, `test_game_pane.py`, `test_protocols.py`, and `test_scene_model.py`.
- **WP3 (Commit: `b523e2d`)**:
  - Refactored `SceneTreeModel._get_guide_check_state` and `_set_guide_visibility` for discrete component keys (`item_id.removeprefix("hotspot:")`).
  - Added parent Drawing cascading toggle and tri-state calculation considering both parent entity guide visibility and child component check states.
  - Subscribed `SceneTreeModel` to `item_visibility_changed`.
  - Decoupled `DrawableElement` guide visibility from game visibility.
  - Added unit test suite in `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`.
- **WP4 (Commit: `ac4186d`)**:
  - Extended `DesignerAppDriver` with Action-State DSL methods: `toggle_main_pane` and `toggle_hierarchy_visibility`.
  - Updated sandbox scene fixture with composite drawing entity (`barrel_1`), patrol movement, and embedded hotspot.
  - Updated `SceneProjectionBuilder._on_item_visibility_changed` to map `walkbox` entity to `walkbox_main`.
  - Implemented automated E2E test suite `test_e2e_pane_and_hierarchy_visibility.py` verifying all 12 declarative workflow steps of `UC-DSN-002`.
- **Follow-up (Commit: `32cc401`)**:
  - Connected `self._context.item_visibility_changed` to `CanvasPaneWidget.update()` to trigger viewport repaints on individual scene tree hierarchy toggles.
  - Enhanced E2E test `test_e2e_pane_and_hierarchy_visibility.py` to assert that `CanvasPaneWidget.update()` is called during hierarchy toggles.
  - Updated `test_canvas_pane_widget.py` for signal coverage.

---

## SECTION III: QA (Quality Assurance Gate)

### 1. Targeted Verification
- `poetry run pytest tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` -> PASSED
- `poetry run pytest tests/functional/e2e/pacdesigner/` -> 1 passed, 1 xfailed in 0.60s
- `poetry run python run_qa.py --preflight` -> PASSED (Format, Lint, Pyright)

### 2. Full QA Gate
- `poetry run python run_qa.py` -> PASSED (1148 tests passed, 0 failures, 100% compliance)

---

## SECTION IV: Retrospective & Synthesis

### 1. Execution Summary
- All 4 work packages were delivered cleanly with 100% test coverage and compliance.
- Resolved follow-up viewport repaint synchronization issue where individual hierarchy item visibility changes updated projection elements in memory but omitted triggering `CanvasPaneWidget.update()`.

### 2. Actionable Lessons Learned for Repository
- **Viewport Repaint Subscriptions**: Whenever adding domain/item visibility signals to `DocumentContext`, always ensure UI viewport widgets (`CanvasPaneWidget`) are connected to request repaints via `self.update()`, and verify this via E2E/integration tests rather than solely inspecting in-memory model flags.
