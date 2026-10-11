---
id: TASK-191
title: pacdesigner-e2e-testing-harness-and-foundation
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-191: Establish pacdesigner End-to-End (E2E) testing concept, Use Case system with fixed categories, headless/headed execution harness with slowmo, test sandbox fixtures, DesignerAppDriver DSL abstraction, and implement the first reference E2E walkbox multi-vertex drag/undo test."
tags: [task, harness_optimization, pacdesigner, e2e, testing, pytest-qt, usecases, undo]
---

# TASK-191: pacdesigner E2E Testing Harness and Foundation

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Subsystem Specification: [docs/product/architecture/subsystems/scene_designer.md](../../../product/architecture/subsystems/scene_designer.md)
  - E2E Concept Document: `docs/product/architecture/subsystems/scene_designer_e2e.md` (to be created in WP1)
  - ADR: `docs/product/architecture/adr/ADR-011-designer-end-to-end-testing-framework.md` (to be created in WP1)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ad91d602-e166-4221-9c85-f781aa27428f`
  - **Design & Thought Log:** [TASK-191-thoughts.md](../../../scratch/TASK-191-thoughts.md)
  - **Execution Logs Archive:** [TASK-191-logs.zip](./TASK-191-logs.zip)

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
Lay the foundational architecture, documentation, and tooling for End-to-End (E2E) testing of `pacdesigner`. This includes introducing a dedicated `docs/product/usecases/` catalog with fixed domain categories, a complete E2E concept document, an isolated sandbox test environment, headless/headed execution with configurable slow-motion (`--slowmo`), a Page Object / Driver abstraction (`DesignerAppDriver`), and a concrete reference E2E test verifying multi-vertex selection, dragging, and undo/redo (`UC-DSN-001`).

### 2. Functional & Technical Acceptance Criteria
- [ ] AC-1: A dedicated E2E architecture concept document is established at `docs/product/architecture/subsystems/scene_designer_e2e.md` defining the PySide6/`pytest-qt` architecture, headless vs headed execution, driver pattern, sandbox lifecycle, and the 4 E2E QA pillars (modal interception, dynamic viewport mapping, event queue pumping, offscreen failure capture).
- [ ] AC-2: An Architectural Decision Record is created at `docs/product/architecture/adr/ADR-011-designer-end-to-end-testing-framework.md` documenting decisions around framework selection (`pytest-qt` vs external automation) and execution modes.
- [ ] AC-3: A dedicated directory `docs/product/usecases/` is established with `usecase_template.md` containing frontmatter metadata with an enumerated `category` field (`PROJECT_AND_SCENE_LIFECYCLE`, `SCENE_HIERARCHY_TREE`, `CANVAS_GEOMETRY_AND_TOOLS`, `ENTITY_AND_HOTSPOT_AUTHORING`, `INSPECTOR_AND_PROPERTIES`, `UNDO_REDO_COMMANDS`, `SIMULATION_AND_PREVIEW`) and an Action-State DSL table.
- [ ] AC-4: The first concrete Use Case `docs/product/usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md` is authored under category `CANVAS_GEOMETRY_AND_TOOLS`.
- [ ] AC-5: `tests/functional/e2e/pacdesigner/conftest.py` implements pytest options (`--designer-headed`, `--slowmo`) and fixtures (`designer_sandbox`, `designer_app`, `designer_driver`).
- [ ] AC-6: `DesignerAppDriver` in `tests/functional/e2e/pacdesigner/support/designer_driver.py` provides high-level semantic actions (`select_tool`, `select_vertices`, `drag_selection`, `undo`, `redo`, `get_walkbox_coordinates`) cleanly wrapping `qtbot` and `QTest`.
- [ ] AC-7: A reference E2E test in `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` executes `UC-DSN-001` (selecting multiple walkbox vertices, dragging them together, committing on mouse release, verifying geometry update, and executing undo/redo).
- [ ] AC-8: The QA runner `run_qa.py` supports running E2E tests via an explicit flag (`--e2e`) and conditionally executes them when changes in `src/pacdesigner/` or `tests/functional/e2e/pacdesigner/` are detected.
- [ ] AC-9 (Modal Dialog Interception): `DesignerAppDriver` provides deterministic interception/mocking for modal file pickers (`QFileDialog`) and message boxes (`QMessageBox`) preventing headless event loop deadlocks (`LL-IMP-003`).
- [ ] AC-10 (Dynamic Scene-to-Viewport Coordinate Mapping): All canvas interactions in `DesignerAppDriver` compute click coordinates dynamically via `canvas_view.mapFromScene(handle.scenePos())` rather than hardcoded pixel offsets, ensuring resilience against zoom, pan, and DPI scaling.
- [ ] AC-11 (Event Queue Pumping): Drag gestures in `DesignerAppDriver` explicitly process the Qt event queue between `mousePress`, `mouseMove`, and `mouseRelease` ensuring reliable gesture commitment.
- [ ] AC-12 (Offscreen Failure Capture): A pytest hook in `tests/functional/e2e/pacdesigner/conftest.py` automatically captures an offscreen PNG screenshot of `MainWindow` to `build/e2e_failures/<test_name>.png` whenever an E2E test fails.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Use Case System & Directory Layout:**
  - `docs/product/usecases/`: Central catalog for all end-to-end user workflows.
  - `usecase_template.md`: Enforces mandatory frontmatter:
    - `id`: e.g. `UC-DSN-001`
    - `title`: Human-readable summary
    - `type`: `usecase`
    - `status`: `draft` | `approved`
    - `subsystem`: `pacdesigner`
    - `category`: Strictly one of the 7 fixed categories:
      1. `PROJECT_AND_SCENE_LIFECYCLE`
      2. `SCENE_HIERARCHY_TREE`
      3. `CANVAS_GEOMETRY_AND_TOOLS`
      4. `ENTITY_AND_HOTSPOT_AUTHORING`
      5. `INSPECTOR_AND_PROPERTIES`
      6. `UNDO_REDO_COMMANDS`
      7. `SIMULATION_AND_PREVIEW`
    - `traceability`: Mapping to `test_file` and `test_marker`.
- **E2E Driver Pattern (`DesignerAppDriver`):**
  - Lives in `tests/functional/e2e/pacdesigner/support/designer_driver.py`.
  - Implements the Page Object / Facade pattern over `MainWindow`, `SceneCanvasView`, `SceneGraphicsScene`, `DocumentContext`, and `QUndoStack`.
  - Coordinates user interactions using `QTest.mouseClick`, `QTest.mousePress`, `QTest.mouseMove`, `QTest.mouseRelease`, and `QTest.keyClicks`.
  - **Dynamic Viewport Mapping:** Maps handle items to viewport points via `view.mapFromScene(item.scenePos())` to withstand pan, zoom, and display scaling.
  - **Event Queue Pumping:** Calls `qtbot.wait(10)` or `QApplication.processEvents()` between discrete drag steps.
  - **Modal Interception:** Injects non-blocking mocks/adapters for `QFileDialog` and `QMessageBox` during tests.
  - Injects configurable delays (`slowmo`) when running in headed mode so visual progress is human-observable.
- **Pytest Configuration & Fixtures:**
  - `conftest.py` adds CLI options:
    - `--designer-headed`: Runs with a visible window without setting `QT_QPA_PLATFORM=offscreen`.
    - `--slowmo`: Milliseconds delay (e.g. `100`) between driver actions.
  - `pytest_runtest_makereport` hook: Detects failures and writes `widget.grab().save("build/e2e_failures/<test_name>.png")`.
  - `designer_sandbox(tmp_path)`: Creates an isolated temporary project with synthetic background assets and a baseline `room_test.yaml`.
  - `designer_app(qapp, designer_sandbox, request)`: Launches `MainWindow` connected to the sandbox project.
  - `designer_driver(designer_app, qtbot, request)`: Instantiates the high-level `DesignerAppDriver`.
- **Target Files & Work Packages:**
  - **WP1: Documentation, Concept, ADR & Use Case Catalog**
    - Concept: `docs/product/architecture/subsystems/scene_designer_e2e.md` (defining architecture, execution modes, and the 4 QA pillars)
    - ADR: `docs/product/architecture/adr/ADR-011-designer-end-to-end-testing-framework.md`
    - Template: `docs/product/usecases/usecase_template.md`
    - Concrete Use Case: `docs/product/usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md`
    - Gate: Review markdown documents.
  - **WP2: E2E Test Infrastructure, Sandbox Fixtures & Driver**
    - Fixtures & CLI options & Failure Screenshot Hook: `tests/functional/e2e/pacdesigner/conftest.py`
    - High-Level Driver: `tests/functional/e2e/pacdesigner/support/designer_driver.py`
    - Synthetic Data: `tests/functional/support/fixtures/designer_fixtures.py`
    - Gate: Targeted pytest on harness initialization.
  - **WP3: Reference Walkbox E2E Test & QA Integration**
    - Test Suite: `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py`
    - QA Runner: `run_qa.py` (support `--e2e` flag and change-based conditional trigger)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/` + `poetry run python run_qa.py --preflight` -> Full QA gate.
  - **WP4: E2E Guidelines, Compliance Test & Implement E2E Test Skill**
    - Guideline: `docs/engineering/guidelines/code/python_pyside6_end2end_guideline.md` (Prefix `CDE-E2E`)
    - Compliance Test: `tests/compliance/code/test_pyside6_e2e_guideline.py`
    - Skill: `.agents/skills/implement-e2e-test/SKILL.md`
    - Gate: `poetry run pytest tests/compliance/code/test_pyside6_e2e_guideline.py` + `poetry run python run_qa.py --preflight`.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/architecture/subsystems/scene_designer_e2e.md` | Doc | 0 | ~220 | New document |
  | `docs/product/architecture/adr/ADR-011-designer-end-to-end-testing-framework.md` | Doc | 0 | ~100 | New document |
  | `docs/product/usecases/usecase_template.md` | Doc | 0 | ~60 | New template |
  | `docs/product/usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md` | Doc | 0 | ~80 | New usecase |
  | `tests/functional/e2e/pacdesigner/conftest.py` | Test Setup | 0 | ~120 | New test setup |
  | `tests/functional/e2e/pacdesigner/support/designer_driver.py` | Test Support | 0 | ~200 | Decompose into focused helpers if >250 LOC |
  | `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` | Test | 0 | ~70 | New test suite (<200 LOC) |
  | `docs/engineering/guidelines/code/python_pyside6_end2end_guideline.md` | Doc | 0 | ~160 | New guideline (<200 LOC) |
  | `tests/compliance/code/test_pyside6_e2e_guideline.py` | Test | 0 | ~120 | New compliance test (<200 LOC) |
  | `.agents/skills/implement-e2e-test/SKILL.md` | Skill | 0 | ~100 | New skill (<200 LOC) |
  | `run_qa.py` | Tool | 565 | ~35 | Surgical addition in QA runner (keep clean) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../../engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Documentation & Specifications
- [x] `docs/product/architecture/subsystems/scene_designer_e2e.md`
- [x] `docs/product/architecture/adr/ADR-011-designer-end-to-end-testing-framework.md`
- [x] `docs/product/usecases/usecase_template.md`
- [x] `docs/product/usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md`
- [x] `docs/engineering/guidelines/code/python_pyside6_end2end_guideline.md`

#### Test Code Changes (New & Modified Tests)
- [x] `tests/functional/e2e/pacdesigner/conftest.py`
- [x] `tests/functional/e2e/pacdesigner/support/sandbox_fixture.py`
- [x] `tests/functional/e2e/pacdesigner/support/designer_driver.py`
- [x] `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py`
- [x] `tests/compliance/code/test_pyside6_e2e_guideline.py`
- [x] `tests/conftest.py`
- [x] `tests/compliance/document/test_docs_frontmatter_compliance.py`
- [x] `pyproject.toml`
- [x] `run_qa.py`

#### Skills
- [x] `.agents/skills/implement-e2e-test/SKILL.md`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Established `docs/product/architecture/subsystems/scene_designer_e2e.md` defining the complete E2E architecture and the 4 core QA pillars (modal dialog intercept, dynamic scene-to-viewport mapping, event queue pumping, offscreen failure capture).
  - Authored `docs/product/architecture/adr/ADR-011-designer-end-to-end-testing-framework.md` articulating rationale for native `pytest-qt` + Action-State DSL Driver.
  - Authored `docs/product/usecases/usecase_template.md` with the 7 fixed domain categories and declarative Action-State DSL format.
  - Authored `docs/product/usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md` detailing walkbox multi-vertex drag and reversible undo.
  - Preflight checks passed cleanly (`18.71s`). Committed in `6dae318`.
- **WP2 Completed:**
  - Implemented `designer_sandbox` fixture creating isolated test project with valid background texture and `room_test.yaml`.
  - Implemented `DesignerAppDriver` Page Object facade wrapping `QTest` with dynamic scene-to-viewport mapping, event queue pumping, and slow-motion pacing.
  - Implemented `conftest.py` with `--designer-headed` and `--slowmo` CLI options, and offscreen failure screenshot capture hook.
  - Preflight check passed cleanly (`18.00s`). Committed in `7a2d83d`.
- **WP3 Completed:**
  - Created `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` implementing `UC-DSN-001` (multi-vertex select, drag, dirty state check, atomic undo, and redo).
  - Registered `e2e` and `usecase` markers in `pyproject.toml`.
  - Registered sandbox fixture plugin in root `tests/conftest.py`.
  - Updated `tests/compliance/document/test_docs_frontmatter_compliance.py` to allow `usecase` doc type.
  - Updated `run_qa.py` with `--e2e` flag and change-based conditional trigger.
  - Targeted E2E test passed in 0.19s. Full monolithic QA gate passed in 101.92s (all 13 checks passed).
  - Enhanced `DesignerAppDriver` and `test_e2e_walkbox_manipulation.py` with slow-motion step logging (`[E2E SlowMo] ...`) triggered when `--slowmo` is set, printing descriptive action steps in real time for interactive observation.
- **WP4 Completed:**
  - Authored dedicated guideline `docs/engineering/guidelines/code/python_pyside6_end2end_guideline.md` (`GDL-PYTHON-PYSIDE6-E2E`) with prefix `CDE-E2E` defining `CDE-E2E-001` (Page Object Facade Discipline), `CDE-E2E-002` (Mandatory Step Announcements), `CDE-E2E-003` (Traceability Markers), and `CDE-E2E-004` (Headed & Slow-Motion Compatibility).
  - Authored automated AST compliance suite `tests/compliance/code/test_pyside6_e2e_guideline.py` verifying all 4 rules across `tests/functional/e2e/`. All 4 tests passed in 0.14s.
  - Created specialized skill `.agents/skills/implement-e2e-test/SKILL.md` for translating Use Case specifications into verified E2E tests.
  - Connected `scene_loaded` to `zoom_to_fit` in `MainWindow`, replaced placeholder base64 with valid 320x180 PNG in sandbox fixture, and refined assertion tolerance to $\le 1.0\text{ px}$ to account for viewport zoom coordinate quantization.
  - Preflight check passed in 20.28s. All skill tests passed in 4.79s (49 tests). All 4 compliance tests passed in 0.14s. Targeted E2E test passed in 0.35s.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **E2E Tests:** `poetry run pytest tests/functional/e2e/ -v` (PASSED)
- [x] **Targeted Preflight:** `poetry run python run_qa.py --preflight` (PASSED in 18.04s)
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py --e2e` (ALL 13 CHECKS PASSED in 101.92s)

