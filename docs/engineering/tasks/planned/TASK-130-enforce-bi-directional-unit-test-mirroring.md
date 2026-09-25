---
id: TASK-130
title: Enforce Bi-Directional Unit Test Mirroring Across Source Tree
type: task
status: under_review
task_type: FEATURE_IMPLEMENTATION
description: Enforce bi-directional unit test mirroring and complete missing dedicated unit test modules across pacframework core and presentation packages.
tags: [task, compliance, testing, unit-tests, mirrored-structure, test-coverage]
conversation_id: "c74f456e-131d-4864-b872-a14edcdb267a"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/test_structure_guideline.md
---

# TASK-130: Enforce Bi-Directional Unit Test Mirroring Across Source Tree

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c74f456e-131d-4864-b872-a14edcdb267a`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-130-logs.zip](./TASK-130-logs.zip) (Created during archiving)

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
Establish strict bi-directional unit test mirroring in the codebase compliance rules: every non-entrypoint Python source module under `src/pacframework/` must have a corresponding dedicated unit test file under `tests/functional/unit/` (e.g. `src/.../foo.py` -> `tests/functional/unit/.../test_foo.py`). Update test structure guidelines, implement the automated compliance check, and add missing dedicated unit tests for all 25 unmirrored source modules across the engine.

### 2. Functional & Technical Acceptance Criteria
- [ ] Compliance rule `CDE-TST-001` in `docs/engineering/guidelines/code/test_structure_guideline.md` is updated to require bi-directional mirroring with `CDE-TST-001-C-02`.
- [ ] Automated compliance check in `tests/compliance/code/test_test_structure.py` validates that all source modules under `src/pacframework/` have a corresponding unit test module (exemptions: `__init__.py`).
- [ ] Dedicated unit tests are created for all 25 identified unmirrored modules across navigation, engine configs, data models, presentation, and rendering subsystems.
- [ ] **No Duplicate / Redundant Unit Tests:** When dedicated unit tests are established for sub-modules (e.g. `test_asset_config.py`, `test_i18n_config.py`, `test_astar.py`), any tests in parent test files (e.g. `test_game_config.py`, `test_pathfinding.py`) that exclusively test isolated sub-module internals are relocated to the dedicated module and cleanly cleaned up from the parent module. Parent test files retain only aggregation, orchestration, and integration concerns.
- [ ] All new unit tests adhere to standard guidelines (keyword-only calls where applicable, canonical object construction, zero `hasattr`/`getattr` defensive fallbacks, headless execution).
- [ ] Test index is synchronized and passes all verification gates (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Compliance Rule Evolution (`CDE-TST-001`):**
  - Add checklist verification `CDE-TST-001-C-02: Verify every source module in src/pacframework/ has a matching test_<module>[_<subcase>].py under tests/functional/unit/`.
  - Exemption Policy: Only `__init__.py` files are exempt. All implementation modules, data models, configuration models, and presentation controllers require a dedicated unit test file.
- **Deduplication & Test Separation Policy:**
  - Dedicated mirrored unit test modules focus strictly on the unit contract of their counterpart source file (field validation, edge cases, error handling, algorithms).
  - Parent/orchestrator test files (like `test_game_config.py`) must be trimmed of redundant unit tests that solely test child dataclasses/models, focusing instead on top-level assembly.
- **Target Files & Work Packages:**
  - **WP1: Guideline & Compliance Check Update**
    - Update `docs/engineering/guidelines/code/test_structure_guideline.md` (Checklist item `CDE-TST-001-C-02`).
    - Implement `test_source_modules_have_mirrored_unit_tests()` in `tests/compliance/code/test_test_structure.py`.
  - **WP2: Navigation & Algorithmic Unit Tests (2 modules)**
    - `src/pacframework/core/navigation/astar.py` -> `tests/functional/unit/pacframework/core/navigation/test_astar.py`
    - `src/pacframework/core/navigation/visibility_graph.py` -> `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py`
  - **WP3: Engine Configuration & Deserialization Unit Tests (8 modules)**
    - `src/pacframework/core/engine/asset_config.py` -> `tests/functional/unit/pacframework/core/engine/test_asset_config.py`
    - `src/pacframework/core/engine/audio_config.py` -> `tests/functional/unit/pacframework/core/engine/test_audio_config.py`
    - `src/pacframework/core/engine/controls_config.py` -> `tests/functional/unit/pacframework/core/engine/test_controls_config.py`
    - `src/pacframework/core/engine/gameplay_config.py` -> `tests/functional/unit/pacframework/core/engine/test_gameplay_config.py`
    - `src/pacframework/core/engine/i18n_config.py` -> `tests/functional/unit/pacframework/core/engine/test_i18n_config.py`
    - `src/pacframework/core/engine/resolution.py` -> `tests/functional/unit/pacframework/core/engine/test_resolution.py`
    - `src/pacframework/core/engine/window.py` -> `tests/functional/unit/pacframework/core/engine/test_window.py`
    - `src/pacframework/core/json/registry_deserializer.py` -> `tests/functional/unit/pacframework/core/json/test_registry_deserializer.py`
  - **WP4: Data & Domain Models Unit Tests (8 modules)**
    - `src/pacframework/core/assets/models.py` -> `tests/functional/unit/pacframework/core/assets/test_models.py`
    - `src/pacframework/core/audio/models.py` -> `tests/functional/unit/pacframework/core/audio/test_models.py`
    - `src/pacframework/core/i18n/models.py` -> `tests/functional/unit/pacframework/core/i18n/test_models.py`
    - `src/pacframework/core/interactions/models.py` -> `tests/functional/unit/pacframework/core/interactions/test_models.py`
    - `src/pacframework/core/inventory/models.py` -> `tests/functional/unit/pacframework/core/inventory/test_models.py`
    - `src/pacframework/core/narrative/cutscenes/models.py` -> `tests/functional/unit/pacframework/core/narrative/cutscenes/test_models.py`
    - `src/pacframework/presentation/ui/models.py` -> `tests/functional/unit/pacframework/presentation/ui/test_models.py`
    - `src/pacframework/rendering/animation/models.py` -> `tests/functional/unit/pacframework/rendering/animation/test_models.py`
  - **WP5: Presentation, Cutscene Handlers & Rendering Unit Tests (7 modules)**
    - `src/pacframework/core/registries/cutscene_handlers.py` -> `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py`
    - `src/pacframework/presentation/camera_controller.py` -> `tests/functional/unit/pacframework/presentation/test_camera_controller.py`
    - `src/pacframework/presentation/viewport.py` -> `tests/functional/unit/pacframework/presentation/test_viewport.py`
    - `src/pacframework/presentation/ui/container.py` -> `tests/functional/unit/pacframework/presentation/ui/test_container.py`
    - `src/pacframework/presentation/ui/hud_visibility_controller.py` -> `tests/functional/unit/pacframework/presentation/ui/test_hud_visibility_controller.py`
    - `src/pacframework/rendering/animation/provider.py` -> `tests/functional/unit/pacframework/rendering/animation/test_provider.py`
    - `src/pacframework/rendering/drawables/animated_sprite.py` -> `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`
  - **WP6: QA Gate, Index Synchronization & Verification**
    - Run index synchronizers (`poetry run python scripts/update_code_index.py`, `poetry run python scripts/update_test_index.py`).
    - Run full QA suite: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines (`test_structure_guideline.md`, `python_coding_guideline.md`).

### 2. Implementation Checklist & Files Changed

#### Documentation & Compliance Rules
- [ ] **Component: Guidelines**
  - [MODIFY] `docs/engineering/guidelines/code/test_structure_guideline.md`
- [ ] **Component: Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_test_structure.py`

