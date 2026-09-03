---
id: TASK-060
title: Reorganize Functional Unit Tests to Mirror Source Structure
type: task
status: completed
task_type: REFACTORING
description: "Reorganize all functional unit tests located directly under `tests/functional/` and within `tests/functional/unit/` so that the directory tree under `tests/functional/unit/` strictly mirrors the sourc."
tags: [task, refactoring, reorganize, functional, unit, tests]
conversation_id: 22b4e0e5-d87a-4408-bd2e-fc6a524d268b
---

# TASK-060: Reorganize Functional Unit Tests to Mirror Source Structure

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `22b4e0e5-d87a-4408-bd2e-fc6a524d268b`
  - **Design & Thought Log:** [TASK-060-thoughts.md](../../../scratch/TASK-060-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-060-logs.zip](./TASK-060-logs.zip)


---

## I. WHAT (Definition & Scope)

### 1. Goal
Reorganize all functional unit tests located directly under `tests/functional/` and within `tests/functional/unit/` so that the directory tree under `tests/functional/unit/` strictly mirrors the source tree under `src/pacframework/` and `src/game/`. Each source module will have a dedicated unit test file named `test_<module_name>.py` in the corresponding directory path, making tests easy to locate and maintain. In addition, define test structure engineering guidelines and automated compliance tests to prevent test layout regressions.

### 2. Functional & Technical Acceptance Criteria
- [x] Create test structure guideline in `docs/engineering/guidelines/code/test_structure_guideline.md` (`CDE-TST-001`, `CDE-TST-002`, `CDE-TST-003`, `CDE-TST-004`).
- [x] Implement compliance tests in `tests/compliance/code/test_test_structure.py` verifying mirrored unit tests and no loose tests in `tests/functional/`.
- [x] No test files remain loose directly under `tests/functional/`.
- [x] All unit tests reside under `tests/functional/unit/pacframework/...` reflecting the exact hierarchy of `src/pacframework/`.
- [x] Large monolithic test files (`test_gameplay.py`, `test_conditional_drawings_and_hotspots.py`, `test_movement_controllers.py`) are split up into their respective targeted unit test files:
  - `tests/functional/unit/pacframework/core/scene/test_scene_manager.py`
  - `tests/functional/unit/pacframework/core/scene/test_scene_manager_conditions.py`
  - `tests/functional/unit/pacframework/core/scene/test_scene_manager_dynamic_hotspots.py`
  - `tests/functional/unit/pacframework/core/scene/test_inventory.py`
  - `tests/functional/unit/pacframework/core/scene/test_entities.py`
  - `tests/functional/unit/pacframework/core/scene/test_entities_perspective_scaling.py`
  - `tests/functional/unit/pacframework/core/scene/test_entities_render_y_offset.py`
  - `tests/functional/unit/pacframework/core/scene/test_scene_section.py`
  - `tests/functional/unit/pacframework/core/scene/test_drawings_perspective_scaling.py`
  - `tests/functional/unit/pacframework/core/navigation/test_geometry.py`
  - `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py`
  - `tests/functional/unit/pacframework/core/narrative/test_cutscene_runner.py`
  - `tests/functional/unit/pacframework/core/narrative/test_ink_runner.py`
  - `tests/functional/unit/pacframework/presentation/ui/test_dialog_ui.py`
  - `tests/functional/unit/pacframework/presentation/ui/test_menu_ui.py`
  - `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py`
  - `tests/functional/unit/game/views/test_gameplay_view.py`
  - `tests/functional/integration/test_gameplay_loop.py`
