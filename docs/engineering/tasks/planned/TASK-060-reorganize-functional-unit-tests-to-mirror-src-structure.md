# TASK-060: Reorganize Functional Unit Tests to Mirror Source Structure

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `64bba4d3-78f4-4a92-883f-2c2d3376f44f`
  - **Design & Thought Log:** [TASK-060-thoughts.md](../../../scratch/TASK-060-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-060-logs.zip](./TASK-060-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Reorganize all functional unit tests located directly under `tests/functional/` and within `tests/functional/unit/` so that the directory tree under `tests/functional/unit/` strictly mirrors the source tree under `src/pacframework/` and `src/game/`. Each source module will have a dedicated unit test file named `test_<module_name>.py` in the corresponding directory path, making tests easy to locate and maintain.

### 2. Functional & Technical Acceptance Criteria
- [ ] No test files remain loose directly under `tests/functional/` (e.g. `test_render_y_offset.py`, `test_perspective_scaling.py`, `test_movement_controllers.py`, `test_elliptical_movement.py`, `test_player_perspective_scaling.py`, `test_component_registry_extensibility.py`).
- [ ] All unit tests reside under `tests/functional/unit/pacframework/...` reflecting the exact hierarchy of `src/pacframework/`.
- [ ] Large monolithic test files (such as `test_gameplay.py`) are split up into their respective targeted unit test files:
  - `tests/functional/unit/pacframework/core/scene/test_scene_manager.py` (scene loading, z-order, layer drawing, debug mode)
  - `tests/functional/unit/pacframework/core/scene/test_inventory.py` (items, add/remove, selection)
  - `tests/functional/unit/pacframework/core/scene/test_entities.py` (player character, scenery character, scale/offset behavior)
  - `tests/functional/unit/pacframework/core/scene/test_scene_section.py` (section drawing, layer ordering, mouse event handling)
  - `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py` (clamp point, find path)
  - `tests/functional/unit/pacframework/core/narrative/test_ink_runner.py` (story loading, knots, events, variables)
  - `tests/functional/unit/pacframework/presentation/ui/test_dialog_ui.py` (dialog display, click/advance)
  - `tests/functional/unit/pacframework/presentation/ui/test_menu_ui.py` (menu buttons)
  - `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py` (inventory UI, hover, selection)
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
  │   └── architecture/
  │       └── test_layers.py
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
- **Guidelines Synchronization:**
  - Create/Update testing guideline under `docs/engineering/guidelines/` documenting this exact mirrored layout rule so future tasks automatically adhere to it.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- None (pure test refactoring & guideline additions).

#### Test Code Changes
- [ ] Migrate & split test modules into mirrored `tests/functional/unit/pacframework/...` structure.
- [ ] Place multi-component flow tests into `tests/functional/integration/test_gameplay_loop.py`.

### 3. Execution Log / Notes
- To be recorded during implementation.

---

## III. QA (Quality Gate & Verification)

### 1. Automated Verification Checks
- [ ] Ruff formatting: `poetry run ruff format --check src/ tests/`
- [ ] Ruff linting: `poetry run ruff check src/ tests/`
- [ ] Pyright type checking: `poetry run pyright src/ tests/`
- [ ] Pytest execution: `poetry run python run_qa.py` (Coverage >= 90%)
