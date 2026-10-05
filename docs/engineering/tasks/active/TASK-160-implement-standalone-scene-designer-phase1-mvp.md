---
id: TASK-160
title: Implement Standalone Scene Designer Phase 1 MVP (PySide6 Desktop Shell, Canvas & Direct Editing)
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Build the standalone PySide6-based Point & Click Scene Designer (pacdesigner) Phase 1 MVP featuring a 3-panel desktop layout, QGraphicsView canvas with interactive walkbox and hotspot vertex manipulation, synchronized property inspector, and schema-compliant YAML serialization.
tags: [task, designer, pacdesigner, scene-editor, pyside6, qgraphicsview, walkbox, hotspot, phase1-mvp]
conversation_id: "6213e35a-adf7-4b5b-9d16-fbcfe68f8c49"
references:
  requirement: docs/product/requirements/REQ-DSN1-scene-designer-phase1.md
  bug_report: null
  adr: docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md
---

# TASK-160: Implement Standalone Scene Designer Phase 1 MVP (PySide6 Desktop Shell, Canvas & Direct Editing)

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [REQ-DSN1-scene-designer-phase1.md](../../../product/requirements/REQ-DSN1-scene-designer-phase1.md)
  - ADR (Architecture Decision Record): [ADR-009-scene-editor-pyside6-architecture.md](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - PRD: [PRD: Standalone Visual Scene Editor](../../../product/prd/scene-editor.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
  - **Conversation ID (Preparation):** `6213e35a-adf7-4b5b-9d16-fbcfe68f8c49`
  - **Preparation Logs Archive:** [TASK-160-preparation-logs.zip](./TASK-160-preparation-logs.zip)
  - **Design & Thought Log:** [TASK-160-thoughts.md](../../../scratch/TASK-160-thoughts.md)
  - **Execution Logs Archive:** [TASK-160-logs.zip](./TASK-160-logs.zip) (Created during final task archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement the Phase 1 MVP of the standalone Point & Click Scene Designer (`pacdesigner`) using PySide6. The application runs as an independent desktop authoring tool with a 3-panel layout (Hierarchy Tree, Interactive `QGraphicsView` Canvas, and Property Inspector), allowing authors to load scenes, visually drag Walkbox vertices and Hotspot bounds, and save changes cleanly back to schema-compliant YAML (`[<x>, <y>]` flow coordinates).

### 2. Functional & Technical Acceptance Criteria
- [ ] **Package & Dependencies (REQ-DSN1-001):**
  - `src/pacdesigner/` top-level package initialized with clean internal layers (`app/`, `canvas/`, `hierarchy/`, `inspector/`, `state/`).
  - `pyside6` added to `pyproject.toml` under a dedicated `tools` dependency group, leaving runtime engine lightweight.
  - Console script `pac-designer = "pacdesigner.main:main"` registered in `pyproject.toml`.
  - Static AST compliance check enforces that no engine module in `src/pacframework/` imports from `pacdesigner`.
- [ ] **Desktop Shell & Layout (REQ-DSN1-002):**
  - `MainWindow` displays the three-panel layout (`SceneTreeView` left, `SceneCanvasView` center, `InspectorPanel` right) with Menus (`File`, `View`), Toolbar, and Status Bar.
  - Command-line option `--scene <path>` / `-s` loads and displays the specified scene immediately on startup.
  - Native `File -> Open` dialog enables loading any valid scene YAML/JSON.
  - Status bar displays mouse coordinates in Scene/World space, zoom level, and dirty indicator `(*)`.
- [ ] **Interactive 2D Canvas (REQ-DSN1-003):**
  - Scene background image rendered at coordinate `(0, 0)`.
  - Middle-mouse button pans the canvas; mouse wheel zooms centered on the cursor position without coordinate drifting.
- [ ] **Direct Walkbox Manipulation (REQ-DSN1-004):**
  - Walkbox polygon rendered over background with interactive vertex handles (`QGraphicsEllipseItem`).
  - Clicking and dragging a vertex handle repositions the vertex in real time and updates the document state.
- [ ] **Direct Hotspot Manipulation (REQ-DSN1-005):**
  - Hotspots rendered with distinct colored boundary lines and ID text labels.
  - Clicking a hotspot selects it; dragging moves its position, and boundary handles allow resizing.
- [ ] **Hierarchy Tree & Bi-Directional Selection (REQ-DSN1-006):**
  - Tree displays scene structure (Metadata, Scenery, Navigation/Walkbox, Hotspots).
  - Selecting an item in the tree highlights it on the canvas and loads it in the inspector; clicking an item on the canvas selects it in the tree.
- [ ] **Property Inspector (REQ-DSN1-007):**
  - Dynamically displays numeric spinners for Walkbox vertices and editable fields for Hotspot properties (ID, name, walk_to, cursor, actions).
  - Editing properties immediately updates the canvas item and document state.
- [ ] **Schema-Compliant YAML Persistence (REQ-DSN1-008):**
  - File saving outputs valid YAML validating against `data/schemas/scene.schema.json`.
  - Coordinate pairs strictly format as compact flow sequences `[<x>, <y>]`.
  - Saving clears the dirty flag `(*)`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Architecture:**
  - `src/pacdesigner/`
    - `main.py`: Entry point (`QApplication`, CLI parsing via `argparse`, stylesheet setup).
    - `app/main_window.py`: `QMainWindow` coordinating dockable/split layout, menus, toolbars, and global keyboard shortcuts.
    - `canvas/scene_canvas_view.py`: `QGraphicsView` providing custom coordinate transform, panning, and wheel zooming.
    - `canvas/scene_graphics_scene.py`: `QGraphicsScene` managing pixmap background and graphic items.
    - `canvas/items/walkbox_item.py`: Composite `QGraphicsItem` rendering walkbox polygon and child draggable vertex handles.
    - `canvas/items/hotspot_item.py`: Composite `QGraphicsItem` rendering hotspot bounds, label, and walk-to marker.
    - `hierarchy/scene_tree_model.py`: `QAbstractItemModel` representing scene hierarchy.
    - `hierarchy/scene_tree_view.py`: `QTreeView` with search/filter and selection binding.
    - `inspector/inspector_panel.py`: Property container displaying active entity forms.
    - `inspector/walkbox_inspector.py`: Form with coordinate list and vertex spinners.
    - `inspector/hotspot_inspector.py`: Form with ID, name, cursor combo, walk_to spinners.
    - `state/document_context.py`: Active scene document, selection state, and signal emitter.
    - `state/scene_io.py`: Robust loader and flow-format YAML dumper.
### 3. Architecture & Design Specification (The "Design-Freeze")
- **Efficiency & Architecture Lessons (from TASK-142 through TASK-159):**
  1. *Decomposed Test Modules Upfront:* Prevent monolithic test inspection loops (e.g. the 94x read loop on `test_editor.py` in TASK-158) by enforcing granular, dedicated test files ($\le 250$ LOC) per component.
  2. *Canonical Shared Test Fixtures:* Centralize headless offscreen `QApplication` (`qapp`), sample scene documents, and event simulation helpers in `tests/designer/conftest.py` to prevent ad-hoc mock trial-and-error.
  3. *Proactive Submodule Decomposition:* Keep `MainWindow`, items, and inspectors decoupled across dedicated modules ($\le 250$ LOC, strictly below 400 LOC ceiling per `CDE-PYT-018`).
  4. *DocumentContext Single Source of Truth:* Graphics items and widgets do not mutate raw dictionaries; they emit Qt signals to `DocumentContext`, which updates canonical models and broadcasts change events.
  5. *Skill- & Guideline-First Groundwork:* Create `pyside6-guide` skill with runtime inspector and `designer_architecture_guideline.md` with AST compliance test before writing implementation code.
- **Dependency & Build Configuration:**
  - In `pyproject.toml`:
    - Add `[tool.poetry.group.tools.dependencies]` with `pyside6 = "^6.8.0"` and `pytest-qt = "^4.4.0"`.
    - Add `{ include = "pacdesigner", from = "src" }` to `[tool.poetry.packages]`.
    - Add `pac-designer = "pacdesigner.main:main"` to `[project.scripts]`.
- **Target Files & Symbol Contracts (from `code_index.json` & `test_index.json`):**
  - *Module Size Pre-Flight Check:* All new modules start $\le 250$ LOC, strictly respecting the $\le 400$ LOC ceiling (`CDE-PYT-018` / `CDE-TST-011`).
  - *Work Packages:*
    - **WP0: Groundwork, Skill, Guidelines, Compliance & Shared Test Fixtures**
      - Configure `pyproject.toml` (`pyside6`, `pytest-qt`, `pacdesigner` package, `pac-designer` script).
      - Skill: `.agents/skills/pyside6-guide/` with CLI helper `scripts/inspect_pyside6.py`.
      - Guidelines: `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`.
      - Compliance: `tests/compliance/architecture/test_designer_layer_isolation.py`.
      - Shared Fixtures: `tests/designer/conftest.py` (headless offscreen `qapp`, synthetic scene YAMLs, signal helpers).
    - **WP1: Pure Document State & Scene IO (Decoupled from GUI)**
      - Source: `src/pacdesigner/state/document_context.py`, `src/pacdesigner/state/scene_io.py`.
      - Tests: `tests/designer/test_scene_io.py`, `tests/designer/test_document_context.py`.
    - **WP2: 2D Canvas & Interactive Graphical Items**
      - Source: `src/pacdesigner/canvas/scene_canvas_view.py`, `scene_graphics_scene.py`, `items/walkbox_item.py`, `items/hotspot_item.py`.
      - Tests: `tests/designer/test_walkbox_item.py`, `tests/designer/test_hotspot_item.py`, `tests/designer/test_canvas_view.py`.
    - **WP3: Hierarchy Tree & Property Inspector Panels**
      - Source: `src/pacdesigner/hierarchy/scene_tree_model.py`, `scene_tree_view.py`, `src/pacdesigner/inspector/inspector_panel.py`, `walkbox_inspector.py`, `hotspot_inspector.py`.
      - Tests: `tests/designer/test_scene_tree.py`, `tests/designer/test_inspector.py`.
    - **WP4: MainWindow Shell, CLI & Bi-Directional Wiring**
      - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/layout_manager.py`, `src/pacdesigner/main.py`.
      - Tests: `tests/designer/test_main_window.py`.
    - **WP5: Full Verification & QA Gate**
      - Verification: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Dependency & Packaging**
  - [MODIFY] `pyproject.toml`
- [x] **Component: Skills & Guidelines (WP0)**
  - [NEW] `.agents/skills/pyside6-guide/SKILL.md`
  - [NEW] `.agents/skills/pyside6-guide/scripts/inspect_pyside6.py`
  - [NEW] `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`
- [x] **Component: pacdesigner.state (WP1)**
  - [NEW] `src/pacdesigner/state/document_context.py`
  - [NEW] `src/pacdesigner/state/scene_io.py`
- [x] **Component: pacdesigner.canvas (WP2)**
  - [NEW] `src/pacdesigner/canvas/scene_canvas_view.py`
  - [NEW] `src/pacdesigner/canvas/scene_graphics_scene.py`
  - [NEW] `src/pacdesigner/canvas/items/walkbox_item.py`
  - [NEW] `src/pacdesigner/canvas/items/hotspot_item.py`
- [x] **Component: pacdesigner.hierarchy (WP3)**
  - [NEW] `src/pacdesigner/hierarchy/scene_tree_model.py`
  - [NEW] `src/pacdesigner/hierarchy/scene_tree_view.py`
- [x] **Component: pacdesigner.inspector (WP3)**
  - [NEW] `src/pacdesigner/inspector/inspector_panel.py`
  - [NEW] `src/pacdesigner/inspector/walkbox_inspector.py`
  - [NEW] `src/pacdesigner/inspector/hotspot_inspector.py`
- [x] **Component: pacdesigner.app & main (WP4)**
  - [NEW] `src/pacdesigner/app/main_window.py`
  - [NEW] `src/pacdesigner/app/layout_manager.py`
  - [NEW] `src/pacdesigner/main.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Shared Test Fixtures & Compliance (WP0)**
  - [NEW] `tests/designer/conftest.py`
  - [NEW] `tests/compliance/architecture/test_designer_layer_isolation.py`
- [x] **State & IO Tests (WP1)**
  - [NEW] `tests/designer/test_scene_io.py`
  - [NEW] `tests/designer/test_document_context.py`
- [x] **Canvas & Item Tests (WP2)**
  - [NEW] `tests/designer/test_walkbox_item.py`
  - [NEW] `tests/designer/test_hotspot_item.py`
  - [NEW] `tests/designer/test_canvas_view.py`
- [x] **Tree & Inspector Tests (WP3)**
  - [NEW] `tests/designer/test_scene_tree.py`
  - [NEW] `tests/designer/test_inspector.py`
- [x] **MainWindow & Integration Tests (WP4)**
  - [NEW] `tests/designer/test_main_window.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/designer/` (19 passed)
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/architecture/test_designer_layer_isolation.py` (Passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight` (Passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (All checks passed, 115.97s)

### 2. Compliance Check
- [x] Layer boundaries are respected (`pacframework` never imports `pacdesigner`).
- [x] Test coverage meets the framework's threshold requirements (>90% overall, 94% achieved, all modules $\ge 80\%$).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (115.97s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework) (602 passed, 94% coverage)
  [PASS]  Pytest Compliance (Framework) (77 passed)
  [PASS]  Pytest Repository Scripts (17 passed)
  [PASS]  Pytest Agent Skills (11 passed)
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

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-160-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
