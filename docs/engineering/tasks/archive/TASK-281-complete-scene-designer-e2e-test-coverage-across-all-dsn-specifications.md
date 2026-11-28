---
id: TASK-281
title: Complete Scene Designer E2E Test Coverage Across All DSN Specifications
type: task
status: planned
task_type: GENERAL
description: "Task TASK-281: Complete Scene Designer E2E Test Coverage Across All DSN Specifications."
tags: [task, general]
---

# TASK-281: Complete Scene Designer E2E Test Coverage Across All DSN Specifications

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specifications: [docs/product/specs/dsn/README.md](../../../product/specs/dsn/README.md) (8 `DSN-*` specs: 57 `IMPLEMENTED` Features, 242 Constraints)
  - Coverage SSOT: [docs/product/usecases/dsn/e2e_coverage.yaml](../../../product/usecases/dsn/e2e_coverage.yaml)
  - Predecessor Task: [TASK-279](../archive/TASK-279-reorganize-use-cases-extend-spec-traceability-and-add-e2e-coverage-check.md)
  - Skills: [create-usecase](../../../../.agents/skills/create-usecase/SKILL.md), [implement-e2e-test](../../../../.agents/skills/implement-e2e-test/SKILL.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`GDL-DESIGNER` / `CDE-E2E-001`, `GDL-SPEC` / `DOC-SPC-004`, `GDL-TESTS` / `CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5b87f665-d97a-4a5c-bd45-d57e57006a29`
  - **Implementation Conversation ID:** `5b87f665-d97a-4a5c-bd45-d57e57006a29`
  - **Retrospective Conversation ID:** `5b87f665-d97a-4a5c-bd45-d57e57006a29`
  - **Design & Thought Log:** [TASK-281-thoughts.md](../../../scratch/TASK-281-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-281-preparation-logs.zip](./TASK-281-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-281-logs.zip](./TASK-281-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-281-retro-logs.zip](./TASK-281-retro-logs.zip) (Optional)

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
Close the Scene Designer (`pacdesigner`) E2E test coverage gap exposed by `TASK-279` across all 8 `IMPLEMENTED` specifications under `docs/product/specs/dsn/` (57 Features, 242 Constraints; currently 22 covered, 1 implicit, 1 skipped, 218 uncovered). Systematically author or expand context-scoped Use Cases (`docs/product/usecases/dsn/UC-DSN-*.md`), modularize and extend `DesignerAppDriver`, implement compliant PySide6 E2E test suites (`tests/functional/e2e/pacdesigner/`), and classify every remaining feature and constraint in `docs/product/usecases/dsn/e2e_coverage.yaml` until `e2e-coverage --context dsn --only-uncovered` reports **0 uncovered items**.

### 2. Functional & Technical Acceptance Criteria
- [x] All 8 `DSN-*` specification domains (`DSN-SHELL`, `DSN-PROJECT-IO`, `DSN-PREVIEW-RUNNER`, `DSN-COMMAND-UNDO`, `DSN-HIERARCHY`, `DSN-INSPECTOR`, `DSN-CANVAS`, `DSN-LPC-SPRITE-CREATOR`) have complete E2E Use Case documentation under `docs/product/usecases/dsn/UC-DSN-*.md` following `usecase_template.md` (multi-scenario Action-State DSL tables).
- [x] Every implemented user-observable Feature and Constraint across all 8 `DSN-*` specs is verified by automated PySide6 E2E tests under `tests/functional/e2e/pacdesigner/` decorated with `@pytest.mark.e2e` and `@pytest.mark.usecase("UC-DSN-XXX")`.
- [x] `docs/product/usecases/dsn/e2e_coverage.yaml` accounts for 100% of `DSN-*` Features and Constraints with exact 5-char SHA hashes (`covered` for direct E2E verification, `implicit` with rationale for always-bootstrapped behaviors, and `skipped` with rationale strictly for pure low-level/unit-only invariants).
- [x] `poetry run python -m tools.ase_compliance e2e-coverage --context dsn --only-uncovered` reports **0 uncovered Features and 0 uncovered Constraints**, and `DOC-SPC-004` emits 0 errors and 0 warnings.
- [x] `DesignerAppDriver` is decomposed into modular domain helper/mixin modules under `tests/functional/e2e/pacdesigner/support/` so all E2E support and test modules stay compliant with `CDE-E2E-001..006` and `CDE-TST-011` (E2E test files $\le 400$ LOC, support modules $\le 500$ LOC).
- [x] **Scope Boundary & Defect Escalation Policy:** Default edits are strictly confined to `docs/product/usecases/dsn/` and `tests/functional/e2e/pacdesigner/` (no opportunistic refactors or new features in `src/`). If an E2E test uncovers a genuine defect in `pacdesigner`:
  - **Localized bug:** Fix minimally in `src/pacdesigner/` with a mirrored unit regression test (`CDE-TST-001`) and document in Section II (HOW).
  - **Architectural/large defect:** Annotate the failing E2E test with `@pytest.mark.xfail(strict=True, reason="Tracked in TASK-XXX")` and create a dedicated `BUG_FIX` task so `run_qa.py` stays green.
- [x] All E2E tests pass headlessly and in full QA (`poetry run python run_qa.py`) without native dialog hangs (`LL-IMP-003`) or `QTest` direct imports in test modules (`CDE-E2E-001`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (default scope is `docs/product/usecases/dsn/` and `tests/functional/e2e/pacdesigner/` only; `src/pacdesigner/` is touched only for minimal localized bug fixes uncovered during E2E execution).
- **Interface & API Changes:**
  - `DesignerAppDriver` (`tests/functional/e2e/pacdesigner/support/designer_driver.py`) remains the single Page Object facade exposed to E2E tests (`CDE-E2E-001`), composing domain-focused driver submodules under `tests/functional/e2e/pacdesigner/support/` (`shell_driver.py`, `hierarchy_driver.py`, `inspector_driver.py`, `canvas_driver.py`, `preview_driver.py`, `lpc_driver.py`).
  - All new driver methods enforce keyword-only arguments (`*`), invoke `self._pace(...)` + `QApplication.processEvents()`, and mock native `QFileDialog` / subprocess boundaries cleanly for headless CI (`LL-IMP-003`).
- **Design Decisions & Patterns:**
  - **Default E2E-Only Scope + Pragmatic Defect Escalation:** Do not perform opportunistic refactors or feature work in `src/` or non-E2E tests. If an E2E test exposes a real `pacdesigner` defect, apply a minimal targeted fix (+ mirrored unit regression test) for localized bugs, or defer larger architectural defects via `@pytest.mark.xfail(strict=True, reason="Tracked in TASK-XXX")` + a dedicated `BUG_FIX` task.
  - **Page Object Facade Composition (`CDE-E2E-001`):** Avoid bloating `designer_driver.py` beyond 500 LOC by extracting cohesive domain mixins/helpers in `WP1` before adding domain test suites.
  - **Strict Triage Discipline:** Only classify a constraint as `skipped` when it is genuinely non-observable at E2E level (e.g., internal YAML formatting or pure unit-level math invariants already verified in unit tests); only classify as `implicit` when unavoidably exercised by every E2E bootstrap (e.g., main window creation). All other implemented behaviors must be explicitly `covered`.
  - **One Work Package (or Two for Large Domains) per `DSN-*` Domain:** Each domain WP (`WP1`–`WP11`) updates/creates its `UC-DSN-*.md`, extends the relevant driver submodule, implements E2E tests ($\le 400$ LOC/file), updates `e2e_coverage.yaml` with verified hashes, and runs **all E2E tests** (`poetry run pytest tests/functional/e2e/pacdesigner/ -v`) + `poetry run python run_qa.py --preflight` before committing. Full `poetry run python run_qa.py` runs only once at the end in `WP12`.
- **Declarative Overrides & Behavior Suppression:** Not applicable (E2E tests drive real `pacdesigner` UI; only native OS file dialogs and external preview subprocesses are patched in test fixtures per `LL-IMP-003`).
- **Target Files & Work Packages:**
  - [x] **WP1: Driver Facade Modularization & Baseline Coverage Triage**
    - Support: Refactor `tests/functional/e2e/pacdesigner/support/designer_driver.py` into facade + domain mixins (`shell_driver.py`, `hierarchy_driver.py`, `inspector_driver.py`, `canvas_driver.py`, `preview_driver.py`, `lpc_driver.py`)
    - Docs: Audit all 242 `DSN-*` constraints and record legitimate `implicit`/`skipped` entries in `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Domain `DSN-SHELL` (3 Features, 12 Constraints)**
    - Docs: Create `docs/product/usecases/dsn/UC-DSN-008-shell-menus-toolbar-and-dock-layout.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Create `tests/functional/e2e/pacdesigner/test_e2e_shell_menus_and_toolbar.py`, extend `support/shell_driver.py`
    - Scope: `F-DSN-SHELL-001..003` (dockable workspace layout, menu bar hierarchy & action dispatch, main toolbar & quick actions)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Domain `DSN-PROJECT-IO` (6 Features, 24 Constraints)**
    - Docs: Expand `docs/product/usecases/dsn/UC-DSN-006-workspace-lifecycle-and-preview-staging.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Expand `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` (or add `test_e2e_project_io_persistence.py` to stay $\le 400$ LOC), extend `support/shell_driver.py`
    - Scope: `F-DSN-PROJECT-IO-001..006` (project root discovery, YAML save/reload, dirty-state/document context, workspace session persistence, per-scene guide/editor settings, staging & transient undo)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Domain `DSN-PREVIEW-RUNNER` (5 Features, 11 Constraints)**
    - Docs: Create `docs/product/usecases/dsn/UC-DSN-009-preview-runner-and-run-configuration.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Create `tests/functional/e2e/pacdesigner/test_e2e_preview_runner.py`, extend `support/preview_driver.py`
    - Scope: `F-DSN-PREVIEW-RUNNER-001..005` (Run Configuration Dialog, entrance/inventory/flag state injection, subprocess preview launch & isolation payload, exit suppression & UI chrome flags)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Domain `DSN-COMMAND-UNDO` (4 Features, 8 Constraints)**
    - Docs: Create `docs/product/usecases/dsn/UC-DSN-010-command-undo-redo-and-input-forwarding.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Create `tests/functional/e2e/pacdesigner/test_e2e_command_undo_and_forwarding.py`, extend `support/shell_driver.py` & `support/canvas_driver.py`
    - Scope: `F-DSN-COMMAND-UNDO-001..004` (atomic undo/redo stack, reversible hotspot lifecycle commands, atomic walkbox vertex insert/delete commands, window-level `Ctrl+Z`/`Ctrl+Y` forwarding from focused editors)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: Domain `DSN-HIERARCHY` (5 Features, 28 Constraints)**
    - Docs: Expand `UC-DSN-002` and create `docs/product/usecases/dsn/UC-DSN-011-hierarchy-navigation-creation-deletion-and-parallax.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Create `tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py`, extend `support/hierarchy_driver.py`
    - Scope: `F-DSN-HIERARCHY-001..003`, `005..006` (tree navigation & selection sync, granular updates, visibility toggles, entity creation/deletion lifecycle, parallax scenery layers tree integration)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP7: Domain `DSN-INSPECTOR` — Part A: Geometry, Polygon Table, Environment, Player & Parallax (7 Features)**
    - Docs: Create `docs/product/usecases/dsn/UC-DSN-012-inspector-geometry-environment-player-and-parallax.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Create `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py`, extend `support/inspector_driver.py`
    - Scope: `F-DSN-INSPECTOR-001..003`, `006`, `008..009`, `012` (context switching, walkbox/hotspot inspectors, polygon detail table & vertex manipulation, environment/audio, player/entrances, world bounds & parallax layer inspector)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP8: Domain `DSN-INSPECTOR` — Part B: Drawables, Components, Movement, Audio Emitter & Pickers (6 Features)**
    - Docs: Expand `docs/product/usecases/dsn/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Expand `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` and add `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py`, extend `support/inspector_driver.py`
    - Scope: `F-DSN-INSPECTOR-004..005`, `007`, `010..011`, `013` (unified component-composed drawing inspector, movement trajectory registry, scoped asset & audio pickers, component section registry, perspective scaling & bidirectional vertex selection sync, drawing audio emitter inspector)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP9: Domain `DSN-CANVAS` — Part A: Viewport, 3-Pane Rendering, Guides, Clipping & Parallax (9 Features)**
    - Docs: Create `docs/product/usecases/dsn/UC-DSN-013-canvas-viewport-panes-guides-and-parallax.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Create `tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py`, extend `support/canvas_driver.py`
    - Scope: `F-DSN-CANVAS-001..002`, `005..009`, `015..016` (viewport navigation/zoom/pan, Y-axis transform, static scenery/pivots/obstacles, movement trajectory guides, 3-mode guide visibility, `GamePane`, `GuidePane`, zoom-invariant handles & selection retention, 3-pane viewport clipping & parallax scrollbars)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP10: Domain `DSN-CANVAS` — Part B: Direct Manipulation Gizmos & Pins in `EditorPane` (7 Features)**
    - Docs: Expand `UC-DSN-001`/`UC-DSN-004`/`UC-DSN-005` and create `docs/product/usecases/dsn/UC-DSN-014-canvas-entity-pins-and-gizmo-manipulation.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Expand `test_e2e_walkbox_manipulation.py`, `test_e2e_editor_pane_manipulation.py`, `test_e2e_movement_editing.py`, and create `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py`, extend `support/canvas_driver.py`
    - Scope: `F-DSN-CANVAS-003..004`, `010..014` (walkbox & hotspot polygon/bbox direct manipulation, selection-exclusive `EditorPane` editing, drawable anchor & patrol/ellipse trajectory editing, hotspot walk-to pin, player spawn & scene entrance pins)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP11: Domain `DSN-LPC-SPRITE-CREATOR` (5 Features, 14 Constraints)**
    - Docs: Expand `docs/product/usecases/dsn/UC-DSN-007-lpc-sprite-creator-export-and-assignment.md`, update `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: Expand `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` (or add `test_e2e_lpc_sprite_creator_ui.py` to stay $\le 400$ LOC), extend `support/lpc_driver.py`
    - Scope: `F-DSN-LPC-SPRITE-CREATOR-001..005` (entry points & definition loading, 4-column layer/sub-layer/asset selection UI, body-type & animation-mode filtering, live animation preview, spritesheet & manifest export)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP12: Zero-Gap E2E Coverage Audit & Full Quality Gate**
    - Verification: `poetry run python -m tools.ase_compliance e2e-coverage --context dsn --only-uncovered` (must report 0 uncovered) + `poetry run python -m tools.ase_compliance check --rule CDE-E2E-001 --rule DOC-SPC-004` + `poetry run python run_qa.py` (Full QA run — executed once here at the end) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tests/functional/e2e/pacdesigner/support/designer_driver.py` | Test Support | 206 | -50 (refactor to facade) | Split into domain driver mixins in WP1 |
  | `tests/functional/e2e/pacdesigner/support/shell_driver.py` | Test Support | 0 (new) | ~180 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/support/hierarchy_driver.py` | Test Support | 0 (new) | ~150 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/support/inspector_driver.py` | Test Support | 0 (new) | ~250 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/support/canvas_driver.py` | Test Support | 0 (new) | ~250 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/support/preview_driver.py` | Test Support | 0 (new) | ~120 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/support/lpc_driver.py` | Test Support | 0 (new) | ~120 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/support/sandbox_fixture.py` | Test Support | 150 | ~60 | Keep ($\le 500$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` | E2E Test | 68 | ~80 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` | E2E Test | 184 | ~80 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` | E2E Test | 79 | ~100 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` | E2E Test | 65 | ~100 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py` | E2E Test | 112 | ~100 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` | E2E Test | 63 | ~150 | Keep ($\le 400$ LOC; split if >350) |
  | `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` | E2E Test | 88 | ~180 | Keep ($\le 400$ LOC; split if >350) |
  | `tests/functional/e2e/pacdesigner/test_e2e_shell_menus_and_toolbar.py` | E2E Test | 0 (new) | ~180 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_preview_runner.py` | E2E Test | 0 (new) | ~180 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_command_undo_and_forwarding.py` | E2E Test | 0 (new) | ~180 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py` | E2E Test | 0 (new) | ~220 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` | E2E Test | 0 (new) | ~260 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | E2E Test | 0 (new) | ~260 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py` | E2E Test | 0 (new) | ~260 | Keep ($\le 400$ LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py` | E2E Test | 0 (new) | ~260 | Keep ($\le 400$ LOC) |
- **ADR Reference:** None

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
- [x] **WP1: Driver Facade Modularization & Baseline Coverage Triage**
  - [NEW] [base_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/base_driver.py)
  - [NEW] [shell_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/shell_driver.py)
  - [NEW] [hierarchy_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/hierarchy_driver.py)
  - [NEW] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)
  - [NEW] [canvas_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/canvas_driver.py)
  - [NEW] [preview_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/preview_driver.py)
  - [NEW] [lpc_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/lpc_driver.py)
  - [MODIFY] [designer_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/designer_driver.py) (refactored to Page Object facade)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (triaged `F-DSN-PROJECT-IO-005-C-003` as `skipped` since status is `DRAFT`)

- [x] **WP2: Domain `DSN-SHELL` (3 Features, 12 Constraints)**
  - [NEW] [UC-DSN-008-shell-menus-toolbar-and-dock-layout.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-008-shell-menus-toolbar-and-dock-layout.md)
  - [NEW] [test_e2e_shell_menus_and_toolbar.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_shell_menus_and_toolbar.py)
  - [MODIFY] [shell_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/shell_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (3/3 Features, 12/12 Constraints covered for `DSN-SHELL`)
- [x] **WP3: Domain `DSN-PROJECT-IO` (6 Features, 24 Constraints) + Localized Bug Fix**
  - [MODIFY] [UC-DSN-006-workspace-lifecycle-and-preview-staging.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-006-workspace-lifecycle-and-preview-staging.md) (expanded Scenarios A–D)
  - [NEW] [test_e2e_project_io_persistence.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_project_io_persistence.py)
  - [MODIFY] [conftest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/conftest.py) (added 20s per-test `pytest_runtest_protocol` timeout watchdog)
  - [MODIFY] [shell_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/shell_driver.py)
  - [MODIFY] [disk_watcher.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/disk_watcher.py) (Option A bug fix: ignore events when unwatched + 1s cooldown on internal save)
  - [MODIFY] [workspace_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/workspace_coordinator.py) (added `suppress_next_disk_change()` + unwatch on `shutdown()`)
  - [MODIFY] [main_window_file_actions.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window_file_actions.py) (suppress disk watcher on `action_save_scene` / `action_save_as_scene`)
  - [NEW] [test_main_window_file_actions.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_main_window_file_actions.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (6/6 Features, 22 covered + 2 skipped of 24 Constraints for `DSN-PROJECT-IO`)
- [x] **WP4: Domain `DSN-PREVIEW-RUNNER` (5 Features, 11 Constraints)**
  - [NEW] [UC-DSN-009-preview-runner-and-run-configuration.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-009-preview-runner-and-run-configuration.md)
  - [NEW] [test_e2e_preview_runner.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_preview_runner.py)
  - [MODIFY] [preview_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/preview_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (5/5 Features, 11/11 Constraints covered for `DSN-PREVIEW-RUNNER`)
- [x] **WP5: Domain `DSN-COMMAND-UNDO` (4 Features, 8 Constraints)**
  - [NEW] [UC-DSN-010-command-undo-redo-and-input-forwarding.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-010-command-undo-redo-and-input-forwarding.md)
  - [NEW] [test_e2e_command_undo_and_forwarding.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_command_undo_and_forwarding.py)
  - [MODIFY] [shell_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/shell_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (4/4 Features, 8/8 Constraints covered for `DSN-COMMAND-UNDO`)
- [x] **WP6: Domain `DSN-HIERARCHY` (5 Features, 28 Constraints)**
  - [NEW] [UC-DSN-011-hierarchy-navigation-creation-deletion-and-parallax.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-011-hierarchy-navigation-creation-deletion-and-parallax.md)
  - [NEW] [test_e2e_hierarchy_lifecycle_and_parallax.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py)
  - [MODIFY] [hierarchy_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/hierarchy_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (5/5 Features, 28/28 Constraints covered for `DSN-HIERARCHY`)
- [x] **WP7: Domain `DSN-INSPECTOR` — Part A (7 Features)**
  - [NEW] [UC-DSN-012-inspector-geometry-environment-player-and-parallax.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-012-inspector-geometry-environment-player-and-parallax.md)
  - [NEW] [test_e2e_inspector_geometry_and_scene.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py)
  - [MODIFY] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (covered 17 `DSN-INSPECTOR` Part A constraints)
- [x] **WP8: Domain `DSN-INSPECTOR` — Part B (6 Features)**
  - [MODIFY] [UC-DSN-003-property-inspector-editing-and-component-lifecycle.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md) (added Scenarios D–F)
  - [NEW] [test_e2e_inspector_drawables_and_components.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py)
  - [MODIFY] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (13/13 Features, 43 covered + 2 skipped of 45 Constraints for `DSN-INSPECTOR`)
- [x] **WP9: Domain `DSN-CANVAS` — Part A (9 Features)**
  - [NEW] [UC-DSN-013-canvas-viewport-panes-guides-and-parallax.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-013-canvas-viewport-panes-guides-and-parallax.md)
  - [NEW] [test_e2e_canvas_viewport_and_guides.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py)
  - [MODIFY] [canvas_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/canvas_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (covered `F-DSN-CANVAS-001..002`, `005..009`, `015..016`)
- [x] **WP10: Domain `DSN-CANVAS` — Part B (7 Features)**
  - [NEW] [UC-DSN-014-canvas-entity-pins-and-gizmo-manipulation.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-014-canvas-entity-pins-and-gizmo-manipulation.md)
  - [NEW] [test_e2e_canvas_pins_and_gizmos.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py)
  - [MODIFY] [canvas_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/canvas_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (16/16 Features, 100/100 Constraints covered for `DSN-CANVAS`)
- [x] **WP11: Domain `DSN-LPC-SPRITE-CREATOR` (5 Features, 14 Constraints)**
  - [MODIFY] [UC-DSN-007-lpc-sprite-creator-export-and-assignment.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-007-lpc-sprite-creator-export-and-assignment.md) (added Scenarios B–C)
  - [NEW] [test_e2e_lpc_sprite_creator_ui.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_lpc_sprite_creator_ui.py)
  - [MODIFY] [lpc_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/lpc_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml) (5/5 Features, 14/14 Constraints covered for `DSN-LPC-SPRITE-CREATOR`)

### 3. Execution Log / Notes
- **WP1:** Modularized `DesignerAppDriver` into `BaseDriver` + 6 domain mixins (`ShellDriverMixin`, `HierarchyDriverMixin`, `InspectorDriverMixin`, `CanvasDriverMixin`, `PreviewDriverMixin`, `LpcDriverMixin`). Verified 7/7 E2E tests pass (1.55s) and `run_qa.py --preflight` passes. Triaged `F-DSN-PROJECT-IO-005-C-003` (`DRAFT`) into `skipped`.
- **WP2:** Implemented `UC-DSN-008` and `test_e2e_shell_menus_and_toolbar.py` covering `DSN-SHELL` (3/3 features, 12/12 constraints). Verified 10/10 E2E tests pass (1.86s) and `run_qa.py --preflight` passes.
- **WP3:** Implemented `UC-DSN-006` Scenarios B–D (`test_e2e_project_io_persistence.py`) covering `DSN-PROJECT-IO` (6/6 features, 22 covered / 2 skipped). Uncovered and fixed a localized bug under Option A where `MainWindowFileActions.action_save_scene` did not suppress `DiskChangeWatcher`, causing duplicate Windows `QFileSystemWatcher` events to pop `QMessageBox.question` during teardown; added a 20s per-test timeout watchdog in `conftest.py` and mirrored unit tests in `test_main_window_file_actions.py`. Verified 15/15 unit+E2E tests pass (2.15s) and `run_qa.py --preflight` passes.
- **WP4:** Implemented `UC-DSN-009` and `test_e2e_preview_runner.py` covering `DSN-PREVIEW-RUNNER` (5/5 features, 11/11 constraints). Verified 15/15 E2E tests pass (2.79s) and `run_qa.py --preflight` passes.
- **WP5:** Implemented `UC-DSN-010` and `test_e2e_command_undo_and_forwarding.py` covering `DSN-COMMAND-UNDO` (4/4 features, 8/8 constraints). Verified 18/18 E2E tests pass (2.71s) and `run_qa.py --preflight` passes.
- **WP6:** Implemented `UC-DSN-011` and `test_e2e_hierarchy_lifecycle_and_parallax.py` covering `DSN-HIERARCHY` (5/5 features, 28/28 constraints). Verified 21/21 E2E tests pass (3.30s) and `run_qa.py --preflight` passes.
- **WP7:** Implemented `UC-DSN-012` and `test_e2e_inspector_geometry_and_scene.py` covering `DSN-INSPECTOR` Part A (17 constraints). Verified 24/24 E2E tests pass (3.79s) and `run_qa.py --preflight` passes.
- **WP8:** Expanded `UC-DSN-003` (Scenarios D–F) and created `test_e2e_inspector_drawables_and_components.py` covering `DSN-INSPECTOR` Part B (all 13/13 features, 43 covered + 2 skipped of 45 constraints). Verified 27/27 E2E tests pass (4.27s) and `run_qa.py --preflight` passes.
- **WP9:** Implemented `UC-DSN-013` and `test_e2e_canvas_viewport_and_guides.py` covering `DSN-CANVAS` Part A (`F-DSN-CANVAS-001..002`, `005..009`, `015..016`). Verified 31/31 E2E tests pass (5.03s) and `run_qa.py --preflight` passes.
- **WP10:** Implemented `UC-DSN-014` and `test_e2e_canvas_pins_and_gizmos.py` covering `DSN-CANVAS` Part B (`F-DSN-CANVAS-003`, `010..014`; 16/16 features, 100/100 constraints). Verified 34/34 E2E tests pass (6.55s) and `run_qa.py --preflight` passes.
- **WP11:** Expanded `UC-DSN-007` (Scenarios B–C) and created `test_e2e_lpc_sprite_creator_ui.py` covering `DSN-LPC-SPRITE-CREATOR` (5/5 features, 14/14 constraints). Verified 36/36 E2E tests pass (5.63s) and `run_qa.py --preflight` passes.
- **WP12:** Verified `e2e-coverage --context dsn --only-uncovered` reports **0 uncovered/partial items** across all 8 `DSN-*` specs (57/57 features, 238 covered + 4 skipped of 242 constraints), `CDE-E2E-001` & `DOC-SPC-004` pass with 0 violations, and full `poetry run python run_qa.py` passes all 14 checks (70.55s).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests:** `poetry run pytest tests/functional/e2e/pacdesigner/ -v` (36/36 E2E tests passed)
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py` (all 14 checks passed in 70.55s)

### 2. Compliance Check
- [x] Layer boundaries are respected (`CDE-E2E-001`, `DOC-SPC-004` 0 violations).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
E2E Coverage Report (context: dsn)
========================================================================
Spec Document              | Features (Cov/Part/Imp/Skip/Unc) | Constraints (Cov/Imp/Skip/Unc)
------------------------------------------------------------------------
DSN-CANVAS                 | 16/0/0/0/0 (of 16)               | 100/0/0/0 (of 100)
DSN-COMMAND-UNDO           | 4/0/0/0/0 (of 4)                 | 8/0/0/0 (of 8)
DSN-HIERARCHY              | 5/0/0/0/0 (of 5)                 | 28/0/0/0 (of 28)
DSN-INSPECTOR              | 13/0/0/0/0 (of 13)               | 43/0/2/0 (of 45)
DSN-LPC-SPRITE-CREATOR     | 5/0/0/0/0 (of 5)                 | 14/0/0/0 (of 14)
DSN-PREVIEW-RUNNER         | 5/0/0/0/0 (of 5)                 | 11/0/0/0 (of 11)
DSN-PROJECT-IO             | 6/0/0/0/0 (of 6)                 | 22/0/2/0 (of 24)
DSN-SHELL                  | 3/0/0/0/0 (of 3)                 | 12/0/0/0 (of 12)

Uncovered / Partial Items (0):
[PASS] 0 violations found (1 rules) in 13.579s.

========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (70.55s elapsed)
  [PASS]  Ruff Format Check (Framework) (0.28s)
  [PASS]  Ruff Lint Check (Framework) (0.28s)
  [PASS]  Pyright Type Check (Framework) (35.44s)
  [PASS]  ASE Static Compliance Check (29.19s)
  [PASS]  Pytest Functional (Framework) (58.78s)
  [PASS]  Pytest E2E (Scene Designer) (9.21s)
  [PASS]  Pytest Tools (32.12s)
  [PASS]  Pytest Repository Scripts (16.19s)
  [PASS]  Pytest Agent Skills (67.51s)
  [PASS]  Ruff Format Check (Demo Game) (0.22s)
  [PASS]  Ruff Lint Check (Demo Game) (0.22s)
  [PASS]  Pyright Type Check (Demo Game) (7.18s)
  [PASS]  Pytest Functional (Demo Game) (17.85s)
  [PASS]  Pytest Compliance (Demo Game) (11.67s)
  All checks passed!
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 13 user turns / 345 agent steps
- **Phases (Tools & Turns):** Prep: 54 tools (9 user turns) | Impl: 516 tools (4 user turns)
- **Orientation Overhead:** Impl Orient: 12 calls (before first code edit) | Prep Orient: 54 calls
- **Total Tool Invocations:** 570
- **Top Tools:** `edit_file`: 166 (29.1%), `read_file`: 117 (20.5%), `run_command`: 108 (18.9%), `call_mcp_tool`: 90 (15.8%), `update_focus`: 38 (6.7%)
- **Code Churn:** +3714 / -1197 lines (Net: +2517, Total: 4911 across 36 files)
- **Read-to-Write Ratio:** 1.80 | **AST-to-View Ratio:** 0.77 | **Targeted Inspection Ratio:** 0.78

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `e2e_coverage.yaml` (4 views): `c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'e2e_coverage.yaml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (12 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (21 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Added a 20s per-test timeout watchdog in `tests/functional/e2e/pacdesigner/conftest.py` to prevent hung Qt event loops from stalling CI/agent runs.
- Suppressed `DiskChangeWatcher` in `MainWindowFileActions.action_save_scene` / `action_save_as_scene` to prevent duplicate Windows `QFileSystemWatcher` events from popping `QMessageBox.question` during headless teardown.
- Use `not widget.isHidden()` rather than `widget.isVisible()` in headless Qt E2E assertions when `MainWindow` is not explicitly `show()`n.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-281-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

