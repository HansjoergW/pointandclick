---
id: TASK-235
title: fix-editorpane-movement-selection-vertex-persistence-and-trajectory-wireframes
type: task
status: planned
task_type: BUG_FIX
description: "Fix movement trajectory selection, vertex persistence across rebuilds, and add contextual trajectory and polygon wireframe rendering in EditorPane."
tags: [task, bug_fix, designer, canvaspane, movement, editorpane]
---

# TASK-235: Fix EditorPane Movement Selection, Vertex Persistence, and Trajectory Wireframes

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [SPEC-DSN-CANVAS](../../../../docs/product/specs/dsn/DSN-CANVAS.md) (Constraints: `F-DSN-CANVAS-010-C-001`, `F-DSN-CANVAS-010-C-013`, `F-DSN-CANVAS-011-C-005`, `F-DSN-CANVAS-011-C-007`, `F-DSN-CANVAS-011-C-008`, `F-DSN-CANVAS-011-C-010`, `F-DSN-CANVAS-012-C-001`, `F-DSN-CANVAS-012-C-002`, `F-DSN-CANVAS-012-C-007`, `F-DSN-CANVAS-012-C-008`)
  - Requirement: [SPEC-DSN-HIERARCHY](../../../../docs/product/specs/dsn/DSN-HIERARCHY.md) (Constraints: `F-DSN-HIERARCHY-001-C-002`, `F-DSN-HIERARCHY-001-C-006`)
  - Use Case: [UC-DSN-005: Movement Trajectory Direct Manipulation and Wireframe Editing in EditorPane](../../../../docs/product/usecases/UC-DSN-005-movement-trajectory-direct-manipulation-in-editorpane.md)
  - Bug Report: Movement trajectory markers only visible when parent node selected; vertices deselected/lost during drag or keyboard nudge; connecting lines / wireframe guides missing in EditorPane during movement editing; polygon outline wireframe consistency.
  - Active Guidelines: [Guidelines](../../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5e49fa9a-de96-4ccc-bc43-1eaeccd32f8b`
  - **Implementation Conversation ID:** `5e49fa9a-de96-4ccc-bc43-1eaeccd32f8b`
  - **Retrospective Conversation ID:** `5e49fa9a-de96-4ccc-bc43-1eaeccd32f8b`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-235-preparation-logs.zip](./TASK-235-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-235-logs.zip](./TASK-235-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-235-retro-logs.zip](./TASK-235-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Address UX inconsistencies and interaction bugs in the Scene Designer `EditorPane` during movement trajectory and geometry editing:
1. **Movement Selection Alignment:** Selecting the composite drawing's child `Movement` node (`<drawing_id>:movement`) activates movement trajectory handles and trajectory wireframe editing on `EditorPane`. Selecting the parent drawing node retains entity-level selection (anchor crosshair / bounding box) and does not clutter the canvas with waypoint handles.
2. **State Preservation Protocol for Movement Handles (LL-IMP-021):** Waypoint handle selections in `PatrolMovementGizmo` and active handle states in `EllipseMovementGizmo` persist across command dispatch, mouse drag releases, and keyboard nudges instead of losing focus/deselection upon projection rebuild.
3. **Contextual Trajectory Wireframes in EditorPane:** When a movement component is active in `EditorPane`, connecting lines/loops between waypoints (for patrol mode) and the orbital ellipse curve (for ellipse mode) are drawn directly on `EditorPane` under the interactive handles, independent of whether the passive `GuidePane` toggle is active.
4. **Contextual Polygon Wireframes in EditorPane:** Ensure walkbox and hotspot polygon outlines are clearly drawn in `EditorPane` whenever they are selected for editing, independent of the `GuidePane` toggle.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Tree Selection Dispatch):** Selecting a `<drawing_id>:movement` node in `DocumentContext` / `SceneTreeView` resolves to the corresponding `DrawableElement` in `CanvasSceneModel` and activates its movement editing mode on `EditorPane`.
- [ ] **AC2 (Parent Node Decoupling):** Selecting a drawing's parent node (`<drawing_id>`) renders solely the ground anchor crosshair on `EditorPane` without showing or intercepting movement trajectory handles.
- [ ] **AC3 (Patrol Waypoint Persistence):** Dragging or arrow-nudging patrol waypoint handles in `PatrolMovementGizmo` preserves the selected waypoint index/indices across the resulting `QUndoCommand` execution and projection update.
- [ ] **AC4 (Ellipse Handle Persistence):** Dragging or arrow-nudging ellipse handles in `EllipseMovementGizmo` preserves the active handle selection across the resulting `QUndoCommand` execution and projection update.
- [ ] **AC5 (Contextual Movement Wireframes in EditorPane):** When a movement component is active on `EditorPane`, `PatrolMovementGizmo.draw_edit_handles` renders connecting line segments (including loop subpath for loop mode) between waypoints, and `EllipseMovementGizmo.draw_edit_handles` renders the orbital ellipse curve and connecting stem.
- [ ] **AC6 (Contextual Polygon Wireframes in EditorPane):** Walkbox and hotspot elements render their high-contrast polygon boundary outline on `EditorPane` whenever selected, regardless of `GuidePane` visibility state.
- [ ] **AC7 (Automated Bug Reproduction Unit Tests):** Unit tests in `tests/functional/unit/pacdesigner/canvaspane/` verify reproduction of the reported defects (movement sub-node activation, waypoint persistence across command execution, and in-editor wireframe paths) and confirm the fixes.
- [ ] **AC8 (Dedicated End-to-End Movement Editing Suite):** Comprehensive E2E tests in `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` (and/or dedicated `test_e2e_movement_editing.py`) verify the complete user workflow:
  - Selecting the drawing movement subnode in the scene hierarchy tree.
  - Verifying EditorPane activates waypoint handles and renders the connecting trajectory wireframe.
  - Multi-selection and single-selection of waypoints in EditorPane.
  - Drag-and-drop manipulation and keyboard arrow nudging (with Shift modifier for 5px steps) with verification that selection is preserved.
  - Atomic undo/redo verification retaining active waypoint selection and restoring coordinates.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Sub-Element Selection Resolution in `SceneProjectionBuilder` and `CanvasSceneModel`:**
  - `SceneProjectionBuilder` handles item ID patterns such as `<drawing_id>:movement`:
    - It maps `<drawing_id>:movement` to the `DrawableElement` with entity ID `<drawing_id>`.
    - It informs `DrawableElement` whether movement mode is active (e.g. `drawable_element.set_edit_mode(mode="movement")` vs. `mode="anchor"`).
  - When `selected_item_id == drawing_id`, edit mode defaults to `anchor` (drawing anchor crosshair only).
  - When `selected_item_id == f"{drawing_id}:movement"`, edit mode switches to `movement` (movement gizmo active, anchor crosshair passive or hidden).
- **State Preservation Protocol (`VertexSelectableElement` / `HandleSelectableElement`):**
  - Implement `selected_vertex_indices` and `restore_selected_vertex_indices` on `DrawableElement` by delegating to its `MovementGizmo` (`PatrolMovementGizmo` or `EllipseMovementGizmo`).
  - In `SceneProjectionBuilder._on_drawing_changed` (and general drawing rebuilds), preserve handle selection for `<drawing_id>:movement` across rebuilds, matching the pattern in `_rebuild_geometry`.
- **Wireframe Rendering Separation:**
  - In `PatrolMovementGizmo.draw_edit_handles(painter)`: Render the connecting path (lines and optional loop) with cosmetic pen before rendering the draggable waypoint handle rectangles.
  - In `EllipseMovementGizmo.draw_edit_handles(painter)`: Render the orbital ellipse outline and vertical stem before drawing apex/center handles.
  - `WalkboxElement.draw_edit_pane` and `HotspotElement.draw_edit_pane` already render boundary polygons, confirmed to render cosmetics independently of `GuidePane` active state.
- **Target Files & Work Packages:**
  - **WP1: Bug Reproduction & Regression Unit Tests (DOC-TSK-005)**
    - Source: None (Test-first)
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_movement_selection_and_wireframes.py`
    - Gate: Targeted pytest to confirm bug failures -> commit/checkpoint
  - **WP2: Sub-Node Selection & Edit Mode Delegation**
    - Source:
      - `src/pacdesigner/canvaspane/elements/drawable_element.py`
      - `src/pacdesigner/canvaspane/projection_builder.py`
      - `src/pacdesigner/canvaspane/protocols.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_movement_selection_and_wireframes.py`
    - Gate: Targeted pytest + `run_qa.py --preflight`
  - **WP3: Trajectory Wireframes and State Preservation in Movement Gizmos**
    - Source:
      - `src/pacdesigner/canvaspane/movement_gizmos.py`
      - `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/canvaspane/test_movement_gizmos.py`
      - `tests/functional/unit/pacdesigner/canvaspane/test_movement_selection_and_wireframes.py`
    - Gate: Targeted pytest + `run_qa.py --preflight`
  - **WP4: Dedicated E2E Movement Editing Test Suite & Integration**
    - Source: None (Test additions & driver assertions)
    - Tests:
      - `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py`
      - `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py`
    - Scope:
      - Add E2E test verifying full movement editing workflow: selecting `<drawing_id>:movement`, handle activation, connecting wireframe existence, mouse drag and keyboard nudge (including 5px Shift-nudge), selection retention across undo/redo.
      - Expand `DesignerAppDriver` if helper actions (e.g. `driver.select_movement(drawing_id=...)`) are needed.
    - Gate: Full `poetry run python run_qa.py` verification suite

- **Module Size Pre-Flight Check (CDE-PYT-018, CDE-TST-011):**
  | Target File | Current LOC | Estimated Addition | Projected LOC | Status / Action |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/elements/drawable_element.py` | 330 | +25 | ~355 | PASS (<400 limit, dedicated delegation to gizmos) |
  | `src/pacdesigner/canvaspane/projection_builder.py` | 242 | +20 | ~262 | PASS (<400 limit) |
  | `src/pacdesigner/canvaspane/movement_gizmos.py` | 200 | +25 | ~225 | PASS (<400 limit) |
  | `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py` | 205 | +20 | ~225 | PASS (<400 limit) |
  | `src/pacdesigner/canvaspane/protocols.py` | 213 | +10 | ~223 | PASS (<400 limit) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_movement_selection_and_wireframes.py` (New) | 0 | +150 | ~150 | PASS (Dedicated new file, prevents bloat in test_movement_gizmos.py) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_movement_gizmos.py` | 164 | +20 | ~184 | PASS (<400 limit) |
  | `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` | 65 | +10 | ~75 | PASS (<400 limit) |
  | `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py` (New) | 0 | +120 | ~120 | PASS (Dedicated E2E file mirroring UC-DSN-005) |

---

## II. HOW (Execution & Real-time Logging)

### Work Package Execution Summary
- **WP1: Bug Reproduction & Regression Unit Tests (Commit: `02cc4360`)**
  - Created initial test file `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_movement.py` asserting `<drawing_id>:movement` subnode activation, selection persistence on drag/nudge, and trajectory wireframes in EditorPane.
- **WP2: Sub-Node Selection & Edit Mode Delegation (Commit: `6cfa8c19`)**
  - Updated `src/pacdesigner/canvaspane/elements/drawable_element.py` to support `edit_mode` (`"anchor"` vs `"movement"`), `set_edit_mode(...)`, and `VertexSelectableElement` protocol implementation delegating to movement gizmos.
  - Updated `src/pacdesigner/canvaspane/projection_builder.py` to resolve `<drawing_id>:movement` to the drawing element, set `edit_mode="movement"` on subnode selection, and preserve handle selection & edit mode across `_on_drawing_changed` rebuilds.
  - Updated `src/pacdesigner/canvaspane/movement_gizmos.py` and `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py` with `selected_indices` and `restore_selected_indices(...)`.
- **WP3: Trajectory Wireframes and State Preservation in Movement Gizmos (Commit: `804f9abc`)**
  - Updated `PatrolMovementGizmo.draw_edit_handles` to render cosmetic dashed path between waypoints (and close subpath if not pingpong) under the draggable waypoint rectangles.
  - Updated `EllipseMovementGizmo.draw_edit_handles` to render vertical stem and orbital flight ellipse wireframe under the apex/center handles.
  - Verified wireframe rendering in unit tests without requiring active GuidePane.
- **WP4: Dedicated E2E Movement Editing Test Suite & Integration (Commit: `bfd5bd98`)**
  - Created `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py` implementing `UC-DSN-005` covering 8 steps: drawing setup, parent node selection, subnode selection, waypoint selection, keyboard nudge, drag-and-drop, outside click deselection, and undo/redo coordinates preservation.
  - Fixed `_on_drawing_changed` in `SceneProjectionBuilder` to preserve `self._scene_model.selected_id` across element replacement.
- **Refactoring & Compliance Adjustments:**
  - Placed unit test under `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_movement.py` adhering to CDE-TST-001 (mirroring source structure) and CDE-TST-004 (target module import).
  - Compacted `DrawableElement` to 395 LOC, maintaining compliance with CDE-PYT-018 (<400 lines).
  - Updated docstring audit cache via `audit_docstrings.py --update` (902 symbols).
  - Renamed branch to `fix/task-235-editorpane-movement-wireframes-and-state-preservation` satisfying DOC-TSK-002.
  - Synchronized `code_index.json` and `test_index.json`.

---

## III. QA (Quality Gate & Verification)

- [x] `poetry run python run_qa.py`

### Verification Summary
- **Fast Pre-flight Check (`poetry run python run_qa.py --preflight`):**
  - Ruff Format Check: PASS
  - Ruff Lint Check: PASS
  - Pyright Type Check: PASS
- **Targeted Unit & E2E Tests:**
  - `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_movement.py`: 3 passed in 0.87s
  - `tests/functional/unit/pacdesigner/canvaspane/test_movement_gizmos.py`: 4 passed in 0.98s
  - `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py`: 1 passed in 0.35s
  - `tests/functional/unit/pacdesigner/` & `tests/functional/e2e/pacdesigner/`: 242 passed in 3.29s
- **Compliance Test Suite (`poetry run pytest tests/compliance/`):**
  - 123 passed.
  - All architecture, layer isolation, docstring judge, task compliance, and test structure checks: PASS.

---

## IV. Retrospective & Synthesized Learnings

### IV.4 Actionable Lessons Learned for Repository
- **Direct Manipulation Drag Guards:** In interactive gizmos (`MovementGizmo`, `Manipulator`), dragging logic on mouse move events must be strictly guarded by an explicit `self._is_dragging` boolean flag rather than merely checking if an element/handle is selected. This prevents passive cursor motions from modifying coordinates without button depression.
- **Gizmo State Restoration Synchronization:** When restoring selected vertex indices across model rebuilds (`restore_selected_indices`), ensure that all dependent drag and reference anchor coordinates (`_initial_values`, `_drag_start_pos`) are refreshed or cleanly separated from active dragging state.

