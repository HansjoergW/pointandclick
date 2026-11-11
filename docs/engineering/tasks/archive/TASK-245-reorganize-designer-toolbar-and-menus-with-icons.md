---
id: TASK-245
title: reorganize-designer-toolbar-and-menus-with-icons
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Reorganize pacdesigner menu hierarchy and main toolbar into 5 structured functional zones with dedicated vector icons, Undo/Redo access, and strict ordering compliance per DSN-SHELL."
tags: [task, feature_implementation, designer, toolbar, menu, icons, dsn_shell]
---

# TASK-245: Reorganize Scene Designer Toolbar and Menus with Icons

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-002`, `F-DSN-SHELL-003`, `Ref: Menu Hierarchy Specification`, `Ref: Toolbar Icon Specification`)
  - Proposal Document: [docs/product/design/designer_toolbar_menu_proposal.md](../../../product/design/designer_toolbar_menu_proposal.md)
  - SpecSession Archive: [docs/engineering/specs/archive/SPEC-SESSION-013-designer-menu-toolbar-and-icon-organization.md](../../specs/archive/SPEC-SESSION-013-designer-menu-toolbar-and-icon-organization.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (applies implicitly)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `9ab9375a-5a4a-42ee-91f0-30a63e5a26ea`
  - **Implementation Conversation ID:** `9ab9375a-5a4a-42ee-91f0-30a63e5a26ea`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-245-preparation-logs.zip](./TASK-245-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-245-logs.zip](./TASK-245-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-245-retro-logs.zip](./TASK-245-retro-logs.zip) (Optional)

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
Reorganize `pacdesigner`'s menu bar and main toolbar into a standardized desktop structure with dedicated SVG vector icons, `QStyle` fallbacks, and tooltip shortcuts. The menu bar enforces the 6-menu hierarchy (`File`, `Edit`, `View`, `Tools`, `Run`, `Help`), and the main toolbar is structured into 5 strict functional zones (`Project`, `History`, `Scene`, `View/Panes`, `Preview`) while omitting geometry editing tools in accordance with `DSN-SHELL.md`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Menu Bar Hierarchy (`F-DSN-SHELL-002-C-003`):** The application menu bar strictly contains the 6 top-level menus in order: `File`, `Edit`, `View`, `Tools`, `Run`, and `Help`, with separators structured per `Ref: Menu Hierarchy Specification`.
- [x] **Help Menu:** A new `Help` menu is created providing actions for `Documentation` (F1), `Keyboard Shortcuts`, and `About pacdesigner`.
- [x] **Toolbar 5-Zone Order (`F-DSN-SHELL-003-C-007`):** The toolbar displays actions organized in strict sequence:
  - Zone 1: `Open Project`, `Save Scene`
  - Zone 2: `Undo`, `Redo`
  - Zone 3: `Scene:` label and scene combobox
  - Zone 4: `Zoom to Fit`, `Game Pane`, `Guide Pane`, `Edit Pane`
  - Zone 5: `Run Preview`, `Stop Preview`, `Preview Settings`
- [x] **No Geometry Editing in Toolbar (`F-DSN-SHELL-003-C-005`):** `Select / Move`, `Add Vertex`, and `Create Hotspot` actions are completely omitted from the main toolbar (remain available in `Tools` menu and canvas shortcuts).
- [x] **Toolbar Undo / Redo Synchronization (`F-DSN-SHELL-003-C-008`):** `Undo` and `Redo` actions are present on the toolbar and automatically synchronize their enabled/disabled state with the application `QUndoStack`.
- [x] **Vector Icons & Fallbacks (`F-DSN-SHELL-003-C-006`):** Toolbar actions render icons using an `IconProvider` helper with `QStyle.StandardPixmap` fallback and informative tooltips including keyboard shortcuts.
- [x] **Drift Alignment:** Update test markers in `tests/functional/unit/pacdesigner/app/test_main_window.py` matching new hashes `3a5b4` (`F-DSN-SHELL-001`), `d6af3` (`F-DSN-SHELL-002`), and `e740c` (`F-DSN-SHELL-003`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Component Architecture & Responsibilities
1. **`IconProvider` (`src/pacdesigner/app/icon_provider.py`):**
   - New utility class:
     ```python
     class IconProvider:
         @classmethod
         def get_icon(
             cls,
             *,
             name: str,
             fallback: QStyle.StandardPixmap | None = None,
         ) -> QIcon:
     ```
   - Searches `src/pacdesigner/assets/icons/<name>.svg`. If found, loads into `QIcon`.
   - If not found or if Qt cannot load SVG, falls back to `QApplication.style().standardIcon(fallback)`.
   - Ensures standalone execution and testing even in environments without SVG plugins.

2. **SVG Icon Assets (`src/pacdesigner/assets/icons/`):**
   - Minimalist, crisp monochrome vector SVGs (viewBox 0 0 24 24, stroke/fill styling):
     - `folder-open.svg` (Open Project)
     - `save.svg` (Save Scene)
     - `undo.svg` (Undo)
     - `redo.svg` (Redo)
     - `maximize.svg` (Zoom to Fit)
     - `gamepad.svg` (Game Pane toggle)
     - `ruler.svg` (Guide Pane toggle)
     - `layers.svg` (Edit Pane toggle)
     - `play.svg` (Run Preview)
     - `square.svg` (Stop Preview)
     - `settings.svg` (Preview Settings)

3. **Menu Restructuring (`MainWindow._setup_menus` in `src/pacdesigner/app/main_window.py`):**
   - Strictly create 6 top-level menus in order:
     1. `File`: `Open Project...`, sep, `Open Scene...`, `Save Scene`, `Save Scene As...`, sep, `Exit`.
     2. `Edit`: `Undo`, `Redo`, sep, `Delete`.
     3. `View`: `Zoom to Fit`, `Zoom In`, `Zoom Out`, `Reset Zoom (100%)`, sep, `Panes >` submenu (`Game Pane`, `Guide Pane`, `Edit Pane`), sep, `Reset Window Layout`.
     4. `Tools`: `Select / Move`, `Add Vertex`, `Create Hotspot`.
     5. `Run`: delegated via `_preview_coordinator.attach_to_menu_and_toolbar(run_menu=run_menu, toolbar=toolbar)`.
     6. `Help`: new menu with `Documentation` (shortcut F1), `Keyboard Shortcuts`, sep, `About pacdesigner` (dialog showing version & engine info).

4. **Toolbar Restructuring (`MainWindow._setup_toolbar` in `src/pacdesigner/app/main_window.py`):**
   - Decomposed into 4 helper methods + coordinator:
     - `_build_project_zone(toolbar: QToolBar) -> None`: Adds `Open Project` (icon only), `Save Scene` (icon only).
     - `_build_history_zone(toolbar: QToolBar) -> None`: Adds `Undo` action, `Redo` action (retrieved from `self._undo_action`, `self._redo_action` created from `undo_stack`).
     - `_build_scene_zone(toolbar: QToolBar) -> None`: Adds `QLabel(" Scene: ")`, `self._scene_selector`.
     - `_build_view_zone(toolbar: QToolBar) -> None`: Adds `Zoom to Fit`, `Game Pane` (checkable toggle), `Guide Pane` (checkable toggle), `Edit Pane` (checkable toggle).
     - Zone 5 added via `_preview_coordinator.attach_to_menu_and_toolbar()`: Adds separator, `Run Preview` (`ToolButtonTextBesideIcon` with text "Run"), `Stop Preview` (icon only), `Preview Settings` (icon only).
   - `toolbar.setMovable(False)`
   - Set icon sizes explicitly: `toolbar.setIconSize(QSize(18, 18))`.
   - Tooltips explicitly display action name and bound shortcut (e.g. `Undo (Ctrl+Z)`).

5. **Preview Actions Coordinator (`src/pacdesigner/app/preview_actions_coordinator.py`):**
   - Update `_setup_actions()` to assign icons to `_run_action` (`play.svg` / `SP_MediaPlay`), `_stop_action` (`square.svg` / `SP_MediaStop`), and `_config_action` (`settings.svg` / `SP_FileDialogDetailedView`).
   - In `attach_to_menu_and_toolbar()`, configure `_run_action` to use text-beside-icon when added to toolbar.

#### B. Target Files & Work Packages
- **WP1: Icon Provider & Asset Infrastructure**
  - Source: `src/pacdesigner/app/icon_provider.py`, `src/pacdesigner/assets/icons/*.svg`
  - Tests: `tests/functional/unit/pacdesigner/app/test_icon_provider.py`
  - Verification: `poetry run pytest tests/functional/unit/pacdesigner/app/test_icon_provider.py` + `--preflight`
- **WP2: Menu Hierarchy & Help Menu Implementation**
  - Source: `src/pacdesigner/app/main_window.py`
  - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py`
  - Verification: `poetry run pytest tests/functional/unit/pacdesigner/app/test_main_window.py` + `--preflight`
- **WP3: 5-Zone Toolbar Restructuring, Undo/Redo & Icon Integration**
  - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/preview_actions_coordinator.py`
  - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py`, `tests/functional/unit/pacdesigner/app/test_main_window_undo.py`
  - Verification: `poetry run pytest tests/functional/unit/pacdesigner/app/` + `--preflight`
- **WP4: QA Gate, Spec Drift Alignment & Verification**
  - Source: None
  - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py` (hash trace markers)
  - Verification: `poetry run python run_qa.py` (Full monolithic QA gate)

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/app/main_window.py` | Source | 371 | +40 | Keep (well below 500 LOC ceiling) |
  | `src/pacdesigner/app/preview_actions_coordinator.py` | Source | 144 | +10 | Keep (well below 500 LOC ceiling) |
  | `src/pacdesigner/app/icon_provider.py` | Source | 0 (New) | ~70 | Keep (new single-responsibility module) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | 224 | +45 | Keep (well below 500 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/app/test_icon_provider.py` | Test | 0 (New) | ~50 | Keep (mirrored unit test) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Scene Designer Shell & Icons (WP1)**
  - [NEW] `src/pacdesigner/app/icon_provider.py`
  - [NEW] `src/pacdesigner/assets/icons/*.svg`
- [x] **Component: Scene Designer Shell & Icons (WP2 & WP3)**
  - [MODIFY] `src/pacdesigner/app/main_window.py`
  - [MODIFY] `src/pacdesigner/app/preview_actions_coordinator.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [NEW] `tests/functional/unit/pacdesigner/app/test_icon_provider.py`
  - [x] [MODIFY] `tests/functional/unit/pacdesigner/app/test_main_window.py`
  - [x] [MODIFY] `tests/functional/unit/pacdesigner/app/test_main_window_undo.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Created `IconProvider` utility with fallback to `QStyle.StandardPixmap`, added 11 SVG icons under `src/pacdesigner/assets/icons/`, created comprehensive test suite `test_icon_provider.py`, whitelisted `standardIcon` in `pyproject.toml`.
- **WP2 Completed:** Structured 6-menu hierarchy in `MainWindow._setup_menus()` (`File`, `Edit`, `View`, `Tools`, `Run`, `Help`), implemented `Help` menu with documentation dialog, shortcuts info, and about box.
- **WP3 Completed:** Restructured main toolbar into 5 decomposed zones (`_build_project_zone`, `_build_history_zone`, `_build_scene_zone`, `_build_view_zone`, and Zone 5 in `PreviewActionsCoordinator.attach_to_menu_and_toolbar`). Bound SVG vector icons and tooltips. Verified omission of geometry tools and presence of synchronized `Undo`/`Redo` on toolbar. All unit tests passed.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/app/` -> 34 passed
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight` -> PASSED
- [x] **Monolithic QA Gate:** `poetry run python run_qa.py` -> 100% PASSED

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (100.0% >= 90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure Engine — Monolithic QA Verification
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional Suite (Framework)
  [PASS]  Test Coverage Verification (100.0% >= 90.0%)
  [PASS]  ASE Static Compliance Check
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional Suite (Demo Game)
========================================================================
  SUMMARY (57.17s elapsed)
  All checks passed successfully! Project quality gate cleared.
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 13 user turns / 269 agent steps
- **Phases (Tools & Turns):** Prep: 109 tools (11 user turns) | Impl: 141 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 8 calls (before first code edit) | Prep Orient: 109 calls
- **Total Tool Invocations:** 250
- **Top Tools:** `run_command`: 174 (69.6%), `edit_file`: 31 (12.4%), `read_file`: 27 (10.8%), `write_file`: 18 (7.2%)
- **Code Churn:** +931 / -505 lines (Net: +426, Total: 1436 across 23 files)
- **Read-to-Write Ratio:** 1.30 | **AST-to-View Ratio:** 1.22 | **Targeted Inspection Ratio:** 1.22

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (7 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (27 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-245-logs.zip`.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive.
