---
id: TASK-062
title: Refactoring - Naming and Structure
type: task
status: completed
task_type: REFACTORING
description: "Refactor and clarify the naming and structure of drawing models, renderers, and scene entities across `pacframework`, tests, and scene data definitions: 1. `MovingCharacterDrawingModel` -> `AnimatedSp."
tags: [task, refactoring, naming, structure]
conversation_id: 84e19d74-c5f3-411f-abe7-1aa07939d3e4
---

# TASK-062: Refactoring - Naming and Structure

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `84e19d74-c5f3-411f-abe7-1aa07939d3e4`
  - **Design & Thought Log:** [TASK-062-thoughts.md](../../../scratch/TASK-062-thoughts.md)
  - **Execution Logs Archive:** [TASK-062-logs.zip](./TASK-062-logs.zip)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Refactor and clarify the naming and structure of drawing models, renderers, and scene entities across `pacframework`, tests, and scene data definitions:
1. `MovingCharacterDrawingModel` -> `AnimatedSpriteDrawingModel`
2. `BaseDrawableRenderer` -> `BaseDrawable`
3. `AnimatedSpriteRenderer` -> `AnimatedSpriteDrawable` (uses `EntitySpriteRenderer.draw_entity` directly)
4. `StaticImageSceneryRenderer` -> `StaticImageDrawable` (uses `StaticImageRenderer.draw_texture` directly and holds `StaticSceneryEntity`)
5. Direct use of `MovingEntity` for all scenery/NPC/animated objects (eliminate redundant `DynamicSceneryEntity`).
6. Introduction of `StaticSceneryEntity(Entity)` for stationary scene objects.
7. Introduction of `MovingImageDrawingModel` and `MovingImageDrawable` for moving texture objects.
8. `PlayerCharacter` -> `PlayerCharacterEntity` (only specialized entity with destination/arrival hooks).
9. Introduction of `PlayerDrawable`, `EntitySpriteRenderer`, and `StaticImageRenderer`.
10. JSON Scene discriminators: `"animated_sprite"`, `"static_img_object"`, `"moving_image"`.

### 2. Functional & Technical Acceptance Criteria
- [x] Rename `MovingCharacterDrawingModel` to `AnimatedSpriteDrawingModel`.
- [x] Rename `BaseDrawableRenderer` to `BaseDrawable`.
- [x] Rename `AnimatedSpriteRenderer` to `AnimatedSpriteDrawable`.
- [x] Rename `StaticImageSceneryRenderer` to `StaticImageDrawable` and associate with spatial `StaticSceneryEntity`.
- [x] Create `StaticSceneryEntity` as explicit Entity subclass for stationary objects.
- [x] Create `MovingImageDrawingModel` and `MovingImageDrawable` for texture objects driven by movement controllers.
- [x] Create stateless `StaticImageRenderer` for static texture draw calls.
- [x] Create stateless `EntitySpriteRenderer` as the single source of truth for Arcade entity rendering.
- [x] Create `PlayerDrawable` and cache `self.player_drawable: PlayerDrawable` in `SceneSection`.
- [x] Eliminate redundant `DynamicSceneryEntity` and use `MovingEntity(..., movement_controller=...)` directly.
- [x] Rename `PlayerCharacter` to `PlayerCharacterEntity` in `entities.py`.
- [x] Eliminate obsolete `MovingEntityRenderer` class.
- [x] Migrate all JSON scene files (`room_street.json`, `room_alley.json`) and schema (`scene.schema.json`) to `"animated_sprite"` and `"moving_image"`.
- [x] Update all test files under `tests/functional/` to use `MovingEntity`, `PlayerCharacterEntity`, `PlayerDrawable`, `StaticImageDrawable`, and `AnimatedSpriteDrawable` directly.
- [x] Remove old alias file `moving_character.py`.
- [x] All QA suite checks pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `AnimatedSpriteDrawingModel` registered with type discriminator `"animated_sprite"`.
  - `StaticImageDrawingModel` registered with type discriminator `"static_img_object"`.
  - `MovingImageDrawingModel` registered with type discriminator `"moving_image"`.
