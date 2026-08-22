# TASK-060: Reorganize Functional Unit Tests to Mirror Source Structure

## metadata
- **Status:** ACTIVE
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `22b4e0e5-d87a-4408-bd2e-fc6a524d268b`
  - **Design & Thought Log:** [TASK-060-thoughts.md](../../../scratch/TASK-060-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-060-logs.zip](./TASK-060-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Reorganize all functional unit tests located directly under `tests/functional/` and within `tests/functional/unit/` so that the directory tree under `tests/functional/unit/` strictly mirrors the source tree under `src/pacframework/` and `src/game/`. Each source module will have a dedicated unit test file named `test_<module_name>.py` in the corresponding directory path, making tests easy to locate and maintain. In addition, define test structure engineering guidelines and automated compliance tests to prevent test layout regressions.

### 2. Functional & Technical Acceptance Criteria
- [x] Create test structure guideline in `docs/engineering/guidelines/code/test_structure_guideline.md` (`CDE-TST-001`, `CDE-TST-002`).
- [x] Implement compliance tests in `tests/compliance/code/test_test_structure.py` verifying mirrored unit tests and no loose tests in `tests/functional/`.
- [ ] No test files remain loose directly under `tests/functional/` (e.g. `test_render_y_offset.py`, `test_perspective_scaling.py`, `test_movement_controllers.py`, `test_elliptical_movement.py`, `test_player_perspective_scaling.py`, `test_component_registry_extensibility.py`).
- [ ] All unit tests reside under `tests/functional/unit/pacframework/...` reflecting the exact hierarchy of `src/pacframework/`.
- [ ] Large monolithic test files (such as `test_gameplay.py`) are split up into their respective targeted unit test files:
  - `tests/functional/unit/pacframework/core/scene/test_scene_manager.py` (scene loading, z-order, layer drawing, debug mode)
  - `tests/functional/unit/pacframework/core/scene/test_inventory.py` (items, add/remove, selection)
  - `tests/functional/unit/pacframework/core/scene/test_entities.py` (player character, scenery character, scale/offset behavior)
  - `tests/functional/unit/pacframework/core/scene/test_scene_section.py` (section drawing, layer ordering, mouse event handling)
  - `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py` (clamp point, find path)
  - `tests/functional/unit/pacframework/core/narrative/test_ink_runner.py` (story loading, knots, events, variables)
  - `tests/functional/presentation/ui/test_dialog_ui.py` (dialog display, click/advance)
  - `tests/functional/presentation/ui/test_menu_ui.py` (menu buttons)
  - `tests/functional/presentation/ui/test_inventory_ui.py` (inventory UI, hover, selection)
  - `tests/functional/integration/test_gameplay_loop.py` (end-to-end MVP gameplay loop test: door unlock, item use, hotspot click flow)
- [ ] Controller unit tests mirror `src/pacframework/core/navigation/controllers/`:
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_destination.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_ellipse.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_patrol.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_stationary.py`
- [ ] Component registry tests mirror `src/pacframework/core/components/`:
  - `tests/functional/unit/pacframework/core/components/test_registry.py`
  - `tests/functional/unit/pacframework/core/components/test_movement.py`
  - `tests/functional/unit/pacframework/core/components/test_drawable.py`
- [ ] Rendering unit tests mirror `src/pacframework/rendering/`:
  - `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`
  - `tests/functional/unit/pacframework/rendering/drawables/test_moving_character.py`
  - `tests/functional/unit/pacframework/rendering/animation/test_lpc.py`
  - `tests/functional/unit/pacframework/rendering/animation/test_manifest.py`
  - `tests/functional/unit/pacframework/rendering/test_entity_renderer.py`
- [ ] `run_qa.py` passes 100% (Ruff format, Ruff lint, Pyright type check, Pytest coverage >= 90%).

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
  │       └── pacframework/
  │           ├── core/
  │           │   ├── components/
  │           │   │   ├── test_drawable.py
  │           │   │   ├── test_movement.py
  │           │   │   └── test_registry.py
  │           │   ├── json/
  │           │   │   └── test_models.py
  │           │   ├── narrative/
  │           │   │   ├── test_condition_evaluator.py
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
  │           │       ├── test_drawings.py
  │           │       ├── test_entities.py
  │           │       ├── test_inventory.py
  │           │       ├── test_scene_manager.py
  │           │       └── test_scene_section.py
  │           ├── presentation/
  │           │   └── ui/
  │           │       ├── test_dialog_ui.py
  │           │       ├── test_hover_bar.py
  │           │       ├── test_inventory_ui.py
  │           │       ├── test_menu_ui.py
  │           │       └── test_toast_ui.py
  │           └── rendering/
  │               ├── animation/
  │               │   ├── test_lpc.py
  │               │   └── test_manifest.py
  │               ├── drawables/
  │               │   ├── test_moving_character.py
  │               │   └── test_static_image.py
  │               └── test_entity_renderer.py
  ```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Defined test structure guideline (`CDE-TST-001`, `CDE-TST-002`) in `docs/engineering/guidelines/code/test_structure_guideline.md`.
- [x] Added automated compliance checks in `tests/compliance/code/test_test_structure.py`.
- [ ] Refactor existing functional tests into the mirrored directory structure.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guidelines Changes
- [NEW] [test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md)

#### Compliance Test Changes
- [NEW] [test_test_structure.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_test_structure.py)

#### Test Code Changes
- [ ] Migrate & split test modules into mirrored `tests/functional/unit/pacframework/...` structure.
- [ ] Place multi-component flow tests into `tests/functional/integration/test_gameplay_loop.py`.

### 3. Execution Log / Notes
- Created `test_structure_guideline.md` defining `CDE-TST-001` and `CDE-TST-002`.
- Created `tests/compliance/code/test_test_structure.py`. Running compliance tests confirmed that both checks fail as expected with the current unorganized test structure.

---

## III. QA (Quality Gate & Verification)

### 1. Automated Verification Checks
- [ ] Ruff formatting: `poetry run ruff format --check src/ tests/`
- [ ] Ruff linting: `poetry run ruff check src/ tests/`
- [ ] Pyright type checking: `poetry run pyright src/ tests/`
- [ ] Pytest execution: `poetry run python run_qa.py` (Coverage >= 90%)

