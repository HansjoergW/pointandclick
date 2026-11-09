---
id: TASK-240
title: consolidate-artificially-fragmented-modules
type: task
status: validating
task_type: REFACTORING
description: "Task TASK-240: Consolidate artificially fragmented micro-modules identified in TASK-237 audit into cohesive, single-responsibility modules under the modernized tiered sizing thresholds."
tags: [task, refactoring, consolidation, module_size, clean_architecture]
---

# TASK-240: Consolidate Artificially Fragmented Modules

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None (Internal Architectural Consolidation)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `7106edec-8343-42a7-a349-71a351662568`
  - **Implementation Conversation ID:** `7106edec-8343-42a7-a349-71a351662568`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-240-preparation-logs.zip](./TASK-240-preparation-logs.zip)
    - Implementation Logs: [TASK-240-logs.zip](./TASK-240-logs.zip)
    - Retrospective Logs: [TASK-240-retro-logs.zip](./TASK-240-retro-logs.zip)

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
Consolidate micro-modules and artificial helper files that were splintered across earlier tasks solely to satisfy the legacy 400 LOC ceiling. With TASK-237's tiered sizing policy now in effect ($\le 500$ LOC normal green zone, $500$–$800$ LOC advisory zone), these related components can be re-merged into cohesive, single-responsibility modules. This eliminates unnecessary module indirection, reduces import hopping, and simplifies codebase mental models without violating single responsibility principles.

### 2. Functional & Technical Acceptance Criteria
- [x] **Consolidation 1 (Gameplay View Render Pipeline):**
  - `src/pacframework/presentation/views/gameplay_view_render_pipeline.py` (40 LOC) merged back into `gameplay_view.py`.
  - Consolidated `gameplay_view.py` remains in the green zone ($\le 500$ LOC, target ~410 LOC).
  - Obsolete pipeline module removed; all callers/imports updated cleanly.
- [x] **Consolidation 2 (Engine Configuration Primitives):**
  - Tiny config dataclasses (`resolution.py`, `window.py`, `controls_config.py`, `gameplay_config.py`, `i18n_config.py`, `audio_config.py`, each 11–28 LOC) consolidated into `src/pacframework/core/engine/game_config.py`.
  - Consolidated `game_config.py` remains in the green zone ($\le 500$ LOC, target ~370 LOC).
  - Package exports in `src/pacframework/core/engine/__init__.py` updated and verified.
- [x] **Consolidation 3 (PacDesigner Canvaspane Registries):**
  - Splintered registry modules (`drawing_registry.py`, `movement_registry.py`, `protocols.py`, `bootstrap.py`, each 37–54 LOC) consolidated into `src/pacdesigner/canvaspane/registries/registries.py`.
  - Obsolete micro-files removed and callers redirected cleanly.
- [x] **Test & Index Synchronization:**
  - Corresponding unit tests mirrored and consolidated.
  - Architectural module map (`module_map.md`), code index (`code_index.json`), and test index (`test_index.json`) synchronized and green.
