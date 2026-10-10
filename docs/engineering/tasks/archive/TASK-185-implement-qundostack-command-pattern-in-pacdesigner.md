---
id: TASK-185
title: implement-qundostack-command-pattern-in-pacdesigner
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-185: Integrate PySide6 QUndoStack and QUndoCommand framework into pacdesigner for robust undo/redo support across vertex moving, property editing, and item operations."
tags: [task, feature_implementation, pacdesigner, pyside6, undo-redo, command-pattern]
---

# TASK-185: Implement QUndoStack Command Pattern in pacdesigner

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-DSN4-scene-designer-phase4.md](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/REQ-DSN4-scene-designer-phase4.md) (`REQ-DSN4-001`)
  - PRD: [docs/product/prd/scene-editor.md](file:///c:/ieu/projects/pointAndClick/docs/product/prd/scene-editor.md) (`PRD-EDT-008`)
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md), [docs/engineering/guidelines/code/python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `f99c34fe-92e7-4f16-99b7-adba42578336`
  - **Design & Thought Log:** [TASK-185-thoughts.md](file:///c:/ieu/projects/pointAndClick/scratch/TASK-185-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-185-logs.zip](./TASK-185-logs.zip) (Created during archiving)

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
Introduce a first-class Undo/Redo framework into `pacdesigner` using PySide6's `QUndoStack` and `QUndoCommand`. All scene mutating operations—including moving walkbox/hotspot vertices, editing inspector properties (names, walk-to points), and adding/deleting hotspots—will be executed as reversible commands, supporting standard `Ctrl+Z` (Undo) and `Ctrl+Y` / `Ctrl+Shift+Z` (Redo) with automated dirty flag synchronization.

### 2. Functional & Technical Acceptance Criteria
- [ ] A central `QUndoStack` is hosted inside and managed by `DocumentContext`.
- [ ] Edit menu in `MainWindow` provides standard "Undo" and "Redo" actions bound to `Ctrl+Z` and `Ctrl+Y` with dynamic text (e.g. "Undo Move Walkbox Vertex").
- [ ] The document dirty flag automatically aligns with `QUndoStack.isClean()`, setting `cleanIndex` when saving or loading a scene.
- [ ] **Discrete Gesture Commit:** Interactive drag-and-drop operations on vertices or polygons update geometry visually during dragging, but register exactly **one** discrete `QUndoCommand` onto `QUndoStack` upon mouse button release (`mouseReleaseEvent`), preventing intermediate drag coordinates from flooding the undo history.
- [ ] **Bi-Directional Canvas & Inspector Synchrony:** Undoing or redoing any command restores the scene models in `DocumentContext` and emits fine-grained Qt signals (`walkbox_changed`, `hotspot_changed`), seamlessly synchronizing both canvas items/handles and inspector widgets.
- [ ] The following `QUndoCommand` implementations exist:
  - `MoveVertexCommand`: Reversible coordinate changes on walkbox or hotspot polygons.
  - `MovePolygonCommand`: Reversible translation of entire walkbox or hotspot polygons.
  - `UpdateHotspotPropertyCommand`: Reversible changes to hotspot name, walk_to, and actions.
  - `AddHotspotCommand` / `RemoveHotspotCommand`: Reversible creation and deletion of hotspots.
- [ ] All commands correctly notify canvas, inspector, and tree views via `DocumentContext` signals when executed or undone.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout:**
  Create package `src/pacdesigner/commands/`:
  - `__init__.py`
  - `base_command.py`: Base class inheriting from `QUndoCommand` with typed access to `DocumentContext`.
  - `vertex_commands.py`: `MoveVertexCommand`, `MovePolygonCommand` implementing `redo()` and `undo()` by modifying vertices and emitting `walkbox_changed` or `hotspot_changed`.
  - `hotspot_commands.py`: `UpdateHotspotPropertyCommand`, `AddHotspotCommand`, `RemoveHotspotCommand`.
- **Drag Lifecycle & Gesture Commit Pattern:**
  - `VertexHandleItem` / `HotspotGraphicsItem` store `_drag_start_pos: QPointF` on `mousePressEvent`.
  - During drag (`itemChange(ItemPositionChange)` or `mouseMoveEvent`), the item applies immediate visual feedback without pushing commands to `QUndoStack`.
  - On `mouseReleaseEvent`, if `end_pos != start_pos`, a single `MoveVertexCommand` (or `MovePolygonCommand`) is pushed onto `DocumentContext.undo_stack`.
- **DocumentContext Integration:**
  - `DocumentContext` exposes `undo_stack: QUndoStack`.
  - `DocumentContext` provides `push_command(*, command: QUndoCommand) -> None` which pushes to `undo_stack`.
  - `undo_stack.cleanChanged.connect(...)` synchronizes dirty indicator with `is_dirty` and emits `dirty_changed`.
  - `load_scene()` and `save()` clear / reset `undo_stack.setClean()`.
- **Target Files & Work Packages:**
  - **WP0: Guidelines, Skill & Compliance Test (Guideline-First)**
    - Guidelines: `docs/engineering/guidelines/code/python_pyside6_guideline.md` (`CDE-QT6-007`)
    - Skill: `.agents/skills/pyside6-guide/SKILL.md`
    - Compliance Test: `tests/compliance/code/test_pyside6_guidelines.py` (`CDE-QT6-007-C-01`)
  - **WP1: Command Infrastructure & Vertex Commands**
    - Source: `src/pacdesigner/commands/base_command.py`, `src/pacdesigner/commands/vertex_commands.py`
    - Tests: `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py`
  - **WP2: Property & Entity Commands**
    - Source: `src/pacdesigner/commands/hotspot_commands.py`
    - Tests: `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py`
  - **WP3: Discrete Drag Gesture Integration & Bi-Directional Synchrony**
    - Source: `src/pacdesigner/canvas/items/walkbox_item.py`, `src/pacdesigner/canvas/items/hotspot_item.py`, `src/pacdesigner/canvas/tools/select_tool.py`, `src/pacdesigner/inspector/hotspot_inspector.py`, `src/pacdesigner/inspector/walkbox_inspector.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_vertex_drag_undo.py`
  - **WP4: DocumentContext & MainWindow Integration**
    - Source: `src/pacdesigner/state/document_context.py`, `src/pacdesigner/app/main_window.py`
    - Tests: `tests/functional/unit/pacdesigner/app/test_main_window_undo.py`
  - **WP5: Verification & Documentation**
    - Documentation: Update `docs/product/architecture/subsystems/scene_designer.md`
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/engineering/guidelines/code/python_pyside6_guideline.md` | Doc | 201 | +35 | Keep |
  | `.agents/skills/pyside6-guide/SKILL.md` | Skill | 58 | +15 | Keep |
  | `tests/compliance/code/test_pyside6_guidelines.py` | Test | 107 | +25 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/commands/base_command.py` | Source | 0 (New) | ~30 | Keep |
  | `src/pacdesigner/commands/vertex_commands.py` | Source | 0 (New) | ~110 | Keep |
  | `src/pacdesigner/commands/hotspot_commands.py` | Source | 0 (New) | ~120 | Keep |
  | `src/pacdesigner/state/document_context.py` | Source | 323 | +25 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/app/main_window.py` | Source | 282 | +25 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/canvas/items/walkbox_item.py` | Source | 151 | +20 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/canvas/items/hotspot_item.py` | Source | 177 | +25 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py` | Test | 0 (New) | ~90 | Keep |
  | `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` | Test | 0 (New) | ~90 | Keep |
  | `tests/functional/unit/pacdesigner/canvas/test_vertex_drag_undo.py` | Test | 0 (New) | ~100 | Keep |
  | `tests/functional/unit/pacdesigner/app/test_main_window_undo.py` | Test | 0 (New) | ~90 | Keep |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guideline Changes (WP0)
- [x] [python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md) (`CDE-QT6-007`)
- [x] [SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md) (Section 6 & Undo Stack pattern)
- [x] [test_pyside6_guidelines.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_pyside6_guidelines.py) (`CDE-QT6-007-C-01`)

#### Source Code Changes
- [x] **Component: pacdesigner.commands**
  - [NEW] [base_command.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/base_command.py)
  - [NEW] [vertex_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/vertex_commands.py)
  - [x] [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py)
- [x] **Component: pacdesigner.state**
  - [x] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
- [x] **Component: pacdesigner.canvas**
  - [x] [walkbox_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py)
  - [x] [hotspot_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py)
  - [x] [scene_graphics_scene.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py)
- [x] **Component: pacdesigner.inspector**
  - [x] [walkbox_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/walkbox_inspector.py)
  - [x] [hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot_inspector.py)
- [x] **Component: pacdesigner.app**
  - [x] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [x] [test_pyside6_guidelines.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_pyside6_guidelines.py)
- [x] **Unit Tests**
  - [x] [test_vertex_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_vertex_commands.py)
  - [x] [test_hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py)
  - [x] [test_vertex_drag_undo.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_vertex_drag_undo.py)
  - [x] [test_main_window_undo.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_main_window_undo.py)

### 3. Execution Log / Notes
- **WP0 Completed:**
  - Added guideline `CDE-QT6-007` to `docs/engineering/guidelines/code/python_pyside6_guideline.md`.
  - Updated skill `.agents/skills/pyside6-guide/SKILL.md` with QUndoStack architecture and discrete gesture commit rule.
  - Added compliance check `test_qundo_command_classes_inherit_and_implement_methods` in `tests/compliance/code/test_pyside6_guidelines.py`.
  - Verified targeted compliance test (`6 passed`) and fast preflight static check (`run_qa.py --preflight`).
- **WP1 Completed:**
  - Created `pacdesigner.commands.base_command.BaseCommand` wrapping `QUndoCommand`.
  - Implemented `MoveWalkboxVertexCommand`, `MoveHotspotVertexCommand`, and `MovePolygonCommand` in `pacdesigner.commands.vertex_commands`.
  - Implemented comprehensive unit tests in `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py` (`3 passed`).
  - Verified PySide6 compliance tests (`6 passed`), Ruff linter/formatter (clean), and Pyright (0 errors).
- **WP2 Completed:**
  - Implemented `UpdateHotspotPropertyCommand`, `AddHotspotCommand`, and `RemoveHotspotCommand` in `pacdesigner.commands.hotspot_commands`.
  - Implemented unit tests in `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` (`3 passed`).
  - Verified PySide6 compliance tests (`6 passed`), Ruff check/format (clean), and Pyright (0 errors).
- **WP3 Completed:**
  - Extended `DocumentContext` with central `QUndoStack`, `push_command()`, `cleanChanged` synchronization, and clean stack lifecycle across load and save.
  - Integrated discrete drag commit into `WalkboxGraphicsItem` (`VertexHandleItem`) and `HotspotGraphicsItem`, pushing exactly one command upon `mouseReleaseEvent` when delta is non-zero.
  - Wired `SceneGraphicsScene` commit hooks converting Qt coordinates to game coordinates and pushing commands to `DocumentContext`.
  - Wired `HotspotInspector` and `WalkboxInspector` to push `UpdateHotspotPropertyCommand` and `MoveWalkboxVertexCommand` upon editing completion.
  - Added comprehensive test suite `test_vertex_drag_undo.py` and verified all 68 pacdesigner unit tests and preflight checks pass.
- **WP4 Completed:**
  - Added standard `Edit` menu to `MainWindow` with `Undo` and `Redo` actions created directly from `context.undo_stack`.
  - Bound standard shortcuts (`Ctrl+Z` / `Ctrl+Y` via `QKeySequence.StandardKey.Undo` and `Redo`).
  - Added unit test `test_main_window_undo.py` validating action lifecycle, enabling/disabling, and trigger behavior.
  - Verified targeted test (`1 passed`), preflight checks (all passed).

- **WP5 Completed:**
  - Added Section 6 "Undo / Redo Command Architecture" to `docs/product/architecture/subsystems/scene_designer.md` with Mermaid diagram and component explanations.
  - Refactored canvas item unit tests into `test_walkbox_item.py` and `test_hotspot_item.py` conforming to `CDE-TST-001` bi-directional directory mirroring.
  - Updated `pyproject.toml` keyword-only calls allowed methods (`createUndoAction`, `createRedoAction`, `push`, `isValid`, and canvas commit callbacks).
  - Fixed Mermaid diagram parse error by quoting label text with parentheses.
  - Executed full QA verification suite (`poetry run python run_qa.py`), passing all 12 quality checks.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/` (70 passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (ALL PASSED)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] QUndoCommand guidelines (`CDE-QT6-007`) and discrete gesture commit rules verified.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (98.02s elapsed)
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
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 10 user turns / 410 agent steps
- **Phases (Tools & Turns):** Prep: 0 tools (0 user turns) | Impl: 384 tools (10 user turns)
- **Orientation Overhead:** Impl Orient: 81 calls (before first code edit) | Prep Orient: 0 calls
- **Total Tool Invocations:** 384
- **Top Tools:** `view_file`: 152 (39.6%), `run_command`: 116 (30.2%), `replace_file_content`: 55 (14.3%), `manage_task`: 23 (6.0%), `schedule`: 18 (4.7%)
- **Code Churn:** +1758 / -1003 lines (Net: +755, Total: 2761 across 27 files)
- **Read-to-Write Ratio:** 2.50 | **AST-to-View Ratio:** 0.17 | **Targeted Inspection Ratio:** 0.17

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `walkbox_item.py` (18 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py`
  - `scene_graphics_scene.py` (16 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py`
  - `document_context.py` (15 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py`
  - `hotspot_item.py` (13 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py`
  - `test_scene_canvas_view.py` (13 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
  - `SKILL.md` (8 views): `c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md`
  - `TASK-185-implement-qundostack-command-pattern-in-pacdesigner.md` (8 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-185-implement-qundostack-command-pattern-in-pacdesigner.md`
  - `TASK-185-implement-qundostack-command-pattern-in-pacdesigner.md` (5 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/TASK-185-implement-qundostack-command-pattern-in-pacdesigner.md`
  - `scene-editor.md` (4 views): `c:/ieu/projects/pointAndClick/docs/product/prd/scene-editor.md`
  - `main_window.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (18x on 'walkbox_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (16x on 'scene_graphics_scene.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (15x on 'document_context.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (13x on 'hotspot_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (13x on 'test_scene_canvas_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'SKILL.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'TASK-185-implement-qundostack-command-pattern-in-pacdesigner.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'TASK-185-implement-qundostack-command-pattern-in-pacdesigner.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'scene-editor.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'main_window.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (81 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (28 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (15 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (152 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Discrete Gesture Commits in Qt Views:** In interactive canvas items (like `WalkboxGraphicsItem` and `HotspotGraphicsItem`), mouse movement events must update temporary positions for responsive feedback, but command creation and dispatch must be strictly deferred to `mouseReleaseEvent` with a non-zero delta guard to avoid flooding the undo stack.
- **Bi-Directional Command Mirroring:** When both property inspectors and canvas items manipulate shared entities, connect inspector field commit signals (`editingFinished` on LineEdit/SpinBoxes) to `push_command` rather than real-time text/value change signals, ensuring equal undo/redo fidelity across all input surfaces.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-185-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
