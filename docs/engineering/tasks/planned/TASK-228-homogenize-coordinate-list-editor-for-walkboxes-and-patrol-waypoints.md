---
id: TASK-228
title: homogenize-coordinate-list-editor-for-walkboxes-and-patrol-waypoints
type: task
status: planned
task_type: REFACTORING
description: "Task TASK-228: Homogenize coordinate list editor component for walkbox vertices, hotspot polygons, and patrol waypoints with inline reordering controls."
tags: [task, refactoring, designer, inspector, walkbox, patrol, waypoints, ui_components]
---

# TASK-228: Homogenize Coordinate List Editor for Walkboxes and Patrol Waypoints

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md)
  - Bug Report: User UI consistency request regarding Walkbox polygon table vs. Patrol Waypoint editor rows
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [python_guideline.md](../../guidelines/code/python_guideline.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `e6307b00-92fb-4027-80c7-26d63e8003c5`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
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
Currently, Walkbox/Hotspot polygons use a QTableWidget inside `PolygonDetailWidget` with separate bottom action buttons (`Add Point`, `Delete Point`, `Up`, `Down`), while `PatrolMovementSection` uses a custom dynamic row layout (label, X spinner, Y spinner, Delete button `✕`) without reordering capabilities.
The goal is to replace this disparity with a unified, reusable `CoordinateListWidget` (or modernized `PolygonDetailWidget`) adopting the clean row-based layout from the Patrol Waypoints view, augmented with inline row controls (`▲` Move Up, `▼` Move Down, and `✕` Delete) where button availability automatically adapts to position (e.g. `▲` disabled on first item, `▼` disabled on last item, `✕` disabled when minimum vertex count reached), plus a standardized bottom `+ Add Point` / `+ Add Waypoint` button.

### 2. Functional & Technical Acceptance Criteria
- [ ] A reusable coordinate list editing widget exists in `src/pacdesigner/inspector/` that supports both closed polygons (Walkbox, Hotspot) and open waypoint sequences (Patrol Waypoints).
- [ ] Each row presents: coordinate index label (e.g. `#0` / `WP 1:`), X coordinate spinbox, Y coordinate spinbox, `▲` Up button, `▼` Down button, and `✕` Delete button.
- [ ] The `▲` button is disabled for the first element (`index == 0`).
- [ ] The `▼` button is disabled for the last element (`index == count - 1`).
- [ ] The `✕` Delete button is disabled when the current vertex count equals or falls below the adapter's `min_vertices` requirement (e.g. min 3 for Walkbox/Hotspot polygons, min 2 for Patrol waypoints).
- [ ] Clicking `▲` or `▼` swaps coordinates atomically via the underlying command architecture (`QUndoCommand`), enabling full Undo/Redo.
- [ ] Clicking `+ Add Point` / `+ Add Waypoint` appends a new vertex with intelligent default offset and emits appropriate commands.
- [ ] Walkbox inspector (`WalkboxInspector`), Hotspot inspector (`HotspotInspector`), and Patrol movement section (`PatrolMovementSection`) all share and reuse this unified component.
- [ ] All existing tests and new unit tests for the unified component pass with full coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Architecture:**
  - Create/Refactor the coordinate list editor into `src/pacdesigner/inspector/coordinate_list_widget.py` (or modernize `polygon_detail_widget.py` to `coordinate_list_widget.py` and implement an adapter for Patrol waypoints conforming to `PolygonAdapterProtocol` or a generic `CoordinateListAdapterProtocol`).
  - Introduce `PatrolWaypointsAdapter` in `src/pacdesigner/inspector/polygon_adapters.py` (or dedicated adapter module) conforming to the coordinate list protocol, delegating `create_reorder_command`, `create_insert_command`, `create_delete_command`, and `create_move_command` to `ModifyPatrolWaypointsCommand`.
- **Interface & API Changes:**
  - Unified `CoordinateListWidget(adapter, label_prefix="Point", parent=None)` (e.g., `label_prefix="WP"` for patrol, `"#"` for walkbox/hotspot).
- **Target Files & Work Packages:**
  - **WP1: Unified Coordinate List Component & Adapters**
    - Source: `src/pacdesigner/inspector/coordinate_list_widget.py`, `src/pacdesigner/inspector/polygon_adapters.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Inspector Integration (Walkbox, Hotspot, Patrol Section)**
    - Source: `src/pacdesigner/inspector/walkbox_inspector.py`, `src/pacdesigner/inspector/hotspot_inspector.py`, `src/pacdesigner/inspector/movement/patrol_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`, `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_section.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Full Quality Gate & Cleanup**
    - Deprecate/remove obsolete table-based widgets cleanly.
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate)

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/inspector/coordinate_list_widget.py` | Source (New/Refactored) | 0 | +180 | Keep (<200 LOC) |
  | `src/pacdesigner/inspector/polygon_adapters.py` | Source | 275 | +60 | Watch LOC (keep <= 340 LOC, split if needed) |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 194 | -80 (delegates to widget) | Keep (<140 LOC) |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 61 | +10 | Keep (<80 LOC) |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 139 | +10 | Keep (<160 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` | Test (New) | 0 | +160 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_section.py` | Test (New) | 0 | +120 | Keep (<200 LOC) |

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### Step 1: Initialize Task & Branch
- Status: Planned draft created.

---

## III. QA (Quality Assurance)
<!--
To be filled out during testing and verification.
-->

### 1. Preflight Verification
- [ ] `poetry run python run_qa.py --preflight`

### 2. Full Verification Suite
- [ ] `poetry run python run_qa.py`

---

## IV. Retrospective & Efficiency Analysis
<!--
Mandatory retrospective section for completed tasks.
-->
- To be filled out upon task completion.

---

## V. Post-Implementation & Archiving
- [ ] Verification passes.
- [ ] Task archived via `finalize-task`.