### 2. Compliance Check
- [x] Layer boundaries are respected (`pacframework` does not import `pacdesigner` or tests).
- [x] All Python test modules strictly remain $\le 400$ lines (`CDE-TST-011`).
  - `conftest.py`: 105 lines
  - `designer_driver.py`: 178 lines
  - `sandbox_fixture.py`: 99 lines
  - `test_e2e_walkbox_manipulation.py`: 63 lines
- [x] Test coverage meets threshold requirements ($\ge 90\%$).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (101.92s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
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
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- **Sub-Pixel Viewport Quantization in E2E Assertions (`CDE-E2E-005`):** Interactive mouse dragging (`QTest.mouseMove`) operates on integer viewport pixels. When the canvas is scaled/zoomed, discrete pixel steps translate fractionally to scene/game coordinates, causing small sub-pixel differences (~0.6 px). E2E assertions must account for this by allowing a realistic quantization tolerance ($\le 1.0\text{ px}$) rather than exact `< 1e-3` checks.
- **Viewport Visibility on Scene Loading:** Loading a scene in code (`context.load_scene`) populates models and graphic items, but the canvas view must trigger `zoom_to_fit()` upon `scene_loaded` to guarantee all items are scaled into view without white canvas borders.
- **Pytest Output Capture & Slow-Mo Pacing:** Pytest captures `stdout`/`stderr` by default unless `-s` is passed. To make `--slowmo` informative when executed from standard terminals, drivers should use `capsys.disabled()` or write to unbuffered streams to show real-time progress.

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-191-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
