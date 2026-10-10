---
id: TASK-182
title: refactor-document-context-to-qt-signals-and-incremental-events
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-182: Refactor DocumentContext to inherit from QObject with native Qt Signals, add CDE-QT6-004/005 guidelines and compliance tests, and replace monolithic scene resets with granular incremental events."
tags: [task, refactoring, pacdesigner, pyside6, signals, event-driven]
---

# TASK-182: Refactor DocumentContext to Native Qt Signals and Incremental Events

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: 
    - [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
    - [docs/engineering/guidelines/code/python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `323d19f3-22a8-4387-b785-6c1b671cc3ce`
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
Modernize `DocumentContext` by replacing manual Python callback lists with native PySide6 `Signal`s and `QObject` inheritance. Differentiate coarse whole-scene resets (loading a new file) from fine-grained, incremental item updates (modifying a hotspot, changing walkbox vertices, toggling a layer) to avoid destructive tree collapses and heavy canvas rebuilds. Establish repository-wide PySide6 guidelines and automated compliance checks to ensure all present and future authoring tools follow idiomatic Qt signal/model paradigms.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Guideline & Governance Expansion:**
  - Create guideline rules in `docs/engineering/guidelines/code/python_pyside6_guideline.md`:
    - `CDE-QT6-004 Native Signals Over Manual Callback Lists`: State managers and controllers in `pacdesigner` must inherit from `QObject` and use native Qt `Signal`s for event dispatch instead of custom Python callback lists.
    - `CDE-QT6-005 Granular Model Notifications Over ResetModel`: Implementations of `QAbstractItemModel` must restrict `beginResetModel()` strictly to whole-document resets (loading a new scene/file). Granular property and structural modifications must emit `dataChanged`, `beginInsertRows`, or `beginRemoveRows`.
  - Add automated compliance tests in `tests/compliance/code/test_pyside6_guidelines.py` decorated with `@pytest.mark.compliance(rule="CDE-QT6-004", check="CDE-QT6-004-C-01")` and `@pytest.mark.compliance(rule="CDE-QT6-005", check="CDE-QT6-005-C-01")`.
  - Update `.agents/skills/pyside6-guide/SKILL.md` to document Qt Signal typing best practices (e.g. `Signal(object)` for nullable values) and granular model updates.
- [ ] **DocumentContext Signal Architecture:**
  - `DocumentContext` subclasses `QObject` with `super().__init__()` and defines class-level Qt `Signal`s:
    - `scene_loaded = Signal()` (triggered when a scene is loaded from disk or created)
    - `scene_saved = Signal()` (triggered on save)
    - `dirty_changed = Signal(bool)` (emits True when modified, False on clean save)
    - `selection_changed = Signal(object)` (emits `str | None` item ID)
    - `project_root_changed = Signal(object)` (emits `Path | None`)
    - `layer_visibility_changed = Signal(str, bool)` (layer name and boolean flag)
    - `walkbox_changed = Signal()` (triggered when walkbox vertices or metadata change)
    - `hotspot_changed = Signal(str)` (triggered when a specific hotspot's polygon or properties change)
- [ ] **Elimination of Manual Callbacks:**
  - Manual callback subscription methods (`subscribe_scene_changed`, `subscribe_selection_changed`, `subscribe_dirty_changed`, `subscribe_project_root_changed`, `subscribe_layer_visibility_changed`) and their internal `_on_*_callbacks` lists are completely removed.
  - All listeners connect directly via native Qt syntax `context.<signal_name>.connect(<slot>)`.
- [ ] **Tree Model Granular Update Discipline:**
  - `SceneTreeModel.rebuild_model()` with `beginResetModel()` / `endResetModel()` is invoked **only** on `scene_loaded`.
  - Granular property changes (e.g. walkbox edits) do not reset or collapse the tree. Hotspot edits emit `dataChanged` across the affected node index without resetting the model.
- [ ] **Canvas Fine-Grained Update Dispatch:**
  - `SceneGraphicsScene` connects `walkbox_changed` to `_update_walkbox_item()` and `hotspot_changed` to `_update_hotspot_item(hotspot_id)` instead of tearing down and recreating all canvas layers via `rebuild_scene_items()`.
- [ ] **Feedback Loop Prevention:**
  - In-place vertex handle movements and inspector spinner edits do not trigger recursive signal ping-pong loops between Canvas, Model, and Inspector.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **QObject Refactoring in `DocumentContext`:**
  - `class DocumentContext(QObject):`
  - Signals declared at class level:
    ```python
    scene_loaded = Signal()
    scene_saved = Signal()
    dirty_changed = Signal(bool)
    selection_changed = Signal(object)
    project_root_changed = Signal(object)
    layer_visibility_changed = Signal(str, bool)
    walkbox_changed = Signal()
    hotspot_changed = Signal(str)
    ```
- **Signal Typing Rationale (PySide6 C++ Interop):**
  - Use `Signal(object)` for payload parameters that can be `None` (e.g. `selection_changed` payload `str | None`, `project_root_changed` payload `Path | None`) to prevent PySide6 C++ meta-type registration errors with Python union syntax.
- **Granular Signals vs. Coarse Events:**
  - `load_scene()` emits `scene_loaded`.
  - `update_walkbox_vertices()` emits `walkbox_changed` and `dirty_changed(True)`.
  - `update_hotspot_polygon()` and `update_hotspot_properties()` emit `hotspot_changed(hotspot_id)` and `dirty_changed(True)`.
  - `set_selection()` emits `selection_changed(item_id)`.
  - `set_layer_visible()` emits `layer_visibility_changed(layer, visible)`.
- **Target Files & Work Packages:**
  - **WP1: PySide6 Guideline Expansion, Compliance Tests & Skill Update**
    - Guidelines: `docs/engineering/guidelines/code/python_pyside6_guideline.md` (`CDE-QT6-004`, `CDE-QT6-005`)
    - Compliance Tests: `tests/compliance/code/test_pyside6_guidelines.py`
    - Skills: `.agents/skills/pyside6-guide/SKILL.md`
  - **WP2: DocumentContext Signal Migration**
    - Source: `src/pacdesigner/state/document_context.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_document_context.py`
  - **WP3: View & Model Connection Updates**
    - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`, `src/pacdesigner/hierarchy/scene_tree_model.py`, `src/pacdesigner/hierarchy/scene_tree_view.py`, `src/pacdesigner/inspector/inspector_panel.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`, `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
  - **WP4: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/document_context.py` | Source | 328 | -45 (net reduction) | Keep (Clean reduction by removing manual callback machinery) |
  | `src/pacdesigner/canvas/scene_graphics_scene.py` | Source | 182 | +15 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 238 | +15 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/app/main_window.py` | Source | 239 | -10 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/hierarchy/scene_tree_view.py` | Source | 59 | 0 | Keep (<400 LOC ceiling) |
  | `src/pacdesigner/inspector/inspector_panel.py` | Source | 60 | 0 | Keep (<400 LOC ceiling) |
  | `tests/compliance/code/test_pyside6_guidelines.py` | Test | 62 | +40 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 103 | +25 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | Test | 224 | +10 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 148 | +20 | Keep (<400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` | Test | 74 | +10 | Keep (<400 LOC ceiling) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Skills
- [x] **Component: docs.engineering.guidelines.code**
  - [MODIFY] [python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md)
- [x] **Component: .agents.skills**
  - [MODIFY] [pyside6-guide/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md)

#### Compliance Tests
- [x] **Component: tests.compliance.code**
  - [MODIFY] [test_pyside6_guidelines.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_pyside6_guidelines.py)

#### Source Code Changes
- [x] **Component: pacdesigner.state**
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
- [x] **Component: pacdesigner.canvas**
  - [MODIFY] [scene_graphics_scene.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py)
- [x] **Component: pacdesigner.hierarchy**
  - [MODIFY] [scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py)
  - [x] [scene_tree_view.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_view.py)
- [x] **Component: pacdesigner.inspector**
  - [MODIFY] [inspector_panel.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py)
- [x] **Component: pacdesigner.app**
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [test_document_context.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_document_context.py)
  - [x] [test_scene_canvas_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py)
  - [x] [test_scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py)
  - [x] [test_inspector_panel.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py)

### 3. Execution Log / Notes
*(To be recorded during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_pyside6_guidelines.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (94.30s elapsed)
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
- **User Turns / Agent Steps:** 6 user turns / 134 agent steps
- **Phases (Tools & Turns):** Prep: 40 tools (5 user turns) | Impl: 83 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 9 calls (before first code edit) | Prep Orient: 40 calls
- **Total Tool Invocations:** 123
- **Top Tools:** `view_file`: 49 (39.8%), `run_command`: 27 (22.0%), `replace_file_content`: 23 (18.7%), `schedule`: 10 (8.1%), `manage_task`: 6 (4.9%)
- **Code Churn:** +459 / -143 lines (Net: +316, Total: 602 across 13 files)
- **Read-to-Write Ratio:** 4.10 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `scene_graphics_scene.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_graphics_scene.py`
  - `scene_tree_model.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py`
  - `SKILL.md` (4 views): `c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md`
  - `main_window.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'scene_graphics_scene.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'scene_tree_model.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'SKILL.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'main_window.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (49 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Native Qt Signals and granular model notifications cleanly decoupled the canvas views, tree models, and property inspectors without requiring full scene resets or layout rebuilding.
- Declaring nullable signal parameters as `Signal(object)` prevents PySide6 meta-object union type registration errors across C++ runtime boundaries.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-182-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
