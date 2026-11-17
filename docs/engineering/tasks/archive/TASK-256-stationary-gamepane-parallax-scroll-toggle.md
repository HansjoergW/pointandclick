---
id: TASK-256
title: Stationary GamePane & Parallax Scroll Mode Switch
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-256: Add a toggleable mode switch between movable GamePane (view panning) and stationary GamePane (world-under-camera parallax scrubbing) in pacdesigner."
tags: [task, feature_implementation, pacdesigner, canvas, parallax]
---

# TASK-256: Stationary GamePane & Parallax Scroll Mode Switch

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Specs: [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md), [DSN-SHELL.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-SHELL.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `12ddf8e7-96d9-467f-a8ba-cb1eeb02775f`
  - **Implementation Conversation ID:** `12ddf8e7-96d9-467f-a8ba-cb1eeb02775f`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-256-thoughts.md](../../../scratch/TASK-256-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-256-preparation-logs.zip](./TASK-256-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-256-logs.zip](./TASK-256-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-256-retro-logs.zip](./TASK-256-retro-logs.zip) (Optional)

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
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Add a user-selectable switch/toggle in `pacdesigner` to choose between two canvas scrolling/parallax modes:
1. **Movable `GamePane` (View Panning):** Scrolling pans the editor view so the `GamePane` frame moves across the canvas alongside the scene.
2. **Stationary `GamePane` (World-Under-Camera Scrubbing):** The `GamePane` visualization remains pinned in place on the canvas while scrubbing the scrollbar shifts the scene world (and parallax layers at their respective factors) underneath it.

Additionally, update the relevant specification documents (`DSN-CANVAS.md` and, if applicable, `DSN-SHELL.md`) to document this mode switch and its behavior.

### 2. Functional & Technical Acceptance Criteria
- [ ] A checkable `Pin GamePane` toggle action is available in the `pacdesigner` main toolbar (Zone 4: View/Panes) and mirrored in the `View` menu, defaulting to **ON** (`True`) and persisted in `QSettings`.
- [ ] When `Pin GamePane` is **ON**, scrubbing the horizontal/vertical parallax scrollbars keeps the `GamePane` frame stationary at its current viewport position while shifting the scene world and parallax layers underneath it.
- [ ] When `Pin GamePane` is **OFF**, scrubbing the parallax scrollbars moves the `GamePane` frame across the scene (matching the existing `TASK-255` behavior).
- [ ] Mouse wheel zoom and mouse-drag panning behave identically in both modes, allowing free zoom (including zooming past `GamePane` bounds) and free editor panning.
- [ ] Specification documents `DSN-CANVAS.md` (`F-DSN-CANVAS-016-C-004`, `F-DSN-CANVAS-016-C-005`) and `DSN-SHELL.md` (Zone 4 toolbar action) are updated.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (persisted as a boolean preference in `QSettings`, e.g. `canvas/pin_game_pane`, default `True`).
- **Interface & API Changes:**
  - `CanvasPaneWidget` (`src/pacdesigner/canvaspane/canvas_pane_widget.py`): Add `pin_game_pane: bool` property and `set_pin_game_pane(*, pinned: bool) -> None` controlling whether parallax scrollbar updates counter-translate the editor view to keep `GamePane` stationary on screen while `camera_x`/`camera_y` scrub the world and parallax layers.
  - `MainWindow` (`src/pacdesigner/app/main_window.py`): Add checkable `Pin GamePane` action in Toolbar Zone 4 and `View` menu.
  - `WorkspaceCoordinator` (`src/pacdesigner/app/workspace_coordinator.py`): Persist/restore `pin_game_pane` in `QSettings` (default `True`).
- **Design Decisions & Patterns:**
  - **Stationary `GamePane` Compensation:** When `pin_game_pane=True` and the user scrubs the parallax scrollbar by `(dx, dy)`, update `camera_x`/`camera_y` and compensate the view's pan offset by the same delta so `GamePane` remains at its exact screen/viewport position while the world & parallax layers slide underneath.
  - **Mouse Interaction Invariance:** Wheel zoom and mouse-drag pan handlers remain untouched.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Canvas Stationary `GamePane` Mode & Unit Tests**
    - Source: `src/pacdesigner/canvaspane/canvas_pane_widget.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Toolbar / View Menu Toggle & `QSettings` Persistence**
    - Source: `src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/workspace_coordinator.py`
    - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py`, `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Compliance & Full Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/canvas_pane_widget.py` | Source | 306 | +25 | Keep |
  | `src/pacdesigner/app/main_window.py` | Source | 539 | +15 | Soft Advisory Zone (500–800 LOC); keep minimal wiring only |
  | `src/pacdesigner/app/workspace_coordinator.py` | Source | 271 | +15 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` | Test | — | +40 | Keep (mirrored unit test) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | — | +20 | Keep (mirrored unit test) |
  | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | — | +20 | Keep (mirrored unit test) |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename.py](file:///absolute/path/to/file.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py](file:///absolute/path/to/test_filename.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` (4 passed) & `tests/functional/unit/pacdesigner/app/test_main_window.py` (10 passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff, Pyright, ASE Static Compliance, E2E Scene Designer, Demo Game all passed; Framework Arcade Window tests blocked by headless `wglChoosePixelFormatARB` OpenGL driver limitation)

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 12 user turns / 75 agent steps
- **Phases (Tools & Turns):** Prep: 33 tools (10 user turns) | Impl: 66 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 8 calls (before first code edit) | Prep Orient: 33 calls
- **Total Tool Invocations:** 99
- **Top Tools:** `run_command`: 45 (45.5%), `edit_file`: 30 (30.3%), `read_file`: 21 (21.2%), `write_file`: 3 (3.0%)
- **Code Churn:** +292 / -118 lines (Net: +174, Total: 410 across 9 files)
- **Read-to-Write Ratio:** 1.70 | **AST-to-View Ratio:** 0.33 | **Targeted Inspection Ratio:** 0.38

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `main_window.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'main_window.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (21 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-256-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
