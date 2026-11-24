---
id: TASK-272
title: Fix Ctrl+Z Undo When Inspector Vertex Spinbox Has Focus
type: task
status: planned
task_type: BUG_FIX
description: "Task TASK-272: Fix Ctrl+Z Undo When Inspector Vertex Spinbox Has Focus."
tags: [task, bug_fix]
---

# TASK-272: Fix Ctrl+Z Undo When Inspector Vertex Spinbox Has Focus

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [DSN-COMMAND-UNDO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-COMMAND-UNDO.md) (`F-DSN-COMMAND-UNDO-004`, `F-DSN-COMMAND-UNDO-004-C-001`, `F-DSN-COMMAND-UNDO-004-C-002`)
  - Bug Report: User-reported defect — `Ctrl+Z` does not work after editing a vertex in the inspector (`CoordinateListWidget` spinbox) while focus remains inside the spinbox; only works after clicking outside. Follow-up to [TASK-236](../archive/TASK-236-fix-drawing-perspective-inspector-hotspot-wireframes-zoom-invariant-handles-and-selection-undo-sync.md).
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `1c4249b6-97bf-40a3-8bd4-f831ad5b3e4d`
  - **Implementation Conversation ID:** `1c4249b6-97bf-40a3-8bd4-f831ad5b3e4d`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-272-thoughts.md](../../../scratch/TASK-272-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-272-preparation-logs.zip](./TASK-272-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-272-logs.zip](./TASK-272-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-272-retro-logs.zip](./TASK-272-retro-logs.zip) (Optional)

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
Fix global `Ctrl+Z` (undo) and `Ctrl+Y` / `Ctrl+Shift+Z` (redo) dispatch in `pacdesigner` so that editing a vertex coordinate in the Inspector (`CoordinateListWidget` spinbox, via spinner arrows or direct numeric typing) can be undone immediately with `Ctrl+Z` while focus still resides inside the active spinbox, without requiring the user to click outside first (`F-DSN-COMMAND-UNDO-004`).

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Spinner Edit + Immediate `Ctrl+Z`):** Editing a vertex X/Y coordinate in `CoordinateListWidget` via spinner arrows while focus stays inside the spinbox and pressing `Ctrl+Z` immediately reverts the vertex coordinate in both the scene model and the spinbox without clicking outside (`F-DSN-COMMAND-UNDO-004-C-001`).
- [x] **AC2 (Typed Number Edit + Immediate `Ctrl+Z`):** Typing a new numeric coordinate into a focused `CoordinateListWidget` spinbox (without pressing Enter or blurring) and pressing `Ctrl+Z` immediately reverts the vertex coordinate to its prior value (`F-DSN-COMMAND-UNDO-004-C-001`).
- [x] **AC3 (Immediate `Ctrl+Y` / `Ctrl+Shift+Z` Redo):** Pressing `Ctrl+Y` or `Ctrl+Shift+Z` while focus remains in the spinbox immediately reapplies the undone vertex edit (`F-DSN-COMMAND-UNDO-004-C-002`).
- [x] **AC4 (No Ghost Command on Subsequent Focus Loss):** Clicking outside the spinbox after an in-focus `Ctrl+Z` undo does not push a spurious duplicate/reverse move command onto `DocumentContext.undo_stack`.
- [x] **AC5 (Window Isolation & Cleanup):** `UndoRedoShortcutFilter` only intercepts shortcuts for widgets belonging to its `MainWindow` (not unrelated top-level modal dialogs) and is cleanly removed from `QApplication` in `MainWindow.closeEvent`.
- [x] **AC6 (Full QA Gate):** All unit/integration tests and `poetry run python run_qa.py` pass with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Bug Reproduction & Root Cause
- **Observed Behavior:** Editing a vertex X/Y coordinate in the Inspector (`CoordinateListWidget` `QDoubleSpinBox`) via spinner buttons or direct typing updates the canvas in real time, but pressing `Ctrl+Z` while focus remains in the spinbox does not undo the edit on `DocumentContext.undo_stack`. `Ctrl+Z` only works after clicking outside the inspector field to clear focus.
- **Expected Behavior:** Pressing `Ctrl+Z` (or `Ctrl+Y` / `Ctrl+Shift+Z`) while keyboard focus is inside a coordinate spinbox immediately commits any pending spinbox edit and triggers `DocumentContext.undo_stack.undo()` (or `redo()`) without requiring manual focus loss (`F-DSN-COMMAND-UNDO-004-C-001`, `F-DSN-COMMAND-UNDO-004-C-002`).
- **Root Cause Hypothesis:**
  1. `MainWindow.__init__` installs `UndoRedoShortcutFilter` on `self` (`MainWindow`) rather than `QApplication.instance()`, and the filter only checks `KeyPress` (not `ShortcutOverride`). A focused `QDoubleSpinBox`'s inner `QLineEdit` consumes `ShortcutOverride` and `KeyPress` for `Ctrl+Z` locally before the event ever reaches `MainWindow`.
  2. `CoordinateListWidget` uses two-tier dispatch (`LL-IMP-009`): `valueChanged` mutates the scene model without pushing a `QUndoCommand`, while `editingFinished` only commits the move command on focus loss or Enter. Even when `Ctrl+Z` is intercepted, the pending spinbox change is not yet on `DocumentContext.undo_stack` unless flushed first.
  3. `CoordinateListWidget.refresh()` updates spinboxes in-place without synchronizing `self._start_values = list(coords)`, so after an in-focus `Ctrl+Z` undo, subsequent focus loss (`editingFinished`) compares against stale `_start_values` and would push a spurious reverse command.

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `UndoRedoShortcutFilter.__init__(self, *, context: DocumentContext, window: QWidget | None = None, parent: QObject | None = None) -> None` in `src/pacdesigner/app/undo_shortcut_filter.py` (adds optional keyword-only `window` parameter to scope application-level filtering to widgets owned by `MainWindow`).
  - Private helpers on `UndoRedoShortcutFilter` (preserving low cyclomatic complexity per `CDE-PYT-021`):
    - `_is_target_widget(self, *, watched: QObject) -> bool` (checks `watched.window() is self._window` when `self._window is not None`).
    - `_classify_shortcut(self, *, event: QKeyEvent) -> Literal["undo", "redo"] | None`.
    - `_resolve_focused_spinbox(self, *, watched: QObject) -> QAbstractSpinBox | None` (resolves `QAbstractSpinBox` from `QApplication.focusWidget()` / `watched` or its `QLineEdit` parent).
    - `_flush_focused_spinbox(self, *, watched: QObject) -> None` (calls `spinbox.interpretText()` and `spinbox.editingFinished.emit()`).
