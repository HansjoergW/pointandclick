---
id: TASK-183
title: modularize-canvas-tool-architecture-and-interaction-modes
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-183: Modularize canvas interactions into an explicit Tool / Interaction Mode architecture under pacdesigner/canvas/tools/ supporting point addition, deletion, and polygon creation."
tags: [task, refactoring, pacdesigner, canvas, tools, interaction-mode]
---

# TASK-183: Modularize Canvas Tool Architecture and Interaction Modes

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: [notes.txt: lines 28-29](file:///c:/ieu/projects/pointAndClick/notes.txt#L28-L29)
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `63744655-5da4-4ca2-b537-0aafe23791c7`
  - **Design & Thought Log:** [TASK-183-thoughts.md](file:///c:/ieu/projects/pointAndClick/scratch/TASK-183-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-183-logs.zip](./TASK-183-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple hardcoded mouse manipulation from individual QGraphicsItems by introducing a dedicated canvas Tool architecture (`src/pacdesigner/canvas/tools/`). This enables switching between interaction modes (Select/Translate Tool, Add Vertex Tool, and Create Hotspot Polygon Tool) addressing the note "keine Möglichkeit, neue Punkte hinzuzufügen".

### 2. Functional & Technical Acceptance Criteria
- [ ] An abstract tool protocol `CanvasTool` (or base class) defines lifecycle methods: `mouse_press`, `mouse_move`, `mouse_release`, `key_press`, `activate`, `deactivate` adhering to `CDE-QT6-006`.
- [ ] `SelectTool` handles standard item selection, vertex dragging, and middle/right mouse panning.
- [ ] `SelectTool` supports deleting the currently selected vertex handle when pressing `Delete` or `Backspace` (guarding against polygons with fewer than 3 vertices).
- [ ] `AddVertexTool` allows clicking an edge on a selected polygon (walkbox or hotspot) to insert a new vertex at the clicked position.
- [ ] `CreateHotspotTool` allows clicking points on the canvas to outline a new hotspot polygon, rendering a temporary preview line and finalizing on double-click or Enter.
- [ ] A tool mode switcher toolbar or keyboard shortcuts (`S` for select, `A` for add point, `H` for create hotspot) allows seamless toggling between active tools.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout:**
  Create package `src/pacdesigner/canvas/tools/`:
  - `base_tool.py`: `CanvasTool` protocol/base class with `activate(*, view, scene)`, `deactivate()`, and Qt event hooks.
  - `select_tool.py`: Selection, drag handles, vertex deletion (`Delete`/`Backspace`), middle/right viewport panning.
  - `vertex_tool.py`: Edge distance projection and vertex insertion via `DocumentContext`.
  - `hotspot_creation_tool.py`: Click-to-draw polygon workflow with preview overlay lines adhering to `CDE-QT6-006`.
  - `tool_manager.py`: Active tool coordinator attached to `SceneCanvasView`, managing current tool state and delegating view events.
- **Target Files & Work Packages:**
  - **WP1: Tool Infrastructure & Base Classes**
    - Source: `src/pacdesigner/canvas/tools/base_tool.py`, `src/pacdesigner/canvas/tools/tool_manager.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/tools/test_tool_manager.py`
  - **WP2: SelectTool, AddVertexTool & HotspotCreationTool Implementation**
    - Source: `src/pacdesigner/canvas/tools/select_tool.py`, `src/pacdesigner/canvas/tools/vertex_tool.py`, `src/pacdesigner/canvas/tools/hotspot_creation_tool.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/tools/test_tools.py`
  - **WP3: Viewport & Toolbar Integration**
    - Source: `src/pacdesigner/canvas/scene_canvas_view.py`, `src/pacdesigner/app/main_window.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
  - **WP4: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvas/tools/base_tool.py` | Source | 0 (New) | ~40 | Keep |
  | `src/pacdesigner/canvas/tools/select_tool.py` | Source | 0 (New) | ~120 | Keep |
  | `src/pacdesigner/canvas/tools/vertex_tool.py` | Source | 0 (New) | ~120 | Keep |
  | `src/pacdesigner/canvas/tools/hotspot_creation_tool.py` | Source | 0 (New) | ~110 | Keep |
  | `src/pacdesigner/canvas/tools/tool_manager.py` | Source | 0 (New) | ~70 | Keep |
  | `src/pacdesigner/canvas/scene_canvas_view.py` | Source | 104 | +30 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/canvas/tools/test_tool_manager.py` | Test | 0 (New) | ~70 | Keep |
  | `tests/functional/unit/pacdesigner/canvas/tools/test_tools.py` | Test | 0 (New) | ~150 | Keep |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | Test | 134 | +25 | Keep (<400 LOC ceiling) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (including `CDE-QT6-006` and `LL-IMP-007`).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacdesigner.canvas.tools**
  - [NEW] [base_tool.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/base_tool.py)
  - [NEW] [tool_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/tool_manager.py)
  - [NEW] [select_tool.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/select_tool.py)
  - [NEW] [vertex_tool.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/vertex_tool.py)
  - [NEW] [hotspot_creation_tool.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/hotspot_creation_tool.py)
- [x] **Component: pacdesigner.canvas**
  - [MODIFY] [scene_canvas_view.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_canvas_view.py)
- [x] **Component: pacdesigner.app**
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_tool_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/tools/test_tool_manager.py)
  - [NEW] [test_tools.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/tools/test_tools.py)
  - [MODIFY] [test_scene_canvas_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py)
  - [MODIFY] [test_main_window.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_main_window.py)

### 3. Execution Log / Notes
- WP1: Established `CanvasTool` base protocol and `ToolManager` coordinator with full lifecycle events and test suite.
- WP2: Implemented `SelectTool` (with vertex deletion on Delete/Backspace, viewport middle/right drag panning, item hit-testing), `AddVertexTool` (with edge distance projection and vertex insertion), and `HotspotCreationTool` (with temporary preview overlay lines and Enter/Escape handling).
- WP3: Bound `ToolManager` to `SceneCanvasView` and added Tool mode switcher actions (`S`, `A`, `H`) to menu and main toolbar in `MainWindow`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (91.22s elapsed)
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
- **User Turns / Agent Steps:** 6 user turns / 222 agent steps
- **Phases (Tools & Turns):** Prep: 37 tools (5 user turns) | Impl: 164 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 17 calls (before first code edit) | Prep Orient: 37 calls
- **Total Tool Invocations:** 201
- **Top Tools:** `view_file`: 70 (34.8%), `run_command`: 52 (25.9%), `replace_file_content`: 38 (18.9%), `schedule`: 18 (9.0%), `write_to_file`: 11 (5.5%)
- **Code Churn:** +1325 / -491 lines (Net: +834, Total: 1816 across 24 files)
- **Read-to-Write Ratio:** 2.10 | **AST-to-View Ratio:** 0.11 | **Targeted Inspection Ratio:** 0.11

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `scene_canvas_view.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_canvas_view.py`
  - `document_context.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py`
  - `scene_graphics_scene.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py`
  - `main_window.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py`
  - `walkbox_item.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py`
  - `vertex_tool.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/tools/vertex_tool.py`
  - `TASK-183-modularize-canvas-tool-architecture-and-interaction-modes.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-183-modularize-canvas-tool-architecture-and-interaction-modes.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (6x on 'scene_canvas_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'document_context.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'scene_graphics_scene.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'main_window.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'walkbox_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'vertex_tool.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'TASK-183-modularize-canvas-tool-architecture-and-interaction-modes.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (17 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (6 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (12 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (70 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Bi-Directional Unit Test Mirroring (`CDE-TST-001`) with Multi-Tool Packages:** When authoring new subpackages with multiple tools (`select_tool.py`, `vertex_tool.py`, `hotspot_creation_tool.py`), author matching 1:1 unit test files (`test_select_tool.py`, `test_vertex_tool.py`, etc.) upfront instead of bundling tests into a monolithic `test_tools.py` to prevent compliance re-work.
- **PySide6 Qt Methods in Keyword Whitelist:** Standard Qt QGraphicsView conversion methods such as `mapToScene()` and `itemAt()` accept positional arguments from native Qt APIs and must be registered in `pyproject.toml` under `[tool.compliance.keyword_only_calls]`.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-183-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