- [x] **Quality Gate:**
  - `poetry run python run_qa.py --preflight` passes with 0 errors.
  - Targeted unit tests pass.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Work Packages:**
  - **WP1: Gameplay View Render Pipeline Consolidation**
    - Source: Merge `src/pacframework/presentation/views/gameplay_view_render_pipeline.py` into `src/pacframework/presentation/views/gameplay_view.py`.
    - Tests: `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`.
    - Delete: `gameplay_view_render_pipeline.py` and its separate test file if redundant.
  - **WP2: Engine Configuration Subsystem Consolidation**
    - Source: Merge `resolution.py`, `window.py`, `controls_config.py`, `gameplay_config.py`, `i18n_config.py`, `audio_config.py` into `src/pacframework/core/engine/game_config.py`.
    - Update exports: `src/pacframework/core/engine/__init__.py`.
    - Tests: Consolidate individual config tests into `tests/functional/unit/pacframework/core/engine/test_game_config.py`.
    - Delete obsolete micro-modules under `src/` and `tests/`.
  - **WP3: PacDesigner Canvaspane Registries Consolidation**
    - Source: Consolidate `drawing_registry.py`, `movement_registry.py`, `protocols.py`, `bootstrap.py` into `src/pacdesigner/canvaspane/registries/registries.py` (or keep bootstrap as entrypoint).
    - Tests: Consolidate mirrored unit tests under `tests/functional/unit/pacdesigner/canvaspane/registries/`.
  - **WP4: Index Synchronization & Quality Gate**
    - Run `update_module_map.py`, `update_code_index.py`, `update_test_index.py`.
    - Verify with `ase-compliance check` and `run_qa.py --preflight`.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/presentation/views/gameplay_view.py` | Source | 370 | +40 | Merge pipeline (yields ~410 LOC, green zone $\le 500$) |
  | `src/pacframework/presentation/views/gameplay_view_render_pipeline.py` | Source | 40 | -40 | Delete after merge |
  | `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` | Test | 333 | +35 | Incorporate pipeline tests (yields ~368 LOC, green zone $\le 500$) |
  | `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py` | Test | 40 | -40 | Delete after merge |
  | `src/pacframework/core/engine/game_config.py` | Source | 254 | +115 | Merge config models (yields ~369 LOC, green zone $\le 500$) |
  | `src/pacframework/core/engine/*_config.py` (6 files: `resolution`, `window`, `controls`, `gameplay`, `i18n`, `audio`) | Source | 117 | -117 | Delete after merge |
  | `tests/functional/unit/pacframework/core/engine/test_game_config.py` | Test | 164 | +140 | Merge micro-config tests (yields ~304 LOC, green zone $\le 500$) |
  | `tests/functional/unit/pacframework/core/engine/test_*_config.py` (6 test files) | Test | 195 | -195 | Delete after merge |
  | `src/pacdesigner/canvaspane/registries/registries.py` | Source | 0 | +190 | New consolidated module (~190 LOC, green zone $\le 500$) |
  | `src/pacdesigner/canvaspane/registries/*.py` (4 files: `drawing_registry`, `movement_registry`, `protocols`, `bootstrap`) | Source | 194 | -194 | Consolidate into `registries.py` |
  | `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py` | Test | 0 | +180 | Consolidated registry test file (~180 LOC, green zone $\le 500$) |
  | `tests/functional/unit/pacdesigner/canvaspane/registries/test_*_registry.py` (2 test files) | Test | 185 | -185 | Delete after merge into `test_registries.py` |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Gameplay View**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
  - [DELETE] `src/pacframework/presentation/views/gameplay_view_render_pipeline.py`
- [x] **Component: Engine Config**
  - [MODIFY] `src/pacframework/core/engine/game_config.py`
  - [MODIFY] `src/pacframework/core/engine/__init__.py`
  - [DELETE] `src/pacframework/core/engine/resolution.py`
  - [DELETE] `src/pacframework/core/engine/window.py`
  - [DELETE] `src/pacframework/core/engine/controls_config.py`
  - [DELETE] `src/pacframework/core/engine/gameplay_config.py`
  - [DELETE] `src/pacframework/core/engine/i18n_config.py`
  - [DELETE] `src/pacframework/core/engine/audio_config.py`
- [x] **Component: Canvaspane Registries**
  - [NEW] `src/pacdesigner/canvaspane/registries/registries.py`
  - [DELETE] `src/pacdesigner/canvaspane/registries/drawing_registry.py`
  - [DELETE] `src/pacdesigner/canvaspane/registries/movement_registry.py`
  - [DELETE] `src/pacdesigner/canvaspane/registries/protocols.py`
  - [DELETE] `src/pacdesigner/canvaspane/registries/bootstrap.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
  - [DELETE] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py`
  - [x] `tests/functional/unit/pacframework/core/engine/test_game_config.py`
  - [DELETE] `tests/functional/unit/pacframework/core/engine/test_resolution.py`
  - [DELETE] `tests/functional/unit/pacframework/core/engine/test_window.py`
  - [DELETE] `tests/functional/unit/pacframework/core/engine/test_controls_config.py`
  - [DELETE] `tests/functional/unit/pacframework/core/engine/test_gameplay_config.py`
  - [DELETE] `tests/functional/unit/pacframework/core/engine/test_i18n_config.py`
  - [DELETE] `tests/functional/unit/pacframework/core/engine/test_audio_config.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py`
  - [DELETE] `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_registry.py`
  - [DELETE] `tests/functional/unit/pacdesigner/canvaspane/registries/test_movement_registry.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Merged `GameplayRenderPipeline` into `PACGameplayView.on_draw()` in `src/pacframework/presentation/views/gameplay_view.py`. Removed `src/pacframework/presentation/views/gameplay_view_render_pipeline.py`. Consolidated tests into `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` and deleted obsolete test file. Preflight static check passed (Ruff, Pyright, ASE static compliance). Line count of `gameplay_view.py` is 380 LOC (well within green zone $\le 500$ LOC).
- **WP2 Completed:** Consolidated config dataclasses (`ResolutionConfig`, `WindowConfig`, `ControlsConfig`, `GameplayConfig`, `I18nConfig`, `AudioConfig`) directly into `src/pacframework/core/engine/game_config.py`. Updated `src/pacframework/core/engine/__init__.py`. Deleted the 6 micro-module files. Consolidated unit tests into `tests/functional/unit/pacframework/core/engine/test_game_config.py` and deleted obsolete micro test files. Updated all test suites importing these configs. Preflight static check passed (0 errors) and targeted unit tests passed (13/13). Line count of `game_config.py` is 341 LOC (green zone $\le 500$ LOC).
- **WP3 Completed:** Consolidated canvaspane registries (`drawing_registry.py`, `movement_registry.py`, `protocols.py`, `bootstrap.py`) into `src/pacdesigner/canvaspane/registries/registries.py`. Re-exported public symbols cleanly in `src/pacdesigner/canvaspane/registries/__init__.py`. Consolidated unit tests into `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py`. Updated callers in `projection_builder.py`, `drawable_projection.py`, and `drawing_strategies.py`. Preflight static check passed (0 errors) and all canvaspane functional tests passed (97/97). Line count of `registries.py` is 209 LOC (green zone $\le 500$ LOC).
- **WP4 Completed:** Synchronized architectural indices (`module_map.md`, `code_index.json`, `test_index.json`). Verified static compliance via `run_qa.py --preflight` (0 errors) and `tools.ase_compliance.cli check` on framework and designer packages (0 errors). Executed all consolidated test suites (`test_game_config.py`, `test_registries.py`, `test_gameplay_view.py` on_draw tests, and all PacDesigner E2E tests), passing with 100% success.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Full QA Suite:** `poetry run python run_qa.py` (PASS - 14/14 checks passed, 100% green)
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/engine/test_game_config.py tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py` (22 passed)
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight` (PASS - 0 errors across Framework and Demo Game)
- [x] **Compliance Checks:** `poetry run python -m tools.ase_compliance.cli check src/pacframework/ src/pacdesigner/` (PASS - 0 violations across 19 rules)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] All consolidated modules stay strictly $\le 500$ LOC (green zone: `gameplay_view.py` 380 LOC, `game_config.py` 341 LOC, `registries.py` 209 LOC).
- [x] No circular imports or dynamic import workarounds.

### 3. Test & Verification Output
```bash
$ poetry run python run_qa.py
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
========================================================================
  SUMMARY (137.42s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:**
- **Tool Distribution:**
- **Code Churn:**

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:**
- **Inspection Loops:**

### 3. Detected Recurrences & Lessons Evaluated

### 4. Actionable Lessons Learned for Repository
- Re-consolidating micro-models and helper files to leverage the tiered module sizing threshold ($\le 500$ LOC green zone) cleanly reduces import hops and simplifies project structure with zero regressions.
- Updating public symbols in relocated packages requires syncing the docstring audit cache (`scripts/audit_docstrings.py --update`) to maintain compliance with `CDE-PYT-016`.

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-240-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
