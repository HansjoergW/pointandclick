---
id: TASK-162
title: Scene Designer Phase 1 Fixes - Project Root, Scene Selector, Coordinate Parity, Right-Click Pan & Fit Zoom
type: task
status: under_review
task_type: FEATURE_IMPLEMENTATION
description: Enhance pacdesigner with project root management and scene discovery dropdown, resolve Y-axis inversion between Arcade and Qt canvas, add right-click canvas panning, and provide zoom-to-fit with aspect ratio preservation.
tags: [task, designer, pacdesigner, project-root, coordinates, pan, zoom, bugfix, feature]
conversation_id: "8dd5bfdc-debd-4141-a812-fad8fc621aa6"
references:
  requirement: docs/product/requirements/REQ-DSN1-scene-designer-phase1.md
  bug_report: null
  adr: docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md
---

# TASK-162: Scene Designer Phase 1 Fixes - Project Root, Scene Selector, Coordinate Parity, Right-Click Pan & Fit Zoom

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [REQ-DSN1-scene-designer-phase1.md](../../../product/requirements/REQ-DSN1-scene-designer-phase1.md)
  - ADR (Architecture Decision Record): [ADR-009-scene-editor-pyside6-architecture.md](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `8dd5bfdc-debd-4141-a812-fad8fc621aa6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-162-logs.zip](./TASK-162-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST refactoring or exact path refactoring without leaving orphaned imports or outdated paths.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Address essential usability and visual correctness gaps identified in `pacdesigner` Phase 1 MVP. Users will be able to set a game project root (`File -> Open Project...` or CLI `--project`), seamlessly switch between scenes via a main toolbar dropdown, interact with walkbox and hotspots aligned 1:1 with background artwork (eliminating upside-down Y-inversion), pan fluidly using the right mouse button, and instantly fit the full scene in the canvas while preserving aspect ratio.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Project Root Management & Asset Resolution (REQ-DSN1-002 AC-2, AC-3):**
  - Add `File -> Open Project...` allowing user to select a game root folder (e.g. `demo_game/`).
  - Store and manage `project_root` in `DocumentContext`.
  - Resolve relative scene asset paths (e.g. `assets/backgrounds/...`, `scenery.foreground_image`) against `project_root`.
  - CLI argument `--project` / `-p` configures project root on startup.
- [ ] **Scene Discovery & Dropdown Selector (REQ-DSN1-002 AC-4):**
  - Once project root is set, scan `<project_root>/assets/` (or default `assets/data/scenes/*.yaml`) for scene definitions.
  - Populate a dropdown combobox in the main toolbar listing available scenes.
  - Selecting an entry loads that scene immediately without opening a file dialog.
- [ ] **Coordinate Parity & Y-Axis Inversion Fix (REQ-DSN1-003 AC-2):**
  - Map between Point & Click engine coordinates (origin `(0, 0)` bottom-left, Y upwards) and Qt Canvas space (origin `(0, 0)` top-left, Y downwards).
  - Use scene background height $H$ for transformation: $y_{\text{qt}} = H - y_{\text{game}}$ and $y_{\text{game}} = H - y_{\text{qt}}$.
  - Ensure walkbox handles and hotspot polygons visually overlay the background correctly and serialize back cleanly to YAML without inverted data.
- [ ] **Right-Click Canvas Panning (REQ-DSN1-003 AC-3):**
  - Support panning the canvas viewport with the right mouse button (in addition to middle mouse button).
  - Prevent default context menu from suppressing or interfering with right-click panning.
- [ ] **Zoom to Fit (REQ-DSN1-003 AC-5):**
  - Add a "Zoom to Fit" (Full Zoom) button to the toolbar and `View` menu (shortcut `Ctrl+0` / `F`).
  - Scale scene to fit available viewport dimensions while preserving defined aspect ratio (letterbox/pillarbox margins as needed).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Changes & Target Files:**
  - `src/pacdesigner/state/document_context.py`:
    - Add `project_root: Path | None = None` property and `set_project_root(*, project_root: Path | str) -> None`.
    - Provide `resolve_asset_path(*, relative_path: str) -> Path` resolving against `project_root` (fallback to scene file parent).
    - Provide `discover_scenes() -> list[Path]` scanning `assets/data/scenes/` (or `assets/`) within `project_root`.
    - Add callback notifications for project root changes.
  - `src/pacdesigner/canvas/scene_graphics_scene.py`:
    - Incorporate coordinate transform helpers: `to_qt_coords(x, y)` and `to_game_coords(x, y)` based on current scene height.
    - Transform walkbox and hotspot coordinates when creating items and reverse transform when emitting change signals to `DocumentContext`.
    - Support loading and rendering `foreground_image` if present.
  - `src/pacdesigner/canvas/scene_canvas_view.py`:
    - Update `mousePressEvent`, `mouseMoveEvent`, `mouseReleaseEvent` to handle `Qt.MouseButton.RightButton` and `Qt.MouseButton.MiddleButton` uniformly.
    - Add `zoom_to_fit() -> None` utilizing `self.fitInView(self.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)`.
  - `src/pacdesigner/app/main_window.py`:
    - Add `action_open_project()` connecting to `QFileDialog.getExistingDirectory`.
    - Add toolbar `QComboBox` for scene selection populated via `discover_scenes()`.
    - Add `zoom_to_fit` action to toolbar and `View` menu.
    - Update CLI parsing in `pacdesigner/main.py` to support `--project` / `-p`.
- **Work Packages:**
  - **WP1: State & Project Root Management**
    - Source: `src/pacdesigner/state/document_context.py`, `src/pacdesigner/main.py`.
    - Tests: `tests/functional/unit/pacdesigner/state/test_document_context.py`.
  - **WP2: Canvas Navigation & Coordinate Mapping**
    - Source: `src/pacdesigner/canvas/scene_canvas_view.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`.
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`, `tests/functional/unit/pacdesigner/canvas/items/test_walkbox_item.py`, `test_hotspot_item.py`.
  - **WP3: Shell Integration (Menus, Toolbar Scene Selector & Fit Action)**
    - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/layout_manager.py`.
    - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py`.
  - **WP4: Full Quality Gate Verification**
    - Run `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] `src/pacdesigner/state/document_context.py`
- [ ] `src/pacdesigner/canvas/scene_canvas_view.py`
- [ ] `src/pacdesigner/canvas/scene_graphics_scene.py`
- [ ] `src/pacdesigner/app/main_window.py`
- [ ] `src/pacdesigner/main.py`

#### Test Code Changes
- [ ] `tests/functional/unit/pacdesigner/state/test_document_context.py`
- [ ] `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
- [ ] `tests/functional/unit/pacdesigner/app/test_main_window.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero modules in `src/pacframework/` import from `pacdesigner`.
- [ ] All source modules remain strictly $\le 400$ LOC (`CDE-PYT-018`).
- [ ] All test modules remain strictly $\le 400$ LOC (`CDE-TST-011`).

### 3. Test & Verification Output
```bash
# Will be recorded upon test completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-162-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Move task file to `archive/` upon successful QA gate.
