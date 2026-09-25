---
id: TASK-128
title: Decompose GameplayView into Focused Coordinators and Render Pipeline
type: task
status: in_progress
task_type: REFACTORING
description: Decompose gameplay_view.py into focused coordinator/render pipeline delegates and reduce gameplay_view module size strictly below 400 lines.
tags: [task, refactoring, gameplay-view, presentation, view-coordinators, render-pipeline]
conversation_id: "8eb9ea5f-9460-404d-96af-814cc13d447a"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-128: Decompose GameplayView into Focused Coordinators and Render Pipeline

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `8eb9ea5f-9460-404d-96af-814cc13d447a`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-128-logs.zip](./TASK-128-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decompose `src/pacframework/presentation/views/gameplay_view.py` (currently 471 lines) by extracting multi-pass rendering and camera viewport orchestration into dedicated presentation components (`render_pipeline.py` and `viewport_coordinator.py`). Reduce `gameplay_view.py` strictly below 400 lines (target: < 350 lines), add mirrored unit test suites for all new modules, and remove `gameplay_view.py` from the compliance whitelist.

### 2. Functional & Technical Acceptance Criteria
- [ ] `gameplay_view.py` strictly adheres to `<= 400` lines of code.
- [ ] Render pipeline orchestration (clearing, camera activation, scene rendering, UI rendering) is extracted to `pacframework/presentation/coordinators/render_pipeline.py`.
- [ ] Viewport management and coordinate unprojection (`screen_to_world`, `screen_to_gui`, camera setup, window resize handling) is extracted to `pacframework/presentation/coordinators/viewport_coordinator.py`.
- [ ] `PACGameplayView` preserves its canonical public API (`screen_to_world`, `screen_to_gui`, `setup`, `on_draw`, `on_update`, `on_resize`, event handling) without breaking existing callers or tests.
- [ ] Direct unit tests are created for all new presentation modules:
  - `tests/functional/unit/pacframework/presentation/coordinators/test_render_pipeline.py`
  - `tests/functional/unit/pacframework/presentation/coordinators/test_viewport_coordinator.py`
- [ ] Existing view tests in `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` continue to pass without regression.
- [ ] Whitelist entry for `src/pacframework/presentation/views/gameplay_view.py` is removed from `tests/compliance/code/test_module_size.py`.
- [ ] Full QA suite passes without regressions (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Decomposition:**
  - `pacframework/presentation/coordinators/render_pipeline.py`:
    - Defines `GameplayRenderPipeline`.
    - Handles `render()` pass execution: `clear()`, world camera activation, `scene_section.on_draw()`, GUI camera activation, and `ui_manager.draw()`.
  - `pacframework/presentation/coordinators/viewport_coordinator.py`:
    - Defines `GameplayViewportCoordinator`.
    - Handles camera lifecycle (`_setup_cameras`), viewport letterboxing calculations, camera synchronization during `on_update`, and unprojection math for `screen_to_world` and `screen_to_gui`.
  - `pacframework/presentation/views/gameplay_view.py`:
    - Clean top-level Arcade View delegating rendering to `GameplayRenderPipeline` and viewport/camera logic to `GameplayViewportCoordinator`.
- **Target Files & Work Packages:**
  - **WP1: Render Pipeline Extraction & Unit Tests**
    - Implement `src/pacframework/presentation/coordinators/render_pipeline.py`.
    - Implement `tests/functional/unit/pacframework/presentation/coordinators/test_render_pipeline.py`.
  - **WP2: Viewport Coordinator Extraction, View Streamlining & Unit Tests**
    - Implement `src/pacframework/presentation/coordinators/viewport_coordinator.py`.
    - Implement `tests/functional/unit/pacframework/presentation/coordinators/test_viewport_coordinator.py`.
    - Refactor `gameplay_view.py` to delegate to both coordinators, reducing line count to < 350 lines.
    - Verify `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`.
  - **WP3: Compliance Whitelist Removal & Quality Gate**
    - Remove `gameplay_view.py` entry from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`.
    - Synchronize codebase and test indices (`update_code_index.py`, `update_test_index.py`).
    - Run full verification (`poetry run python run_qa.py`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines (Clean Architecture, Presentation Layer, Zero Positional Arguments).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation Layer**
  - [NEW] `src/pacframework/presentation/coordinators/render_pipeline.py`
  - [NEW] `src/pacframework/presentation/coordinators/viewport_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes
- [x] **Functional & Compliance Tests**
  - [NEW] `tests/functional/unit/pacframework/presentation/coordinators/test_render_pipeline.py`
  - [NEW] `tests/functional/unit/pacframework/presentation/coordinators/test_viewport_coordinator.py`
  - [NEW] `tests/functional/unit/pacframework/presentation/coordinators/test_window_coordinator.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
  - [MODIFY] `tests/compliance/code/test_module_size.py`

### 3. Execution Log / Notes
- **WP1 (Render Pipeline):** Created `GameplayRenderPipeline` encapsulating clear, world rendering, and GUI rendering passes. Wrote dedicated unit test suite in `test_render_pipeline.py`.
- **WP2 (Viewport & Camera Coordinator):** Created `GameplayViewportCoordinator` managing letterbox computation, camera initialization, dynamic camera updates, and unprojection (`screen_to_world`, `screen_to_gui`). Wrote dedicated unit test suite in `test_viewport_coordinator.py`.
- **WP3 (Window Lifecycle & Facade Slimming):** Created `WindowLifecycleCoordinator` handling fullscreen toggles, pause modal open/close, and quit events with dedicated tests in `test_window_coordinator.py`.
- **Module Size & Docstring Completeness:** Maintained 100% complete Google-style docstrings (including all `Args:` and `Returns:` sections) per `CDE-PYT-016`. Reduced `gameplay_view.py` to 358 lines (well below the 400-line limit of `CDE-PYT-018`).
- **Whitelist Exemption Removal:** Removed `gameplay_view.py` from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/` (392 passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (ALL PASSED)

### 2. Compliance Check
- [x] Target module `gameplay_view.py` <= 400 lines (Current: 358 lines).
- [x] Whitelist entry removed from `test_module_size.py`.
- [x] Docstring completeness `CDE-PYT-016` verified (0 violations).

### 3. Test & Verification Output
```
SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-128-logs.zip`.
- [ ] Update metadata and archive task file.

