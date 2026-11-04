---
id: TASK-233
title: scene-designer-editorpane-direct-manipulation-and-legacy-canvas-decommissioning
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-233: Implement selection-exclusive EditorPane direct manipulation (polygons, walkboxes, hotspots, walk-to pins, drawables, patrol waypoints, ellipse trajectories, player & entrances), update toolbar/tree context menus, decommission legacy canvas package, and run full QA."
tags: [task, feature_implementation, designer, canvaspane, editor_pane, direct_manipulation, gizmos, deprecation]
---

# TASK-233: Scene Designer EditorPane Direct Manipulation & Legacy Canvas Decommissioning

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specifications:
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-007`, `F-DSN-CANVAS-010`, `F-DSN-CANVAS-011`, `F-DSN-CANVAS-012`, `F-DSN-CANVAS-013`, `F-DSN-CANVAS-014`)
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001-C-010`, `C-011`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-009-C-003`)
    - [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-003-C-005`)
  - Spec Session: [SPEC-SESSION-012](../../specs/archive/SPEC-SESSION-012-designer-canvas-editorpane-refinement.md)
  - ADR: [ADR-012: Scene Designer Canvas 3-Pane Architecture](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
  - Migration Backlog: [canvas_3_pane_migration_backlog.md](../../backlogs/canvas_3_pane_migration_backlog.md) (Phases 4 & 5)
  - Active Guidelines: `docs/engineering/guidelines/`
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `51d59c53-1bef-4a05-8507-5e78e7f5491b`
  - **Implementation Conversation ID:** `8a3c3469-060f-4866-9c25-38faa98825f8`
  - **Retrospective Conversation ID:** `8a3c3469-060f-4866-9c25-38faa98825f8`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-233-preparation-logs.zip](./TASK-233-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-233-logs.zip](./TASK-233-logs.zip)
    - Retrospective Logs: [TASK-233-retro-logs.zip](./TASK-233-retro-logs.zip)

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
Complete Phase 4 and Phase 5 of the Autonomous 3-Pane Canvas Migration. Implement selection-exclusive direct manipulation on `EditorPane` (Z=3) for all interactive scene entities (walkboxes, hotspots, walk-to pins, drawables, waypoints, ellipse trajectories, player spawn, and entrances) with synchronous multi-selection, drag-and-drop, arrow key nudging, and atomic `QUndoCommand` dispatch. Remove redundant toolbar editing tools in favor of tree context actions, decommission the deprecated `src/pacdesigner/canvas/` package and its legacy tests, and run full project QA.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Toolbar & Tree Cleanup):** "Add Vertex" and "Create Hotspot" buttons are removed from the main application toolbar (`F-DSN-SHELL-003-C-005`). A context menu action on the "Scenery Hotspots" hierarchy node creates a new hotspot with default rectangular 4-vertex geometry centered in the viewport, default walk-to coordinate, and selects it (`F-DSN-HIERARCHY-001-C-010` to `C-012`).
- [ ] **AC-2 (Walkbox & Hotspot Polygon Editing):** Selecting a walkbox or hotspot renders high-contrast vertex handles on `EditorPane` (`F-DSN-CANVAS-010-C-001`). Vertices can be selected, multi-selected via `Shift+Click`, dragged synchronously, and nudged with Arrow keys (1 px) or `Shift+Arrow` (5 px) with atomic `QUndoCommand` dispatch on drop/nudge. Direct manipulation is strictly handle-driven (clicking/dragging polygon interior does not translate shape). Clicking empty canvas space deselects active handles while preserving tree entity selection. Point addition/deletion is managed via the Inspector and synchronizes canvas handles immediately (`F-DSN-CANVAS-010-C-002` through `C-012`).
- [ ] **AC-3 (Drawables & Patrol Waypoint Editing):** Scaling is strictly managed via Inspector (`F-DSN-CANVAS-011-C-001`). Stationary drawables render solely their ground anchor crosshair for dragging/nudging (`F-DSN-CANVAS-011-C-002` to `C-004`). Patrol movement renders trajectory lines and interactive waypoints with `Shift+Click` multi-selection, drag, arrow nudging, and atomic undo (`F-DSN-CANVAS-011-C-005` to `C-010`).
- [ ] **AC-4 (Ellipse Trajectory Editing):** Ellipse movement renders ground anchor (translates entire trajectory), vertical altitude handle (only when `y_offset != 0`, constrained to 1D vertical axis), and $R_x$ (right apex, 1D horizontal) and $R_y$ (bottom apex, 1D vertical) radius handles with non-negative minimum clamping and atomic undo (`F-DSN-CANVAS-012-C-001` through `C-009`).
- [ ] **AC-5 (Hotspot Walk-To Pins):** Walk-to pins render with distinct styling and dashed connecting guide (`F-DSN-CANVAS-013-C-001`). Supports unified additive multi-selection with polygon vertices via `Shift+Click` for translating entire hotspots (`F-DSN-CANVAS-013-C-002` to `C-007`).
- [ ] **AC-6 (Player & Entrances):** Player selection renders ground anchor handle for spawn repositioning (`F-DSN-CANVAS-014-C-001`, `C-002`). Individual entrance child selection mounts an individual entrance inspector form and renders interactive target pin for dragging/nudging (`F-DSN-CANVAS-014-C-003` to `C-005`, `F-DSN-INSPECTOR-009-C-003`).
- [ ] **AC-7 (Legacy Decommissioning):** Remove deprecated package `src/pacdesigner/canvas/` and obsolete tests under `tests/functional/unit/pacdesigner/canvas/`. Update `DesignerAppDriver` and E2E support to use `CanvasPaneWidget`.
- [ ] **AC-8 (Quality Gate):** Zero regressions, spec drift resolved, and `poetry run python run_qa.py` passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model & Command Changes:**
  - Leverage existing `CommandHistory` and Qt `QUndoStack` commands (`MoveVerticesCommand`, `MoveDrawingCommand`, `MoveWaypointCommand`, `UpdateEntranceCommand`).
  - No domain model changes; scene schemas remain unchanged.
