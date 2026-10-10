---
id: TASK-183
title: modularize-canvas-tool-architecture-and-interaction-modes
type: task
status: in_progress
task_type: REFACTORING
description: "Task TASK-183: Modularize canvas interactions into an explicit Tool / Interaction Mode architecture under pacdesigner/canvas/tools/ supporting point addition, deletion, and polygon creation."
tags: [task, refactoring, pacdesigner, canvas, tools, interaction-mode]
---

# TASK-183: Modularize Canvas Tool Architecture and Interaction Modes

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: [notes.txt: lines 28-29](file:///c:/ieu/projects/pointAndClick/notes.txt#L28-L29)
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b9c6be2-ca6f-42ea-a9ca-52cdee1e393e`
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
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-183-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
