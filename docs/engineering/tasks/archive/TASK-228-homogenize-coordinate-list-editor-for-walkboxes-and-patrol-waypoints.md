---
id: TASK-228
title: homogenize-coordinate-list-editor-for-walkboxes-and-patrol-waypoints
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-228: Homogenize coordinate list editor component for walkbox vertices, hotspot polygons, and patrol waypoints with inline reordering controls."
tags: [task, refactoring, designer, inspector, walkbox, patrol, waypoints, ui_components]
---

# TASK-228: Homogenize Coordinate List Editor for Walkboxes and Patrol Waypoints

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md)
  - Bug Report: User UI consistency request regarding Walkbox polygon table vs. Patrol Waypoint editor rows
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [python_guideline.md](../../guidelines/code/python_guideline.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `7ba799d5-ca93-4736-b8c0-0ebf3d16ac7d`
  - **Implementation Conversation ID:** `7ba799d5-ca93-4736-b8c0-0ebf3d16ac7d`
  - **Retrospective Conversation ID:** `7ba799d5-ca93-4736-b8c0-0ebf3d16ac7d`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-228-preparation-logs.zip](./TASK-228-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-228-logs.zip](./TASK-228-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-228-retro-logs.zip](./TASK-228-retro-logs.zip) (Optional)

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
Currently, Walkbox and Hotspot polygons use a `QTableWidget` inside `PolygonDetailWidget` with separate bottom action buttons (`Add Point`, `Delete Point`, `Up`, `Down`), while `PatrolMovementSection` uses a custom dynamic row layout (label, X spinner, Y spinner, Delete button `✕`) without reordering capabilities.
The goal is to replace this disparity with a unified, reusable `CoordinateListWidget` in `src/pacdesigner/inspector/coordinate_list_widget.py` adopting the clean row-based layout from the Patrol Waypoints view, augmented with inline row controls (`▲` Move Up, `▼` Move Down, and `✕` Delete) where button availability automatically adapts to position (e.g. `▲` disabled on first item, `▼` disabled on last item, `✕` disabled when minimum vertex count reached), plus a standardized bottom `+ Add Point` / `+ Add Waypoint` button.
Canvas handle synchronization is preserved via `vertex_selected` signal and `set_selected_vertex()` method with visual selection highlighting.