- **Design Decisions & Patterns:**
  - **Application-Level Event Filter with Window Scoping:** Install `self._undo_filter` on `QApplication.instance()` in `MainWindow.__init__` (passing `window=self`) and remove it in `MainWindow.closeEvent` via `app.removeEventFilter(self._undo_filter)`.
  - **`ShortcutOverride` + `KeyPress` Interception:**
    - On `QEvent.Type.ShortcutOverride` matching undo/redo when either the stack can execute the action OR a spinbox is focused: call `event.accept()` and return `True` so the inner `QLineEdit` cannot swallow `Ctrl+Z` and `MainWindow`'s `QAction` does not double-fire.
    - On `QEvent.Type.KeyPress` matching undo/redo: call `_flush_focused_spinbox(watched=watched)` first, then dispatch `self._context.undo_stack.undo()` (or `redo()`) if `canUndo()` (or `canRedo()`), returning `True` when handled.
  - **In-Place Refresh `_start_values` Synchronization (`CDE-QT6-001`):** In `CoordinateListWidget.refresh()`, update `self._start_values = list(coords)` inside the in-place update branch so subsequent `editingFinished` signals do not emit ghost commands after undo/redo.
  - **PySide6 C++ Whitelist (`CDE-PYT-007` / `LL-IMP-014`):** Add `"removeEventFilter"` to `[tool.compliance.keyword_only_calls]` `pyside6_qt` in `pyproject.toml`.