- [x] Controller unit tests mirror `src/pacframework/core/navigation/controllers/`:
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_destination.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_ellipse.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_patrol.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_stationary.py`
- [x] Component registry tests mirror `src/pacframework/core/components/`:
  - `tests/functional/unit/pacframework/core/components/test_registry.py`
  - `tests/functional/unit/pacframework/core/components/test_movement.py`
  - `tests/functional/unit/pacframework/core/components/test_drawable.py`
- [x] Rendering unit tests mirror `src/pacframework/rendering/`:
  - `tests/functional/unit/pacframework/rendering/drawables/test_base.py`
  - `tests/functional/unit/pacframework/rendering/drawables/test_player.py`
  - `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`
  - `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`
  - `tests/functional/unit/pacframework/rendering/animation/test_lpc.py`
  - `tests/functional/unit/pacframework/rendering/animation/test_manifest.py`
  - `tests/functional/unit/pacframework/rendering/test_entity_sprite_renderer.py`
  - `tests/functional/unit/pacframework/rendering/test_static_image_renderer.py`
- [x] `run_qa.py` passes 100% (Ruff format, Ruff lint, Pyright type check, Pytest coverage >= 90%).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Hierarchy:**
  ```text
  tests/
  ├── compliance/
  │   ├── architecture/
  │   │   └── test_layers.py
  │   └── code/
  │       ├── test_ink_knots.py
  │       └── test_test_structure.py
  ├── functional/
  │   ├── integration/
  │   │   └── test_gameplay_loop.py
  │   └── unit/
  │       ├── game/
  │       │   └── views/
  │       │       └── test_gameplay_view.py
  │       └── pacframework/
  │           ├── core/
  │           │   ├── components/
  │           │   │   ├── test_drawable.py
  │           │   │   ├── test_movement.py
  │           │   │   └── test_registry.py
  │           │   ├── json/
  │           │   │   ├── test_loader.py
  │           │   │   └── test_models.py
  │           │   ├── narrative/
  │           │   │   ├── test_cutscene_runner.py
  │           │   │   └── test_ink_runner.py
  │           │   ├── navigation/
  │           │   │   ├── controllers/
  │           │   │   │   ├── test_base.py
  │           │   │   │   ├── test_destination.py
  │           │   │   │   ├── test_ellipse.py
  │           │   │   │   ├── test_patrol.py
  │           │   │   │   └── test_stationary.py
  │           │   │   ├── test_geometry.py
  │           │   │   └── test_pathfinding.py
  │           │   └── scene/
  │           │       ├── test_drawings_perspective_scaling.py
  │           │       ├── test_entities.py
  │           │       ├── test_entities_perspective_scaling.py
  │           │       ├── test_entities_render_y_offset.py
  │           │       ├── test_inventory.py
  │           │       ├── test_scene_manager.py
  │           │       ├── test_scene_manager_conditions.py
  │           │       ├── test_scene_manager_dynamic_hotspots.py
  │           │       └── test_scene_section.py
  │           ├── presentation/
  │           │   └── ui/
  │           │       ├── test_dialog_ui.py
  │           │       ├── test_inventory_ui.py
  │           │       └── test_menu_ui.py
  │           └── rendering/
  │               ├── animation/
  │               │   ├── test_lpc.py
  │               │   └── test_manifest.py
  │               ├── drawables/
  │               │   ├── test_base.py
  │               │   ├── test_moving_image.py
  │               │   ├── test_player.py
  │               │   └── test_static_image.py
  │               ├── test_entity_sprite_renderer.py
  │               └── test_static_image_renderer.py
  ```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Defined test structure guideline (`CDE-TST-001`, `CDE-TST-002`, `CDE-TST-003`, `CDE-TST-004`) in `docs/engineering/guidelines/code/test_structure_guideline.md`.
- [x] Added automated compliance checks in `tests/compliance/code/test_test_structure.py`.
- [x] Refactored existing functional tests into the mirrored directory structure.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guidelines Changes
- [NEW] [test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md)

#### Compliance Test Changes
- [NEW] [test_test_structure.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_test_structure.py)

#### Test Code Changes
- [x] Migrated all unit test modules into mirrored `tests/functional/unit/pacframework/...` and `tests/functional/unit/game/...` structures.
- [x] Placed multi-component flow tests into `tests/functional/integration/test_gameplay_loop.py`.
- [x] Added `test_exceptions.py` covering all exception classes in `pacframework/exceptions.py`.
- [x] Added `test_main.py` covering `GameWindow` and main entry point in `game/main.py`.
- [x] Expanded tests for `menu_ui.py`, `scene_section.py`, `gameplay_view.py`, `registry.py`, `ink_runner.py`, `inventory_ui.py`, and `entity_sprite_renderer.py`.

### 3. Execution Log / Notes
- Created `test_structure_guideline.md` defining `CDE-TST-001` to `CDE-TST-007`.
- Created `tests/compliance/code/test_test_structure.py` with 7 compliance checks.
- Reorganized and split all loose and monolithic tests into dedicated module-level unit tests.
- Configured automated coverage threshold measurement in `pyproject.toml` and `run_qa.py` (each module >= 80%, total > 90%).
- Implemented and expanded unit tests across the codebase.
- Reorganized integration tests under `tests/functional/integration/game/` and `tests/functional/integration/pacframework/`.
- Implemented framework integration tests covering scenes, dynamic hotspots, cutscenes, pathfinding, and component pipelines.
- Enforced structured Scenario docstring template for all integration tests (`CDE-TST-006`).
- Isolated all test resources under `tests/resources/` (`CDE-TST-007`).
- Re-ran full verification via `run_qa.py`: 144 tests passed, Ruff formatting passed, Ruff linting passed, Pyright passed, all modules >= 80% coverage, total coverage 91.29%.

---

## III. QA (Quality Gate & Verification)

### 1. Automated Verification Checks
- [x] Ruff formatting: `poetry run ruff format --check src/ tests/` (PASSED)
- [x] Ruff linting: `poetry run ruff check src/ tests/` (PASSED)
- [x] Pyright type checking: `poetry run pyright src/` (PASSED)
- [x] Pytest execution: `poetry run pytest tests/ -v` (144 passed)
- [x] Coverage Thresholds (Per-Module >= 80%, Total > 90%): PASSED (Total: 91.29%, all modules >= 80%)

### 2. Manual & Exploratory Verification
- [x] Structure strictly matches `src/pacframework/` and `src/game/`.
- [x] Test resource isolation verified (`tests/resources/`).