### 2. Functional & Technical Acceptance Criteria
- [ ] A reusable `CoordinateListWidget` component exists in `src/pacdesigner/inspector/coordinate_list_widget.py` replacing the table-based `PolygonDetailWidget`.
- [ ] Protocol `CoordinateListAdapterProtocol` (replacing or serving as the base for `PolygonAdapterProtocol`) defines the unified coordinate sequence abstraction (`get_coordinates()`, `min_coordinates()`, `create_move_command()`, `create_insert_command()`, `create_delete_command()`, `create_reorder_command()`, `connect_changed()`).
- [ ] Walkbox and Hotspot adapters conform to `CoordinateListAdapterProtocol` in `src/pacdesigner/inspector/polygon_adapters.py`.
- [ ] A dedicated `PatrolWaypointsAdapter` is introduced in `src/pacdesigner/inspector/movement/patrol_adapter.py` conforming to `CoordinateListAdapterProtocol` and delegating commands to `ModifyPatrolWaypointsCommand`, keeping `polygon_adapters.py` clean under its LOC ceiling.
- [ ] Each coordinate row presents: coordinate index label (e.g. `#0` / `WP 1:`), X coordinate spinbox, Y coordinate spinbox, `▲` Up button, `▼` Down button, and `✕` Delete button.
- [ ] The `▲` button is disabled for the first element (`index == 0`).
- [ ] The `▼` button is disabled for the last element (`index == count - 1`).
- [ ] The `✕` Delete button is disabled when the current vertex count equals or falls below the adapter's `min_coordinates` requirement (min 3 for Walkbox/Hotspot polygons, min 2 for Patrol waypoints).
- [ ] Two-Tier Dispatch (LL-IMP-009): Spinners update model/view immediately on `valueChanged` while committing atomic `QUndoCommand` on `editingFinished`.
- [ ] Selection synchronization: `CoordinateListWidget` exposes `vertex_selected = Signal(int)` and `set_selected_vertex(index: int)` with visual active row highlighting, preserving bi-directional canvas gizmo handle selection.
- [ ] Clicking `▲` or `▼` swaps coordinates atomically via `create_reorder_command()`, enabling full Undo/Redo.
- [ ] Clicking `+ Add Point` / `+ Add Waypoint` appends a new vertex with intelligent default offset and commits via `create_insert_command()`.
- [ ] Walkbox inspector (`WalkboxInspector`), Hotspot inspector (`HotspotInspector`), and Patrol movement section (`PatrolMovementSection`) all share and reuse `CoordinateListWidget`.
- [ ] Obsolete `PolygonDetailWidget` is deleted cleanly without legacy shims.
- [ ] All existing tests and new unit tests for the unified component and adapters pass with full coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Architecture:**
  - Component: `src/pacdesigner/inspector/coordinate_list_widget.py`:
    - `CoordinateListWidget(adapter: CoordinateListAdapterProtocol, *, label_prefix: str = "#", add_button_label: str = "+ Add Point", parent: QWidget | None = None)`
    - Exposes `vertex_selected = Signal(int)` emitted when a row or its controls receive focus/click.
    - Exposes `set_selected_vertex(index: int)` to highlight a row without re-triggering signal emission loops.
    - Manages dynamic row widgets with in-place updates when count matches (`CDE-QT6-001`, `CDE-QT6-003`).
    - Two-tier spinbox dispatch: tracks `old_coord` on focus/start and creates move command on `editingFinished` (`LL-IMP-009`).
  - Protocol: `CoordinateListAdapterProtocol` in `src/pacdesigner/inspector/coordinate_list_widget.py` (or `polygon_adapters.py`):
    - `get_coordinates() -> list[tuple[float, float]]`
    - `update_coordinate(*, index: int, coord: tuple[float, float]) -> None`
    - `min_coordinates() -> int`
    - `connect_changed(*, slot: Callable[[], None]) -> None`
    - `create_move_command(*, index: int, old_coord: tuple[float, float], new_coord: tuple[float, float]) -> None`
    - `create_insert_command(*, index: int, coord: tuple[float, float]) -> None`
    - `create_delete_command(*, index: int, deleted_coord: tuple[float, float]) -> None`
    - `create_reorder_command(*, from_index: int, to_index: int) -> None`
  - Adapters:
    - `WalkboxPolygonAdapter` and `HotspotPolygonAdapter` in `src/pacdesigner/inspector/polygon_adapters.py` implement `CoordinateListAdapterProtocol`.
    - `PatrolWaypointsAdapter` in `src/pacdesigner/inspector/movement/patrol_adapter.py` implements `CoordinateListAdapterProtocol` for `PatrolMovementConfig.waypoints` with `min_coordinates = 2` and creates `ModifyPatrolWaypointsCommand`.
