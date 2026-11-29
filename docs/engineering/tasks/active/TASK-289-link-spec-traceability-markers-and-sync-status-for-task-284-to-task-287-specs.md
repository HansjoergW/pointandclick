---
id: TASK-289
title: Link Spec Traceability Markers and Sync Status for TASK-284 to TASK-287 Specs
type: task
status: planned
task_type: GENERAL
description: "Task TASK-289: Link Spec Traceability Markers and Sync Status for TASK-284 to TASK-287 Specs."
tags: [task, general]
---

# TASK-289: Link Spec Traceability Markers and Sync Status for TASK-284 to TASK-287 Specs

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** GENERAL
- **References:** 
  - Related Archived Tasks: [TASK-284](../archive/TASK-284-specify-framework-core-runtime-rendering-and-navigation.md), [TASK-285](../archive/TASK-285-specify-framework-gameplay-narrative-and-ui.md), [TASK-286](../archive/TASK-286-specify-framework-platform-services-and-cli.md), [TASK-287](../archive/TASK-287-specify-demo-game-framework-feature-showcase.md)
  - Specification Catalogs: [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md), [docs/product/specs/game/README.md](../../../product/specs/game/README.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `tests.md`, `code.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `2765381f-a32e-4521-a35b-f60494fad14b`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-289-thoughts.md](../../../scratch/TASK-289-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-289-preparation-logs.zip](./TASK-289-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-289-logs.zip](./TASK-289-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-289-retro-logs.zip](./TASK-289-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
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
Link all 13 Framework (`fw/`) and Demo Game (`game/`) context specifications authored in `TASK-284` through `TASK-287` to their actual implementations and automated tests:
1. **Verify & Link Existing Tests:** Audit every Feature (`F-*`) and Constraint (`F-*-C-*`) across:
   - Batch 1 (`TASK-284`): `FW-ENGINE-BOOTSTRAP.md`, `FW-SCENE-RENDERING.md`, `FW-VIEWPORT-CAMERA.md`, `FW-NAVIGATION-MOVEMENT.md`
   - Batch 2 (`TASK-285`): `FW-INTERACTION-INVENTORY.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-UI-HUD.md`
   - Batch 3 (`TASK-286`): `FW-AUDIO.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, `FW-CLI.md`
   - Demo Game (`TASK-287`): `GAME-WORLD-SHOWCASE.md`, `GAME-PLAYFLOW-SHOWCASE.md`
2. **Add Pytest Traceability Markers:** Decorate the verifying tests under `tests/` and `demo_game/tests/` with `@pytest.mark.feature("F-...", hash="...")` and `@pytest.mark.constraint("F-...-C-...", hash="...")` matching each specification item's exact 5-character SHA-256 hash. Where any genuine test coverage gap is uncovered, add focused regression tests (or note any unimplemented/untested constraint explicitly).
3. **Sync Spec Statuses & Overviews:** Transition verified Features and Constraints from `Status: DEFINED` / `Tested: false` to `Status: IMPLEMENTED` / `Tested: true`, regenerate `docs/product/specs/**/README.md` via `overview.py`, and verify `DOC-SPC-002` reports `0` drift alongside a full passing `run_qa.py`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Every Feature (`F-*`) and Constraint (`F-*-C-*`) across the 11 `FW-*` specs (`FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, `FW-NAVIGATION-MOVEMENT`, `FW-INTERACTION-INVENTORY`, `FW-NARRATIVE-CUTSCENES`, `FW-UI-HUD`, `FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, `FW-CLI`) and 2 `GAME-*` specs (`GAME-WORLD-SHOWCASE`, `GAME-PLAYFLOW-SHOWCASE`) is audited against its implementation and automated test suite.
- [ ] All verified Features (up to 63) and Constraints (up to 190) are linked via `@pytest.mark.feature("F-...", hash="...")` and `@pytest.mark.constraint("F-...-C-...", hash="...")` in `tests/` and `demo_game/tests/` using each item's exact 5-character SHA-256 hash.
- [ ] Genuine test coverage gaps for implemented behaviors are closed with focused regression tests (following `CDE-TST-001` mirrored paths and `CDE-TST-011` size limits); any genuinely unimplemented/untested item is explicitly documented in Section II.3 and kept at `Status: DEFINED` / `Tested: false`.
- [ ] All verified Features and Constraints are transitioned to `Status: IMPLEMENTED` and `Tested: true`.
- [ ] `docs/product/specs/README.md`, `docs/product/specs/fw/README.md`, and `docs/product/specs/game/README.md` are regenerated via `tools/ase_compliance/governance/spec/overview.py`.
- [ ] `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` reports `0` drift and `poetry run python run_qa.py` passes completely.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (specification metadata & pytest marker annotations only; no production `src/` schema or model changes).
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - Traceability markers (`@pytest.mark.feature`, `@pytest.mark.constraint`) are applied directly to existing verifying tests under `tests/` and `demo_game/tests/` (and new mirrored unit/integration tests only where genuine coverage gaps exist).
  - Specification status sync (`DEFINED` -> `IMPLEMENTED`, `Tested: false` -> `true`) is performed strictly after verifying both implementation and passing test coverage for each item.
  - Overview tables and Mermaid dependency graphs are regenerated deterministically via `poetry run python -m tools.ase_compliance.governance.spec.overview`.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Batch 1 — Core Runtime, Rendering & Navigation (`TASK-284` Specs)**
    - Specs: `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`, `FW-SCENE-RENDERING.md`, `FW-VIEWPORT-CAMERA.md`, `FW-NAVIGATION-MOVEMENT.md`
    - Tests: Existing tests under `tests/functional/` (plus mirrored gap tests if needed)
    - Gate: Targeted `pytest` + `DOC-SPC-002` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Batch 2 — Gameplay, Narrative & UI (`TASK-285` Specs)**
    - Specs: `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-UI-HUD.md`
    - Tests: Existing tests under `tests/functional/` (plus mirrored gap tests if needed)
    - Gate: Targeted `pytest` + `DOC-SPC-002` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Batch 3 — Platform Services & CLI (`TASK-286` Specs)**
    - Specs: `docs/product/specs/fw/FW-AUDIO.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, `FW-CLI.md`
    - Tests: Existing tests under `tests/functional/` (plus mirrored gap tests if needed)
    - Gate: Targeted `pytest` + `DOC-SPC-002` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Batch 4 — Demo Game Showcase (`TASK-287` Specs)**
    - Specs: `docs/product/specs/game/GAME-WORLD-SHOWCASE.md`, `GAME-PLAYFLOW-SHOWCASE.md`
    - Tests: `demo_game/tests/compliance/`, `demo_game/tests/integration/views/`, `demo_game/tests/test_main.py` (plus focused gap tests if needed)
    - Gate: Targeted `pytest` + `DOC-SPC-002` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP5: Overview Regeneration & Full Quality Gate**
    - Docs: `docs/product/specs/README.md`, `docs/product/specs/fw/README.md`, `docs/product/specs/game/README.md` via `poetry run python -m tools.ase_compliance.governance.spec.overview`
    - Verification: `DOC-SPC-002` (0 drift) + `poetry run python run_qa.py` -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/specs/fw/FW-*.md` (11 files) | Spec | <250 each | Status/Tested edits | Keep |
  | `docs/product/specs/game/GAME-*.md` (2 files) | Spec | <250 each | Status/Tested edits | Keep |
  | `tests/functional/**/*.py` (existing targets) | Test | Audited per WP | Decorator markers (+gap tests) | Keep (split to `test_*_scenarios.py` if >500 LOC) |
  | `demo_game/tests/**/*.py` (existing targets) | Test | Audited in WP4 | Decorator markers (+gap tests) | Keep (split if >500 LOC) |
- **ADR Reference:** None required (no architectural changes).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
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
- **WP1 Completed:** Linked 81 markers (20 Features, 61 Constraints) across `FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, and `FW-NAVIGATION-MOVEMENT` in 40 test files; synced all 4 specs to `IMPLEMENTED` / `Tested: true`. Targeted pytest (213 passed), `DOC-SPC-002` (0 drift), and `run_qa.py --preflight` passed.
- **WP2 Completed:** Linked 62 markers (16 Features, 46 Constraints) across `FW-INTERACTION-INVENTORY`, `FW-NARRATIVE-CUTSCENES`, and `FW-UI-HUD` in 27 test files; synced all 3 specs to `IMPLEMENTED` / `Tested: true`. Targeted pytest (168 passed), `DOC-SPC-002` (0 drift), and `run_qa.py --preflight` passed.
- **WP3 Completed:** Linked 66 markers (16 Features, 50 Constraints) across `FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, and `FW-CLI` in 18 test files, adding 2 unit tests in `test_save_load_coordinator.py` for `capture_thumbnail_bytes()` (`F-FW-SAVEGAME-004-C-002`/`C-003`). Documented `F-FW-AUDIO-001-C-004` (`PauseStateChangedEvent` master bus mute) as unimplemented (`DEFINED` / `Tested: false`). Targeted pytest (116 passed), `DOC-SPC-002` (0 drift), and `run_qa.py --preflight` passed.
- **WP4 Completed:** Linked all 43 markers (11 Features, 32 Constraints) across `GAME-WORLD-SHOWCASE` and `GAME-PLAYFLOW-SHOWCASE` in `demo_game/tests/` (adding `demo_game/tests/compliance/test_world_showcase_specs.py` and registering `feature`/`constraint` markers in `demo_game/pyproject.toml`). Synced both `GAME-*` specs to `IMPLEMENTED` / `Tested: true`. `demo_game/tests` (23 passed), `DOC-SPC-002` (0 drift), and `run_qa.py --preflight` passed.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** [Description & Command] -> `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
<!-- Rendered from TaskEfficiencyReport (Steps, Turns, Tool Breakdown, Ratios) -->
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
<!-- Candidate learnings to be synchronized with docs/engineering/lessons_learned.md -->
- None

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-289-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