#### Unit Tests: Navigation & Algorithmic (WP2)
- [ ] [NEW] `tests/functional/unit/pacframework/core/navigation/test_astar.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py`

#### Unit Tests: Engine Configuration & Deserialization (WP3)
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_asset_config.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_audio_config.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_controls_config.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_gameplay_config.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_i18n_config.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_resolution.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/engine/test_window.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/json/test_registry_deserializer.py`

#### Unit Tests: Data & Domain Models (WP4)
- [ ] [NEW] `tests/functional/unit/pacframework/core/assets/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/audio/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/i18n/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/interactions/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/inventory/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/core/narrative/cutscenes/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/presentation/ui/test_models.py`
- [ ] [NEW] `tests/functional/unit/pacframework/rendering/animation/test_models.py`

#### Unit Tests: Presentation, Cutscenes & Rendering (WP5)
- [ ] [NEW] `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py`
- [ ] [NEW] `tests/functional/unit/pacframework/presentation/test_camera_controller.py`
- [ ] [NEW] `tests/functional/unit/pacframework/presentation/test_viewport.py`
- [ ] [NEW] `tests/functional/unit/pacframework/presentation/ui/test_container.py`
- [ ] [NEW] `tests/functional/unit/pacframework/presentation/ui/test_hud_visibility_controller.py`
- [ ] [NEW] `tests/functional/unit/pacframework/rendering/animation/test_provider.py`
- [ ] [NEW] `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/`
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_test_structure.py`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Bi-directional mirroring verified across all source modules (`CDE-TST-001-C-02`).

### 3. Test & Verification Output
*(To be populated after execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Synchronize indices: `poetry run python scripts/update_code_index.py` and `scripts/update_test_index.py`.
- [ ] Zip the conversation log folder to `TASK-130-logs.zip`.
- [ ] Update metadata and archive task file.