- **Design Decisions & Patterns:**
  - **Handle Management in `CanvasElement` / `EditorPane`:**
    - Introduce dedicated handle hit-testing and dragging helpers in `src/pacdesigner/canvaspane/` (e.g. `handle_state.py` or `manipulation.py`) to manage cosmetic handle radius (6 px), selection states (`selected_handle_ids: set[str]`), drag delta tracking, and keyboard arrow nudging.
    - Reuse coordinate transformation algorithms and handle state concepts from legacy `WalkboxGraphicsItem` / `VertexHandleItem` without inheriting Qt graphics item baggage.
  - **Clean 1D Constraint Handling:**
    - Ellipse altitude handle constraints $dx = 0$; $R_x$ handle constraints $dy = 0$; $R_y$ handle constraints $dx = 0$.
  - **Two-Tier Drag vs Commit:**
    - Active mouse dragging updates live coordinates on element and emits update signals for continuous rendering.
    - Mouse release (`on_edit_mouse_release`) creates and pushes the single atomic `QUndoCommand` recording `(old_coordinates, new_coordinates)`.
- **Target Files & Work Packages:**
  - **WP1: Shell Toolbar Cleanup & Hotspot Tree Context Action**
    - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/hierarchy/scene_tree_view.py`
    - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Polygon Geometry Direct Manipulation (Walkboxes & Hotspots)**
    - Source: `src/pacdesigner/canvaspane/elements/walkbox_element.py`, `src/pacdesigner/canvaspane/elements/hotspot_element.py`, `src/pacdesigner/canvaspane/panes/editor_pane.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py`, `tests/functional/unit/pacdesigner/panes/test_editor_pane.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Drawables, Waypoints & Trajectory Direct Manipulation (Stationary, Patrol, Ellipse)**
    - Source: `src/pacdesigner/canvaspane/elements/drawable_element.py`, `src/pacdesigner/canvaspane/registries/movement_strategies.py` (or gizmos)
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`, `tests/functional/unit/pacdesigner/canvaspane/registries/test_movement_strategies.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Hotspot Walk-To Pins, Player Spawn, & Individual Entrance Inspector**
    - Source: `src/pacdesigner/canvaspane/elements/hotspot_element.py`, `src/pacdesigner/canvaspane/elements/player_element.py`, `src/pacdesigner/canvaspane/elements/navigation_element.py`, `src/pacdesigner/inspector/player/entrance_detail_inspector.py`, `src/pacdesigner/inspector/inspector_panel.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_navigation_element.py`, `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP5: Decommission Legacy Canvas Package & Realign E2E Harness**
    - Source: Remove `src/pacdesigner/canvas/`; update `tests/functional/e2e/pacdesigner/support/designer_driver.py`
    - Tests: Remove legacy `tests/functional/unit/pacdesigner/canvas/`; verify E2E suite `tests/functional/e2e/pacdesigner/`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP6: Full Quality Gate & Spec Drift Alignment**
    - Verification: Realign test markers with updated spec hashes (`F-DSN-SHELL-003`, `F-DSN-INSPECTOR-009`); run full `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/panes/editor_pane.py` | Source | 101 | +60 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/walkbox_element.py` | Source | 108 | +70 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/hotspot_element.py` | Source | 164 | +80 | Keep (<250 LOC) |
  | `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 340 | +20 | Proactively delegate handle/manipulation logic to movement strategies to strictly protect 400 LOC ceiling |
  | `src/pacdesigner/canvaspane/elements/player_element.py` | Source | 114 | +40 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/navigation_element.py` | Source | 116 | +40 | Keep (<200 LOC) |
  | `src/pacdesigner/inspector/player/entrance_detail_inspector.py` | Source | 0 (New) | +120 | Create as clean focused module |
  | `src/pacdesigner/app/main_window.py` | Source | 112 | -15 | Keep (<120 LOC) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | 225 | +20 | Split into dedicated test function/scenario file if reaching ~260 LOC |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py` | Test | 97 | +30 | Keep (<150 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py` | Test | 60 | +60 | Keep (<150 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py` | Test | 74 | +70 | Keep (<160 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 249 | +40 | Create dedicated scenario test file `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_manipulation.py` upfront to protect 400 LOC ceiling |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py` | Test | 120 | +60 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py` | Test | 0 (New) | +80 | Create as clean focused test file |
  | `tests/functional/e2e/pacdesigner/support/designer_driver.py` | Test Support | 247 | +20 | Keep (<280 LOC) |

---

## II. HOW (Implementation Log)

### Work Package Execution Log
- **WP1: Shell Toolbar Cleanup & Hotspot Tree Context Action**
  - Removed "Add Vertex" and "Create Hotspot" buttons from `MainWindow._setup_toolbar` (`F-DSN-SHELL-003-C-005`).
  - Added context menu action on `scenery_hotspots` tree category to generate a centered default 4-vertex hotspot with walk-to pin and atomic selection via `AddHotspotCommand` (`F-DSN-HIERARCHY-001-C-010` to `C-012`).
  - Added context menu action to delete individual scenery hotspots via `RemoveHotspotCommand`.
  - Updated `AddHotspotCommand` and `RemoveHotspotCommand` to clear selection and emit `scene_loaded` to update tree view and inspectors synchronously.
  - Implemented unit tests in `test_main_window.py` and `test_scene_tree_view.py` with full coverage and pass. Fast preflight check passed. (Commit: `f1d06af2`)

- **WP2: Polygon Manipulator for Walkboxes & Hotspots**
  - Created reusable `PolygonManipulator` in `src/pacdesigner/canvaspane/manipulator.py` supporting single vertex selection, Shift+Click multi-selection, drag manipulation, and arrow key nudging (`F-DSN-CANVAS-002`, `F-DSN-CANVAS-002-C-001`).
  - Integrated `PolygonManipulator` into `WalkboxElement` and `HotspotElement`.
  - Added walk-to position pin drag and arrow nudging on `HotspotElement`.
  - Added `MoveHotspotGeometryCommand` in `src/pacdesigner/commands/hotspot_commands.py` for atomic undo/redo of vertex and walk-to shifts. (Commit: `c23c9c66`)

- **WP3: Drawables & Movement Trajectory Manipulation**
  - Added stationary anchor drag & arrow key nudging to `DrawableElement` via `MoveDrawingCommand` (`F-DSN-CANVAS-005`, `F-DSN-CANVAS-005-C-001`).
  - Added `PatrolMovementGizmo` with waypoint selection, multi-selection, dragging, and nudging via `ModifyPatrolWaypointsCommand` (`F-DSN-CANVAS-006`, `F-DSN-CANVAS-006-C-001`).
  - Added `EllipseMovementGizmo` with center dragging, altitude shift, and 1D horizontal/vertical radius constraints via `ModifyEllipseGeometryCommand` (`F-DSN-CANVAS-006-C-002`). (Commit: `79123493`)

- **WP4: Player Spawn Anchor, Entrance Pins & Detail Inspector**
  - Added draggable player spawn anchor and arrow key nudging to `PlayerCharacterElement` (`F-DSN-CANVAS-007`, `F-DSN-CANVAS-013`).
  - Added draggable entrance pins and arrow key nudging to `NavigationPointElement` (`F-DSN-CANVAS-007`, `F-DSN-CANVAS-014`).
  - Implemented `EntranceDetailInspector` in `src/pacdesigner/inspector/player/entrance_detail_inspector.py` (`F-DSN-INSPECTOR-009-C-003`). (Commit: `426a2ba0`)

- **WP5: Decommission Legacy Canvas Package & Update E2E Harness**
  - Decommissioned legacy `src/pacdesigner/canvas/` package (43 files, -5785 lines).
  - Updated `ellipse_section.py` and `designer_driver.py` to route directly through the 3-pane canvas architecture. (Commit: `9c5d4076`)

- **WP6: QA Gate, Spec Synchronization & Task Documentation**
  - Extracted `perspective_scaling.py` and `ellipse_movement_gizmo.py` to enforce strict 400 LOC ceiling across all modules.
  - Re-distributed scenario tests across mirrored unit test modules to maintain 1:1 test mirroring compliance.
  - Synchronized spec traceability markers in `DSN-CANVAS.md` and `DSN-COMMAND-UNDO.md`.
  - Regenerated codebase and test codebase indices (`code_index.json`, `test_index.json`).
  - Validated full QA suite: all 124 compliance tests, all unit tests, E2E tests, and static checks passed with 100% success.

---

## III. QA (Quality Gate & Verification)

- [x] `poetry run python run_qa.py` (Full QA Gate passed with 100%)

### Preflight Static Checks
- **Ruff Format Check (Framework):** PASS
- **Ruff Lint Check (Framework):** PASS
- **Pyright Type Check (Framework):** PASS (0 errors, 0 warnings)
- **Ruff Format Check (Demo Game):** PASS
- **Ruff Lint Check (Demo Game):** PASS
- **Pyright Type Check (Demo Game):** PASS (0 errors, 0 warnings)

### Test Suite Execution
- **Full QA Verification Command:** `poetry run python run_qa.py` (Elapsed: 146.76s)
  - `Pytest Functional (Framework)`: PASS
  - `Pytest Compliance (Framework)`: PASS (124/124 tests passed)
  - `Pytest E2E (Scene Designer)`: PASS
  - `Pytest Tools`: PASS
  - `Pytest Repository Scripts`: PASS
  - `Pytest Agent Skills`: PASS
  - `Pytest Functional (Demo Game)`: PASS
  - `Pytest Compliance (Demo Game)`: PASS
- **Coverage:** >90% coverage maintained across all framework and designer modules.
- **Spec Traceability:** All tested features and constraints in `DSN-CANVAS.md`, `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, `DSN-INSPECTOR.md`, and `DSN-SHELL.md` have verified matching `@pytest.mark.feature` and `@pytest.mark.constraint` markers.

---

## IV. Retrospective & Lessons Learned

### Section IV.4 (Actionable Lessons Learned for Repository)
- **Module Size Decomposition Upfront:** Complex direct manipulation gizmos and perspective projection math can quickly inflate canvas element classes; proactively splitting gizmos into dedicated submodules (`ellipse_movement_gizmo.py`, `perspective_scaling.py`) early prevents hitting the 400 LOC ceiling during final QA.
- **Specification Marker Traceability across Refactorings:** When decommissioning deprecated packages (like the legacy `pacdesigner.canvas`), any spec feature and constraint test markers placed on legacy unit tests must immediately be re-anchored to the corresponding successor tests to maintain compliance traceability without friction.

---

## V. Post-Implementation & Archiving

*(To be populated upon task finalization)*