- **Interface & API Changes:**
  - `BaseDrawable` inherits from `Drawable`.
  - `AnimatedSpriteDrawable` inherits from `BaseDrawable` and manages `MovingEntity`.
  - `MovingImageDrawable` inherits from `BaseDrawable` and manages `MovingEntity`.
  - `StaticImageDrawable` inherits from `BaseDrawable` and holds `StaticSceneryEntity`.
  - `PlayerDrawable` wraps `PlayerCharacterEntity` and fulfills `Drawable` (`draw()`, `get_ground_pivot()`).
  - `EntitySpriteRenderer` provides static/class methods (`draw_entity`, `get_current_direction`).
  - `StaticImageRenderer` provides static method `draw_texture(texture, drawbox)`.
- **Design Decisions & Patterns:**
  - **No Backwards Compatibility Policy:** As the framework has not had an official public release yet, we strictly avoid backwards-compatibility shims, legacy alias modules, or compatibility comments. All changes are executed as clean, breaking refactorings across code, schemas, scene data, and tests directly.
  - Documented in [renderer_hierarchy.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/renderer_hierarchy.md), [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md), and [registry.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/registry.md).
- **ADR Reference:** None.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Rendering & Drawables**
  - [NEW] [animated_sprite.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py) (Defines `AnimatedSpriteDrawingModel` & `AnimatedSpriteDrawable`)
  - [NEW] [static_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/static_image.py) (Defines `StaticImageDrawingModel` & `StaticImageDrawable`)
  - [NEW] [moving_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/moving_image.py) (Defines `MovingImageDrawingModel` & `MovingImageDrawable`)
  - [NEW] [player.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/player.py) (Defines `PlayerDrawable`)
  - [NEW] [base.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/base.py) (Defines `BaseDrawable`)
  - [NEW] [entity_sprite_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/entity_sprite_renderer.py) (Stateless Arcade entity rendering service)
  - [NEW] [static_image_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/static_image_renderer.py) (Stateless Arcade static image rendering service)
  - [DELETE] `moving_character.py`
  - [DELETE] `entity_renderer.py`
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/__init__.py)
- [x] **Component: Entities & Core**
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py) (Defined `StaticSceneryEntity`, `MovingEntity`, and `PlayerCharacterEntity`)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py) (Unified `PlayerDrawable` integration into `on_draw`)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
- [x] **Component: Data & Schema**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_alley.json)
- [x] **Component: Functional Tests**
  - [NEW] [test_moving_image.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_moving_image.py)
  - [MODIFY] [test_stationary_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_stationary_movement.py)
  - [MODIFY] [test_npc_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_npc_movement.py)
  - [MODIFY] [test_dynamic_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_dynamic_hotspots.py)
  - [MODIFY] [test_render_y_offset.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_render_y_offset.py)
  - [MODIFY] [test_perspective_scaling.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_perspective_scaling.py)
  - [MODIFY] [test_elliptical_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_elliptical_movement.py)
  - [MODIFY] [test_cutscenes.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_cutscenes.py)
  - [MODIFY] [test_movement_controllers.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_movement_controllers.py)
  - [MODIFY] [test_player_perspective_scaling.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_player_perspective_scaling.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)
- [x] **Component: Documentation**
  - [MODIFY] [renderer_hierarchy.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/renderer_hierarchy.md)
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)
  - [MODIFY] [registry.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/registry.md)

### 3. Execution Log / Notes
- Full decoupled sprite and static rendering architecture with stateless `EntitySpriteRenderer`, `StaticImageRenderer`, and consistent `Drawable` pipeline (`PlayerDrawable`, `AnimatedSpriteDrawable`, `MovingImageDrawable`, `StaticImageDrawable`).
- Formatted and verified with Ruff, Pyright, and Pytest.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format:** `poetry run ruff format --check src/ tests/` (PASSED)
- [x] **Ruff Lint:** `poetry run ruff check src/ tests/` (PASSED)
- [x] **Pyright Type Check:** `poetry run pyright src/` (PASSED, 0 errors)
- [x] **Pytest + Coverage:** `poetry run pytest tests/ -v --tb=short` (PASSED, 91 passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (ALL PASSED)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets threshold requirements.

### 3. Test & Verification Output
```
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [x] Zip the conversation log folder to `TASK-062-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