- **Declarative Overrides & Behavior Suppression:** None.
- **Layering Check (`ARC-LAY`):** All changes remain strictly inside `designer.app` (`undo_shortcut_filter.py`, `main_window.py`) and `designer.inspector` (`coordinate_list_widget.py`); no cross-layer or `pacframework` imports introduced.
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Tests (`DOC-TSK-005`)**
    - Source: None
    - Tests:
      - `tests/functional/unit/pacdesigner/app/test_undo_shortcut_filter.py` (add `qtbot` tests hosting `MainWindow` + focused `CoordinateListWidget` `QDoubleSpinBox` verifying `Ctrl+Z` after spinner increment, `Ctrl+Z` after direct numeric typing, `Ctrl+Y`/`Ctrl+Shift+Z` redo, and no ghost command on subsequent blur)
      - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` (verify `refresh()` updates `_start_values` in-place so subsequent `editingFinished` does not push a spurious command)
    - Gate: Confirm new reproduction tests fail before fix (`poetry run pytest tests/functional/unit/pacdesigner/app/test_undo_shortcut_filter.py tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py`).
  - [x] **WP2: Application-Level Filter, Spinbox Commit Flush & In-Place Start-Value Sync**
    - Source:
      - `src/pacdesigner/app/undo_shortcut_filter.py`
      - `src/pacdesigner/app/main_window.py`
      - `src/pacdesigner/inspector/coordinate_list_widget.py`
      - `pyproject.toml` (add `"removeEventFilter"` to `pyside6_qt` whitelist)
    - Tests:
      - `tests/functional/unit/pacdesigner/app/test_undo_shortcut_filter.py`
      - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py`
    - Gate: Targeted pytest passes + `poetry run python run_qa.py --preflight`.
  - [x] **WP3: Compliance & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate: Ruff, Pyright, Compliance, Pytest ≥90% coverage).
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/app/undo_shortcut_filter.py` | Source | 45 | +55 | Keep (≤500 LOC green zone) |
  | `src/pacdesigner/app/main_window.py` | Source | 580 | +6 | Keep (cohesive shell; minimal init/closeEvent wiring in advisory zone) |
  | `src/pacdesigner/inspector/coordinate_list_widget.py` | Source | 377 | +2 | Keep (≤500 LOC green zone) |
  | `tests/functional/unit/pacdesigner/app/test_undo_shortcut_filter.py` | Test | 64 | +95 | Keep (≤500 LOC green zone; mirrors `src/pacdesigner/app/undo_shortcut_filter.py`) |
  | `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` | Test | 278 | +25 | Keep (≤500 LOC green zone; mirrors `src/pacdesigner/inspector/coordinate_list_widget.py`) |
- **ADR Reference:** None (refines existing `F-DSN-COMMAND-UNDO-004` behavior without introducing a new architectural pattern).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: `pacdesigner.app` (`UndoRedoShortcutFilter` & `MainWindow`)**
  - [MODIFY] [undo_shortcut_filter.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/undo_shortcut_filter.py) (added optional `window` scoping, `ShortcutOverride` + `KeyPress` interception, and focused `QAbstractSpinBox` `interpretText()` + `editingFinished` flush before undo/redo)
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py) (installed `UndoRedoShortcutFilter` on `QApplication.instance()` with `window=self` and removed it in `closeEvent`)
- [x] **Component: `pacdesigner.inspector` (`CoordinateListWidget`)**
  - [MODIFY] [coordinate_list_widget.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/coordinate_list_widget.py) (added `_in_realtime_update` reentrancy guard so in-place `refresh()` syncs `_start_values` on external updates like undo/redo while preserving pre-edit `_start_values` during live `valueChanged` dispatch)
- [x] **Component: Project Configuration**
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml) (added `"removeEventFilter"` to `pyside6_qt` keyword-only whitelist)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_undo_shortcut_filter.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_undo_shortcut_filter.py) (added `qtbot` reproduction tests for spinner edit + `Ctrl+Z`/`Ctrl+Y`, typed number + `Ctrl+Z`, and other top-level window isolation)
  - [MODIFY] [test_coordinate_list_widget.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py) (added reproduction test verifying in-place `refresh()` syncs `_start_values` to prevent ghost commands on blur)

### 3. Execution Log / Notes
- **WP1 Completed:** Added 3 failing reproduction tests + 1 window-isolation test. Verified all 3 reproduction tests fail against unpatched code (`11.0 == 10.0`, `42.0 == 10.0`, `undo_stack.index() 1 == 0`).
- **WP2 Completed:** Implemented application-level `UndoRedoShortcutFilter` (`ShortcutOverride` + `KeyPress` + spinbox flush), wired `QApplication.instance()` install/remove in `MainWindow`, and guarded `_start_values` sync in `CoordinateListWidget.refresh()` with `_in_realtime_update` (discovered during targeted test run that unconditional `_start_values = list(coords)` during live `valueChanged` overwrote the pre-edit value). All 29 targeted tests across `test_undo_shortcut_filter.py`, `test_coordinate_list_widget.py`, and `test_main_window.py` now pass.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted suites (`test_undo_shortcut_filter.py`, `test_coordinate_list_widget.py`, `test_main_window.py` — 29/29 passed) and full `pacdesigner` unit suite (`poetry run pytest tests/functional/unit/pacdesigner/ -q` — 310/310 passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (14/14 checks passed in 187.38s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (187.38s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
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
- **User Turns / Agent Steps:** 10 user turns / 81 agent steps
- **Phases (Tools & Turns):** Prep: 68 tools (5 user turns) | Impl: 90 tools (5 user turns)
- **Orientation Overhead:** Impl Orient: 12 calls (before first code edit) | Prep Orient: 68 calls
- **Total Tool Invocations:** 158
- **Top Tools:** `run_command`: 53 (33.5%), `edit_file`: 32 (20.3%), `read_file`: 29 (18.4%), `update_focus`: 21 (13.3%), `call_mcp_tool`: 16 (10.1%)
- **Code Churn:** +354 / -219 lines (Net: +135, Total: 573 across 8 files)
- **Read-to-Write Ratio:** 2.90 | **AST-to-View Ratio:** 0.55 | **Targeted Inspection Ratio:** 0.59

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (29 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Incremented `LL-IMP-009` (Occurrences -> 6, `[ESCALATE]`):** Two-tier Qt spinbox dispatch (`valueChanged` + `editingFinished`) requires two additional invariants for seamless undo/redo: (1) application-level shortcut interception (`ShortcutOverride` + `KeyPress`) must flush pending spinbox edits (`interpretText()` + `editingFinished.emit()`) before `QUndoStack.undo()`/`redo()`, and (2) in-place `refresh()` must synchronize `_start_values` only on external updates (guarded by `_in_realtime_update`) so live edits still commit while post-undo blurs never push ghost commands.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-272-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

