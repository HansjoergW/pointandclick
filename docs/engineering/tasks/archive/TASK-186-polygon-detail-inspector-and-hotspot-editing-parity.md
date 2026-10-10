---
id: TASK-186
title: polygon-detail-inspector-and-hotspot-editing-parity
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-186: polygon-detail-inspector-and-hotspot-editing-parity."
tags: [task, feature_implementation, pacdesigner, inspector, polygon, hotspot, walkbox, qundo, canvas]
---

# TASK-186: Polygon Detail Inspector Component & Multi-Vertex Editing Parity in pacdesigner

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [REQ-DSN4-SCENE-DESIGNER-PHASE4 (REQ-DSN4-001, REQ-DSN4-002, REQ-DSN4-003)](../../../product/requirements/REQ-DSN4-scene-designer-phase4.md)
  - Bug Report: [notes.txt](../../../../notes.txt)
  - ADR (Architecture Decision Record): [ADR-009: Standalone PySide6 Scene Editor Architecture](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Subsystem Specification: [Scene Designer Subsystem (pacdesigner)](../../../product/architecture/subsystems/scene_designer.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `672318cd-8a2f-4e9b-93ec-579c27039a3d`
  - **Design & Thought Log:** [TASK-186-thoughts.md](../../../scratch/TASK-186-thoughts.md)
  - **Execution Logs Archive:** [TASK-186-logs.zip](./TASK-186-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (`Room / Scene`, `Walkbox`, `Hotspot`, `Point`, `Dimension`).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Provide a universal, reusable `PolygonDetailWidget` in `pacdesigner.inspector` for granular polygon and waypoint inspection (applicable to Walkboxes, Hotspots, static blocker polygons, and waypoint paths). Resolve editor usability defects documented in `notes.txt`: integrate real-time bidirectional vertex selection/highlighting between Inspector and Canvas, implement two-tier immediate spinner dispatch with atomic undo, enable keyboard cursor nudging on selected vertices, and fix multi-vertex translation undo so all selected vertices revert atomically.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Universal Polygon Detail Component (`PolygonDetailWidget`):** A dedicated, reusable inspector widget displaying an ordered list/table of polygon vertices $(X, Y)$ with row selection, Add Point, Delete Point, and Move Up / Move Down reordering actions.
- [ ] **Hotspot Inspector Parity:** `HotspotInspector` integrates `PolygonDetailWidget` to edit hotspot polygon boundaries, matching `WalkboxInspector` capabilities.
- [ ] **Bi-Directional Vertex Selection & Highlighting:** Selecting a vertex row in `PolygonDetailWidget` highlights the corresponding handle on the canvas (e.g. distinct highlight color/size); selecting or clicking a vertex handle on the canvas selects and scrolls to the corresponding row in the inspector.
- [ ] **Two-Tier Spinner Real-Time Dispatch (`LL-IMP-009`):** Coordinate spinners in `PolygonDetailWidget` dispatch real-time canvas updates via `valueChanged` (allowing immediate interactive feedback when clicking up/down arrow buttons or typing) while deferring command creation to `editingFinished`, creating exactly one atomic `QUndoCommand`.
- [ ] **Keyboard Nudge for Vertices:** Arrow keys (Up, Down, Left, Right) nudge selected canvas vertex handle(s) by 1 unit (or 10 units with `Shift`), committing a reversible `QUndoCommand` on key release or sequence finish.
- [ ] **Atomic Multi-Vertex Move Undo:** When multiple vertices are selected and translated together on the canvas, `QUndoStack` records a composite/multi-vertex move command (`MoveMultipleVerticesCommand`) so that executing `undo()` restores all displaced vertices simultaneously.
- [ ] **Waypoint & Extensible Geometry Protocol:** Design `PolygonDetailWidget` around a generic coordinate list adapter interface (`PolygonAdapterProtocol`) so it can be adapted for movement paths (patrol waypoints, ellipse center/radii) in future tasks without duplicating inspector logic.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Universal Polygon Adapter Interface (`PolygonAdapterProtocol`):**
  - Defines contract: `get_vertices() -> list[tuple[float, float]]`, `set_vertex(*, index: int, coord: tuple[float, float]) -> None`, `insert_vertex(*, index: int, coord: tuple[float, float]) -> None`, `delete_vertex(*, index: int) -> None`, `reorder_vertex(*, from_index: int, to_index: int) -> None`, `min_vertices() -> int` (returns 3 for Walkbox/Hotspot closed polygons, 2 for waypoints).
  - Concrete adapters: `WalkboxPolygonAdapter` (adapting `context.scene.player.walkbox`) and `HotspotPolygonAdapter` (adapting `context.get_hotspot(hotspot_id).polygon`).
- **Reusable `PolygonDetailWidget` (`src/pacdesigner/inspector/polygon_detail_widget.py`):**
  - **Layout:** Uses a `QTableWidget` with 3 columns: `Index` (read-only label), `X` (`QDoubleSpinBox`), `Y` (`QDoubleSpinBox`).
  - **Toolbar Controls:** Includes button row: `Add Point` (inserts midpoint between selected vertex and its neighbor), `Delete Point` (disabled when vertex count <= min_vertices), `Move Up` (shifts index up), `Move Down` (shifts index down).
  - **Selection Model:** Supports single active row selection in the table, updating and scrolling to the active row when a vertex handle is clicked on canvas, and emitting `vertex_selected(int)` to highlight the corresponding canvas handle item.
  - **Two-Tier Dispatch:** Connects spinners' `valueChanged` to real-time visual canvas dispatch and `editingFinished` to pushing a single atomic `MoveVertexCommand`.
- **Commands & Multi-Vertex Translation (`src/pacdesigner/commands/vertex_commands.py`):**
  - Introduce `MoveMultipleVerticesCommand`:
    - Parameters: `context: DocumentContext`, `target_type: str`, `target_id: str | None`, `displacements: list[tuple[int, tuple[float, float], tuple[float, float]]]`.
    - Atomically updates all moved vertex indices on `redo()` and `undo()`, resolving the multi-select undo defect.
  - Introduce `ReorderVertexCommand`, `InsertVertexCommand`, and `DeleteVertexCommand` with full undo/redo support.
- **Canvas Interaction & Keyboard Nudging (`src/pacdesigner/canvas/tools/select_tool.py`):**
  - Implement `key_press` handler for arrow keys (`Qt.Key.Key_Left`, `Qt.Key.Key_Right`, `Qt.Key.Key_Up`, `Qt.Key.Key_Down`) when vertex handles are selected.
  - Arrow keys nudge by 1.0 unit (or 10.0 units with `Shift`).
  - Updates canvas positions immediately on key press; uses a 300ms debounce timer (or key release tracking) to commit exactly one atomic `MoveVertexCommand` or `MoveMultipleVerticesCommand` onto `QUndoStack`.
- **Target Files & Work Packages:**
  - **WP1: Universal Polygon Detail Component & Reversible Commands**
    - Source: `src/pacdesigner/inspector/polygon_detail_widget.py` (NEW), `src/pacdesigner/commands/vertex_commands.py` (MODIFY), `src/pacdesigner/inspector/walkbox_inspector.py` (MODIFY), `src/pacdesigner/inspector/hotspot_inspector.py` (MODIFY)
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py` (NEW), `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py` (MODIFY)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Bi-Directional Selection, Two-Tier Dispatch & Multi-Select Undo**
    - Source: `src/pacdesigner/canvas/items/walkbox_item.py` (MODIFY), `src/pacdesigner/canvas/items/hotspot_item.py` (MODIFY), `src/pacdesigner/canvas/scene_graphics_scene.py` (MODIFY), `src/pacdesigner/canvas/tools/select_tool.py` (MODIFY)
    - Tests: `tests/functional/unit/pacdesigner/canvas/items/test_walkbox_item.py` (MODIFY), `tests/functional/unit/pacdesigner/canvas/items/test_hotspot_item.py` (MODIFY), `tests/functional/unit/pacdesigner/canvas/tools/test_select_tool.py` (MODIFY)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP3: Full System Quality Gate & Verification**
    - Verification: Full test suite execution via `poetry run python run_qa.py` (compact mode), ensuring >90% coverage and zero linting/typing issues.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/inspector/polygon_detail_widget.py` | Source | 0 (NEW) | +180 | New focused submodule; keep <= 250 LOC |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 117 | -40 (delegates to widget) | Reduced LOC via delegation |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 121 | +30 (integrates widget) | Stays ~150 LOC (well below 400 ceiling) |
  | `src/pacdesigner/commands/vertex_commands.py` | Source | 160 | +70 | Stays ~230 LOC (below 400 ceiling) |
  | `src/pacdesigner/canvas/items/walkbox_item.py` | Source | 180 | +20 | Stays ~200 LOC (below 400 ceiling) |
  | `src/pacdesigner/canvas/items/hotspot_item.py` | Source | 199 | +20 | Stays ~220 LOC (below 400 ceiling) |
  | `src/pacdesigner/canvas/tools/select_tool.py` | Source | 141 | +40 | Stays ~180 LOC (below 400 ceiling) |
  | `src/pacdesigner/canvas/scene_graphics_scene.py` | Source | 289 | +20 | Approaches 310 LOC; delegate helpers cleanly to avoid bloat |
  | `tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py` | Test | 0 (NEW) | +120 | New dedicated test module |
  | `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py` | Test | 115 | +60 | Stays ~175 LOC |
  | `tests/functional/unit/pacdesigner/canvas/tools/test_select_tool.py` | Test | 70 | +50 | Stays ~120 LOC |
- **ADR Reference:** Adheres to [ADR-009: Standalone PySide6 Scene Editor Architecture](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacdesigner.inspector**
  - [NEW] [polygon_adapters.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/polygon_adapters.py) (PolygonAdapterProtocol, WalkboxPolygonAdapter, HotspotPolygonAdapter)
  - [NEW] [polygon_detail_widget.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/polygon_detail_widget.py)
  - [MODIFY] [walkbox_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/walkbox_inspector.py)
  - [MODIFY] [hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot_inspector.py)
- [x] **Component: pacdesigner.commands**
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py)
  - [MODIFY] [vertex_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/vertex_commands.py) (MoveMultipleVerticesCommand, InsertVertexCommand, DeleteVertexCommand, ReorderVertexCommand)
- [x] **Component: pacdesigner.canvas**
  - [MODIFY] [walkbox_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py)
  - [MODIFY] [hotspot_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py)
  - [MODIFY] [scene_graphics_scene.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py)
  - [MODIFY] [select_tool.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/select_tool.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_polygon_detail_widget.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_polygon_detail_widget.py)
  - [MODIFY] [test_vertex_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_vertex_commands.py)
  - [x] [MODIFY] [test_select_tool.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/tools/test_select_tool.py)

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented universal `PolygonDetailWidget` and `polygon_adapters.py` (`WalkboxPolygonAdapter`, `HotspotPolygonAdapter`). Extended `vertex_commands.py` with `MoveMultipleVerticesCommand`, `InsertVertexCommand`, `DeleteVertexCommand`, and `ReorderVertexCommand`. Refactored `WalkboxInspector` to embed `PolygonDetailWidget` and equipped `HotspotInspector` with full polygon editing capabilities. All WP1 unit tests pass cleanly, and `--preflight` static check passed with 0 errors.
- **WP2 Completed:** Implemented canvas & selection parity:
  - Enhanced `VertexHandleItem` with visual selection feedback (orange/red brush and white border when `ItemSelectedHasChanged`).
  - Added multi-vertex drag detection in `SceneGraphicsScene` (`_on_walkbox_vertex_committed` and `_on_hotspot_vertex_committed`) to dispatch a single atomic `MoveMultipleVerticesCommand` instead of individual commands.
  - Implemented arrow key nudging in `SelectTool` (1.0 unit per tap, 10.0 units with Shift) with coordinate space conversion, pushing `MoveMultipleVerticesCommand`.
  - Routed canvas Delete/Backspace key to `DeleteVertexCommand` respecting minimum 3 vertices topology guard.
  - Verified with 21 unit tests across `pacdesigner/canvas/` and 0 errors in `--preflight` static checks. All modules strictly <= 400 LOC.


---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (`pacframework` never imports `pacdesigner`).
- [x] Test coverage meets threshold requirements (90%+).
- [x] All source modules remain <= 400 lines (`CDE-PYT-018`) and test modules <= 400 lines (`CDE-TST-011`).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (85.30s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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
- **User Turns / Agent Steps:** 10 user turns / 362 agent steps
- **Phases (Tools & Turns):** Prep: 84 tools (3 user turns) | Impl: 255 tools (7 user turns)
- **Orientation Overhead:** Impl Orient: 34 calls (before first code edit) | Prep Orient: 84 calls
- **Total Tool Invocations:** 339
- **Top Tools:** `view_file`: 168 (49.6%), `run_command`: 104 (30.7%), `replace_file_content`: 41 (12.1%), `list_dir`: 11 (3.2%), `write_to_file`: 8 (2.4%)
- **Code Churn:** +1293 / -592 lines (Net: +701, Total: 1885 across 18 files)
- **Read-to-Write Ratio:** 4.00 | **AST-to-View Ratio:** 0.17 | **Targeted Inspection Ratio:** 0.17

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `vertex_commands.py` (25 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/commands/vertex_commands.py`
  - `walkbox_item.py` (20 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py`
  - `scene_graphics_scene.py` (11 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py`
  - `polygon_detail_widget.py` (10 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/polygon_detail_widget.py`
  - `hotspot_item.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py`
  - `polygon_adapters.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/polygon_adapters.py`
  - `select_tool.py` (8 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/select_tool.py`
  - `test_scene_canvas_view.py` (7 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
  - `walkbox_inspector.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/walkbox_inspector.py`
  - `TASK-186-polygon-detail-inspector-and-hotspot-editing-parity.md` (6 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-186-polygon-detail-inspector-and-hotspot-editing-parity.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Direct view_file calls on 'code_index.json' detected (1x). Use 'inspect_ast.py find <symbol>' instead of reading raw index JSON files.
- 💡 Frequent file inspection (25x on 'vertex_commands.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (20x on 'walkbox_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (11x on 'scene_graphics_scene.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (10x on 'polygon_detail_widget.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'hotspot_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'polygon_adapters.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'select_tool.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'test_scene_canvas_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'walkbox_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'TASK-186-polygon-detail-inspector-and-hotspot-editing-parity.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (34 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (21 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (10 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-186-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
