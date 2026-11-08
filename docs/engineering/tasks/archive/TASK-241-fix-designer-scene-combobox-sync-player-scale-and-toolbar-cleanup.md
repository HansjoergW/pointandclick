---
id: TASK-241
title: fix-designer-scene-combobox-sync-player-scale-and-toolbar-cleanup
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Fix pacdesigner scene combobox synchronization on startup/load, align preview player base scale with runtime engine default, and clean up redundant open scene and select/move toolbar actions."
tags: [pacdesigner, toolbar, scene_selector, player_scale, bug_fix]
---

# TASK-241: fix-designer-scene-combobox-sync-player-scale-and-toolbar-cleanup

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)
  - Bug Report: User observation on scene combobox not updating active scene on load, player scaling mismatch in alley/inside scenes, and redundant toolbar actions.
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `0e3637ab-ca3a-44dd-93b8-92466fd12e4f`
  - **Implementation Conversation ID:** `0e3637ab-ca3a-44dd-93b8-92466fd12e4f`
  - **Retrospective Conversation ID:** `0e3637ab-ca3a-44dd-93b8-92466fd12e4f`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-241-logs.zip](./TASK-241-logs.zip)
    - Retrospective Logs: [TASK-241-retro-logs.zip](./TASK-241-retro-logs.zip)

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
Address three ergonomic and parity defects in pacdesigner:
1. When pacdesigner initializes and auto-loads the last active scene from `.pac` workspace settings, the toolbar scene combobox remains at index 0 instead of selecting the loaded scene.
2. In scenes without explicit player perspective scaling (e.g. `room_alley.yaml`, `room_inside.yaml`), the preview player character is rendered at `base_scale=1.0` in the designer canvas, while the runtime engine defaults to `scale=1.5` in `PlayerCharacterEntity`, causing the player to appear noticeably smaller than background objects (e.g., trash can).
3. The main toolbar contains redundant action buttons: "Open Scene" (which pops up a redundant file dialog when project scenes are already selectable via the combobox) and "Select / Move" (a no-op tool toggle placeholder where element manipulation is handled directly by `EditorPane`).

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Scene Combobox Sync):** When a scene is loaded (during startup via `restore_workspace_state()` or via any scene load event), the toolbar scene combobox automatically selects the loaded scene item matching `context.file_path`.
- [ ] **AC-2 (Player Base Scale Parity):** `create_player_element` in pacdesigner initializes `PlayerCharacterElement` with `base_scale=1.5`, matching the framework's canonical `PlayerCharacterEntity` default scale.
- [ ] **AC-3 (Toolbar Streamlining):** The redundant "Open Scene" action button and "Select / Move" tool action button are removed from the main toolbar. `Open Scene...` remains available in the `File` menu (`Ctrl+O`).
- [ ] **AC-4 (Regression Tests):** Automated unit tests cover the combobox synchronization upon scene load, verify player element base scale parity, and assert toolbar actions.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `src/pacdesigner/app/main_window.py`:
    - Connect `self._context.scene_loaded.connect(self._refresh_scene_selector)` in `MainWindow.__init__`.
    - In `_setup_toolbar()`, remove `self._open_action` and `self._select_tool_action` from toolbar buttons.
    - Remove or clean up unused tool action registration if no longer needed in the toolbar.
  - `src/pacdesigner/canvaspane/projection/drawable_projection.py`:
    - In `create_player_element()`, change `base_scale=1.0` to `base_scale=1.5`.
- **Target Files & Work Packages:**
  - **WP1: Bug Reproduction & Regression Tests (DOC-TSK-005)**
    - Tests: `tests/functional/unit/pacdesigner/app/test_main_window.py` (add test for scene combobox sync on `scene_loaded` signal and toolbar action verification)
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` (verify `create_player_element` returns `base_scale=1.5`)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Fix Implementation**
    - Source: `src/pacdesigner/app/main_window.py`
    - Source: `src/pacdesigner/canvaspane/projection/drawable_projection.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Full Quality Gate & Verification**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/app/main_window.py` | Source | 322 | -5 | Keep (<500 LOC) |
  | `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 67 | +1 | Keep (<500 LOC) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | 160 | +25 | Keep (<500 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Test | 172 | +10 | Keep (<500 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Designer App & Canvas Projection**
  - [MODIFY] `src/pacdesigner/app/main_window.py` (connected scene_loaded to _refresh_scene_selector, removed redundant open scene and select/move toolbar actions)
  - [MODIFY] `src/pacdesigner/canvaspane/projection/drawable_projection.py` (set player base_scale=1.5 matching PlayerCharacterEntity default)
  - [MODIFY] `src/pacdesigner/canvaspane/elements/perspective_scaling.py` (aligned calculate_perspective_scale with framework runtime: absolute scale near/far when perspective is defined, base_scale fallback when None)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/app/test_main_window.py` (added tests for combobox sync on scene_loaded and streamlined toolbar actions)
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` (added regression test verifying canonical base_scale=1.5 when perspective scaling is None)
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` (updated perspective calculation test assertion to match framework runtime parity)

### 3. Execution Log / Notes
- WP1: Authored regression tests in `test_main_window.py` and `test_drawable_projection.py`. Updated specification constraints in `DSN-SHELL.md` and `DSN-CANVAS.md`, regenerating spec overviews and hashes. Committed as WP1.
- WP2: Connected `self._context.scene_loaded.connect(self._refresh_scene_selector)` in `MainWindow.__init__`. Set `base_scale=1.5` in `create_player_element`. Streamlined `MainWindow._setup_toolbar` by removing `_open_action` and `_select_tool_action`. Aligned `calculate_perspective_scale` to match runtime parity where `perspective_scaling` defines absolute scale rather than a compounding factor on `base_scale`.
- WP3: Ran pre-flight check and full QA test suite (`poetry run python run_qa.py`), passing all linter, formatter, type checker, ASE compliance, and pytest test suites with >90% coverage in 74.79s.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/app/test_main_window.py tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` -> 26 passed
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> 100% PASS

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — COMPREHENSIVE QA TEST SUITE
========================================================================

========================================================================
  SUMMARY (74.79s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Framework Tests & Coverage (90%+ required)
  [PASS]  Pytest Demo Game Tests & Coverage (90%+ required)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All QA tests passed successfully!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 234 agent steps
- **Phases (Tools & Turns):** Prep: 93 tools (5 user turns) | Impl: 132 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 25 calls (before first code edit) | Prep Orient: 93 calls
- **Total Tool Invocations:** 225
- **Top Tools:** `run_command`: 186 (82.7%), `edit_file`: 16 (7.1%), `read_file`: 11 (4.9%), `manage_task`: 6 (2.7%), `schedule`: 5 (2.2%)
- **Code Churn:** +349 / -293 lines (Net: +56, Total: 642 across 10 files)
- **Read-to-Write Ratio:** 0.80 | **AST-to-View Ratio:** 6.36 | **Targeted Inspection Ratio:** 6.36

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (25 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (11 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-241-logs.zip` and place it in the archive directory.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive.

