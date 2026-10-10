---
id: TASK-185
title: implement-qundostack-command-pattern-in-pacdesigner
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-185: Integrate PySide6 QUndoStack and QUndoCommand framework into pacdesigner for robust undo/redo support across vertex moving, property editing, and item operations."
tags: [task, feature_implementation, pacdesigner, pyside6, undo-redo, command-pattern]
---

# TASK-185: Implement QUndoStack Command Pattern in pacdesigner

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b9c6be2-ca6f-42ea-a9ca-52cdee1e393e`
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
- [ ] A central `QUndoStack` is hosted inside or managed by `DocumentContext`.
- [ ] Edit menu in `MainWindow` provides standard "Undo" and "Redo" actions bound to `Ctrl+Z` and `Ctrl+Y` with dynamic text (e.g. "Undo Move Walkbox Vertex").
- [ ] The document dirty flag automatically aligns with `QUndoStack.isClean()`, setting `cleanIndex` when saving or loading a scene.
- [ ] The following `QUndoCommand` implementations exist:
  - `MoveVertexCommand`: Reversible coordinate changes on walkbox or hotspot polygons (with command merging during active drag gestures).
  - `UpdateHotspotPropertyCommand`: Reversible changes to hotspot name, walk_to, and actions.
  - `AddHotspotCommand` / `RemoveHotspotCommand`: Reversible creation and deletion of hotspots.
- [ ] All commands correctly notify canvas, inspector, and tree views via `DocumentContext` signals when executed or undone.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout:**
  Create package `src/pacdesigner/commands/`:
  - `__init__.py`
  - `base_command.py`: Convenience base class wrapping `QUndoCommand`.
  - `vertex_commands.py`: `MoveVertexCommand`, `MovePolygonCommand` with `id()` and `mergeWith()` for smooth drag operations.
  - `hotspot_commands.py`: `UpdateHotspotPropertyCommand`, `AddHotspotCommand`, `RemoveHotspotCommand`.
- **DocumentContext Integration:**
  - `DocumentContext` exposes `undo_stack: QUndoStack`.
  - Calling mutation helpers pushes commands onto `undo_stack.push(cmd)`.
  - `undo_stack.cleanChanged.connect(...)` synchronizes dirty indicator.
- **Target Files & Work Packages:**
  - **WP1: Command Infrastructure & Vertex Commands**
    - Source: `src/pacdesigner/commands/base_command.py`, `src/pacdesigner/commands/vertex_commands.py`
    - Tests: `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py`
  - **WP2: Property & Entity Commands**
    - Source: `src/pacdesigner/commands/hotspot_commands.py`
    - Tests: `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py`
  - **WP3: DocumentContext & MainWindow Integration**
    - Source: `src/pacdesigner/state/document_context.py`, `src/pacdesigner/app/main_window.py`
    - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py`
  - **WP4: Verification & Documentation**
    - Documentation: Update `docs/product/architecture/subsystems/scene_designer.md`
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/commands/base_command.py` | Source | 0 (New) | ~30 | Keep |
  | `src/pacdesigner/commands/vertex_commands.py` | Source | 0 (New) | ~110 | Keep |
  | `src/pacdesigner/commands/hotspot_commands.py` | Source | 0 (New) | ~120 | Keep |
  | `src/pacdesigner/state/document_context.py` | Source | 327 | +35 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/app/main_window.py` | Source | 238 | +25 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py` | Test | 0 (New) | ~90 | Keep |
  | `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` | Test | 0 (New) | ~90 | Keep |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: pacdesigner.commands**
  - [NEW] [base_command.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/base_command.py)
  - [NEW] [vertex_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/vertex_commands.py)
  - [NEW] [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py)
- [ ] **Component: pacdesigner.state**
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
- [ ] **Component: pacdesigner.app**
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] [test_vertex_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_vertex_commands.py)
  - [NEW] [test_hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py)

### 3. Execution Log / Notes
*(To be recorded during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task completion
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
- [ ] Zip the conversation log folder to `TASK-185-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
