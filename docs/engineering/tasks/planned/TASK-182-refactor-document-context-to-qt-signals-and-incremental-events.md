---
id: TASK-182
title: refactor-document-context-to-qt-signals-and-incremental-events
type: task
status: planned
task_type: REFACTORING
description: "Task TASK-182: Refactor DocumentContext to inherit from QObject with native Qt Signals and replace monolithic scene resets with granular incremental events."
tags: [task, refactoring, pacdesigner, pyside6, signals, event-driven]
---

# TASK-182: Refactor DocumentContext to Native Qt Signals and Incremental Events

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b9c6be2-ca6f-42ea-a9ca-52cdee1e393e`
  - **Design & Thought Log:** [TASK-182-thoughts.md](file:///c:/ieu/projects/pointAndClick/scratch/TASK-182-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-182-logs.zip](./TASK-182-logs.zip) (Created during archiving)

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
Modernize `DocumentContext` by replacing manual Python callback lists with native PySide6 `Signal`s and `QObject` inheritance. Differentiate coarse whole-scene resets (loading a new file) from fine-grained, incremental item updates (modifying a hotspot, changing walkbox vertices, toggling a layer) to avoid destructive tree collapses and heavy canvas rebuilds.

### 2. Functional & Technical Acceptance Criteria
- [ ] `DocumentContext` subclasses `QObject` and defines strongly-typed Qt `Signal`s:
  - `scene_loaded = Signal()` (triggered on open/new scene)
  - `scene_saved = Signal()`
  - `dirty_changed = Signal(bool)`
  - `selection_changed = Signal(str)` (or `object` for `None`)
  - `project_root_changed = Signal(object)`
  - `layer_visibility_changed = Signal(str, bool)`
  - `walkbox_changed = Signal()`
  - `hotspot_changed = Signal(str)`
- [ ] Manual callback subscription methods (`subscribe_scene_changed`, `subscribe_selection_changed`, etc.) are eliminated; views connect directly via standard Qt syntax `context.signal.connect(slot)`.
- [ ] `SceneTreeModel` updates fine-grained node data (or inserts/removes rows) without invoking full destructive `beginResetModel()` during individual coordinate adjustments.
- [ ] `SceneGraphicsScene` updates specific items on `walkbox_changed` and `hotspot_changed` rather than calling monolithic `rebuild_scene_items()`.
- [ ] Memory leaks and lambda capture issues in subscriber callbacks are eliminated.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **QObject Refactoring in `DocumentContext`:**
  - `class DocumentContext(QObject):` with proper `super().__init__()`.
  - Replace `self._on_*_callbacks: list[Callable]` with Qt `Signal` attributes at class level.
- **Granular Signals vs. Coarse Events:**
  - `load_scene()` emits `scene_loaded`.
  - `update_walkbox_vertices()` emits `walkbox_changed` and `dirty_changed(True)`.
  - `update_hotspot_polygon()` and `update_hotspot_properties()` emit `hotspot_changed(hotspot_id)` and `dirty_changed(True)`.
  - `set_selection()` emits `selection_changed(item_id)`.
  - `set_layer_visible()` emits `layer_visibility_changed(layer, visible)`.
- **Target Files & Work Packages:**
  - **WP1: DocumentContext Signal Migration**
    - Source: `src/pacdesigner/state/document_context.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_document_context.py`
  - **WP2: View & Model Connection Updates**
    - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`, `src/pacdesigner/hierarchy/scene_tree_model.py`, `src/pacdesigner/hierarchy/scene_tree_view.py`, `src/pacdesigner/inspector/inspector_panel.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`, `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
  - **WP3: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/document_context.py` | Source | 327 | -40 (net reduction) | Keep (Clean reduction by removing manual callback machinery) |
  | `src/pacdesigner/canvas/scene_graphics_scene.py` | Source | 181 | +10 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 238 | +20 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/app/main_window.py` | Source | 238 | -10 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 103 | +25 | Keep (<400 LOC ceiling) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: pacdesigner.state**
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
- [ ] **Component: pacdesigner.canvas**
  - [MODIFY] [scene_graphics_scene.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py)
- [ ] **Component: pacdesigner.hierarchy**
  - [MODIFY] [scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py)
  - [MODIFY] [scene_tree_view.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_view.py)
- [ ] **Component: pacdesigner.inspector**
  - [MODIFY] [inspector_panel.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py)
- [ ] **Component: pacdesigner.app**
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_document_context.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_document_context.py)
  - [MODIFY] [test_scene_canvas_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py)
  - [MODIFY] [test_scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py)
  - [MODIFY] [test_inspector_panel.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py)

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
- [ ] Zip the conversation log folder to `TASK-182-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