- **Target Files & Work Packages:**
  - **WP1: Unified Coordinate List Component, Protocol & Adapters**
    - Source:
      - `src/pacdesigner/inspector/coordinate_list_widget.py` (New unified widget & protocol)
      - `src/pacdesigner/inspector/movement/patrol_adapter.py` (New patrol adapter, keeping `polygon_adapters.py` under ceiling)
      - `src/pacdesigner/inspector/polygon_adapters.py` (Update walkbox and hotspot adapters to implement protocol)
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` (New tests for widget, selection, inline reorder, two-tier dispatch)
      - `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_adapter.py` (New tests for patrol adapter commands)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Inspector Integration (Walkbox, Hotspot, Patrol Section)**
    - Source:
      - `src/pacdesigner/inspector/walkbox_inspector.py` (Use `CoordinateListWidget`)
      - `src/pacdesigner/inspector/hotspot_inspector.py` (Use `CoordinateListWidget`)
      - `src/pacdesigner/inspector/movement/patrol_section.py` (Delegate waypoints section to `CoordinateListWidget`)
      - Remove obsolete `src/pacdesigner/inspector/polygon_detail_widget.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`
      - `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_section.py`
      - Remove or adapt `tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Full Quality Gate & Index Synchronization**
    - Verification: `poetry run python run_qa.py` (Monolithic QA gate: Ruff, Pyright, Pytest >90% coverage)
    - Synchronize module map and codebase indices.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions / Delta | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/inspector/coordinate_list_widget.py` | Source (New) | 0 | +190 | Keep (<200 LOC) |
  | `src/pacdesigner/inspector/movement/patrol_adapter.py` | Source (New) | 0 | +90 | Keep (<120 LOC) |
  | `src/pacdesigner/inspector/polygon_adapters.py` | Source | 275 | -10 | Keep (<280 LOC) |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 194 | -70 (delegates to widget) | Keep (<130 LOC) |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 61 | 0 | Keep (<70 LOC) |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 139 | 0 | Keep (<150 LOC) |
  | `src/pacdesigner/inspector/polygon_detail_widget.py` | Source (Delete) | 234 | -234 | Clean deletion |
  | `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` | Test (New) | 0 | +180 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_adapter.py` | Test (New) | 0 | +70 | Keep (<100 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_section.py` | Test (New) | 0 | +90 | Keep (<110 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py` | Test (Delete) | 172 | -172 | Clean deletion |

---

## II. HOW (Implementation Log)

### Step 1: Initialize Task & Branch
- Created dedicated feature branch `feat/task-228-coordinate-list-editor`.
- Moved task to active directory `docs/engineering/tasks/active/` and updated status to `IN_PROGRESS`.

### Step 2: Work Package 1 (WP1) - Unified Coordinate List Component, Protocol & Adapters
- Created `CoordinateListAdapterProtocol` and `CoordinateListWidget` in `src/pacdesigner/inspector/coordinate_list_widget.py` with inline reorder (`▲`/`▼`), delete (`✕`), add buttons, and selection synchronization (`vertex_selected` / `set_selected_vertex`).
- Created `PatrolWaypointsAdapter` in `src/pacdesigner/inspector/movement/patrol_adapter.py` to adapt patrol movement waypoints to `CoordinateListAdapterProtocol`.
- Updated `WalkboxPolygonAdapter` and `HotspotPolygonAdapter` in `src/pacdesigner/inspector/polygon_adapters.py` to support `CoordinateListAdapterProtocol`.
- Authored unit test suites:
  - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py`
  - `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_adapter.py`
- Verified targeted tests pass (7/7 passed) and preflight static checks pass cleanly.

### Step 3: Work Package 2 (WP2) - Inspector Integration & Clean Replacement
- Integrated `CoordinateListWidget` into `WalkboxInspector` (`src/pacdesigner/inspector/walkbox_inspector.py`).
- Integrated `CoordinateListWidget` into `HotspotInspector` (`src/pacdesigner/inspector/hotspot_inspector.py`).
- Refactored `PatrolMovementSection` (`src/pacdesigner/inspector/movement/patrol_section.py`) to delegate waypoints container to `CoordinateListWidget` with `PatrolWaypointsAdapter`.
- Deleted obsolete table-based `src/pacdesigner/inspector/polygon_detail_widget.py` cleanly.
- Added and updated tests:
  - `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`
  - `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_section.py`
  - Updated `tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py` and `test_registry.py`.
- Verified 37/37 inspector tests pass and preflight static checks pass cleanly.

### Step 4: Work Package 3 (WP3) - Full Quality Gate & Cleanup
- Removed obsolete test file `tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py`.
- Removed legacy alias `PolygonAdapterProtocol` from `polygon_adapters.py` in strict compliance with `CDE-PYT-009` (no backwards compatibility shims).
- Hardened `CoordinateListWidget.refresh()` against PySide6/Qt C++ object lifetime lifecycle deletions (`shiboken6.isValid`).
- Updated and verified docstring audit cache (`scripts/audit_docstrings.py --update`).
- Synchronized codebase index, test index, and module map.
- Full verification suite executed: `poetry run python run_qa.py` passed with 100% compliance across all 14 quality gates.

---

## III. QA (Quality Assurance)
<!--
To be filled out during testing and verification.
-->

### 1. Preflight Verification
- [x] `poetry run python run_qa.py --preflight` (Passed)

### 2. Full Verification Suite
- [x] `poetry run python run_qa.py` (All 14 checks passed in 141.29s)

```
========================================================================
  SUMMARY (141.29s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 373 agent steps
- **Phases (Tools & Turns):** Prep: 39 tools (5 user turns) | Impl: 319 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 27 calls (before first code edit) | Prep Orient: 39 calls
- **Total Tool Invocations:** 358
- **Top Tools:** `run_command`: 266 (74.3%), `read_file`: 46 (12.8%), `edit_file`: 21 (5.9%), `write_file`: 14 (3.9%), `manage_task`: 9 (2.5%)
- **Code Churn:** +1150 / -396 lines (Net: +754, Total: 1546 across 15 files)
- **Read-to-Write Ratio:** 1.40 | **AST-to-View Ratio:** 2.20 | **Targeted Inspection Ratio:** 2.20

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `coordinate_list_widget.py` (11 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/coordinate_list_widget.py`
  - `polygon_adapters.py` (7 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/polygon_adapters.py`
  - `patrol_adapter.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/patrol_adapter.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (11x on 'coordinate_list_widget.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'polygon_adapters.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'patrol_adapter.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (27 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (7 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (46 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Audited successfully in `docs/engineering/lessons_learned.md`.


## V. Post-Implementation & Archiving
- [x] Verification passes.
- [ ] Task archived via `finalize-task`.
