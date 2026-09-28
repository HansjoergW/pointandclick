---
id: TASK-139
title: Eliminate Problematic Isinstance Type-Dispatching in Renderers, Movement Configs, and Cutscenes
type: task
status: COMPLETED
task_type: REFACTORING
description: Replace problematic isinstance type-dispatching with polymorphic interfaces and protocols across Movement Models (spawn resolution), Cutscene Entities (movement control), and Scene Renderers (update and entity lifecycle).
tags: [task, refactoring, polymorphism, interfaces, protocols, isinstance, clean-code, ocp]
conversation_id: "a6297f34-90e3-4a72-88b5-58aaac001080"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-139: Eliminate Problematic Isinstance Type-Dispatching in Renderers, Movement Configs, and Cutscenes

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a6297f34-90e3-4a72-88b5-58aaac001080`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-139-logs.zip](./TASK-139-logs.zip)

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
Multiple modules currently violate the Open-Closed Principle (OCP) by inspecting concrete subclass types using `isinstance` branches rather than delegating behavior polymorphically:
1. `AnimatedSprite` and `MovingImage` manually inspect `PatrolMovementConfig`, `EllipseMovementConfig`, etc., to resolve spawn positions and offsets.
2. Cutscene handlers inspect whether an entity is a concrete `MovingEntity` or has a `NavigableMovementController` instead of interacting with a capability protocol on the entity.
3. `SceneSection` queries `isinstance(renderer, Updatable)` and `isinstance(renderer, BaseDrawable)` on every frame or transition instead of utilizing a unified drawable protocol with default methods.

The goal is to eliminate these three problematic `isinstance` hotspots by introducing polymorphic interfaces/protocols with clean default implementations.

### 2. Functional & Technical Acceptance Criteria
- [x] **Case A (Movement Models):**
  - Movement configuration models provide a polymorphic method `get_initial_spawn_position() -> Point` and property `render_y_offset -> float`.
  - `AnimatedSprite` and `MovingImage` eliminate all `isinstance(movement_model, ...)` checks in `_resolve_spawn_position` and y-offset calculation.
- [x] **Case B (Cutscene Entities & Movement Control):**
  - Entity capability protocols/interfaces (or methods on `GameEntity` / `MovingEntity`) encapsulate pausing, resuming, and navigation.
  - Cutscene step handlers (`pause_entity`, `resume_entity`, `move_entity`) invoke entity capability methods directly without `isinstance(entity, MovingEntity)` or `isinstance(controller, NavigableMovementController)` branching.
- [x] **Case C (Scene Renderers & Scenery Lifecycle):**
  - A unified `SceneryDrawableProtocol` or base interface defines `update(delta_time: float) -> None` (default no-op) and `ensure_entity() -> None` (default no-op).
  - `SceneSection.update` and `SceneSection._re_register_cached_entities` iterate over renderers without checking `isinstance(renderer, Updatable)` or `isinstance(renderer, BaseDrawable)`.
- [x] All functional tests and QA verification (`poetry run python run_qa.py`) pass with 100% compliance.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages (WPs)

- **WP1: Movement Configuration Polymorphism (Case A)**
  - Define polymorphic interface on movement models (or a base config model `BaseMovementConfig(BaseModel)`):
    - `PatrolMovementConfig.get_initial_spawn_position() -> Point`
    - `EllipseMovementConfig.get_initial_spawn_position() -> Point`
    - `StationaryMovementConfig.get_initial_spawn_position() -> Point`
    - `DestinationMovementConfig.get_initial_spawn_position() -> Point`
    - Base fallback: returns `Point(x=0.0, y=0.0)`.
    - `render_y_offset: float = Field(default=0.0)` defined across all movement configs (default `0.0`, overridden in `EllipseMovementConfig`).
    - `AnimatedSpriteDrawingModel.effective_render_y_offset` and `MovingImageDrawingModel.effective_render_y_offset` access `self.movement.render_y_offset` polymorphically without `isinstance(..., EllipseMovementConfig)`.
    - `AnimatedSpriteDrawable._resolve_spawn_position` and `MovingImageDrawable._resolve_spawn_position` delegate directly to `movement_model.get_initial_spawn_position()` without checking concrete types.
  - Source files:
    - `src/pacframework/core/navigation/controllers/base.py` (BaseMovementConfig)
    - `src/pacframework/core/navigation/controllers/patrol.py`
    - `src/pacframework/core/navigation/controllers/ellipse.py`
    - `src/pacframework/core/navigation/controllers/stationary.py`
    - `src/pacframework/core/navigation/controllers/destination.py`
    - `src/pacframework/rendering/drawables/animated_sprite.py`
    - `src/pacframework/rendering/drawables/moving_image.py`
  - Tests:
    - `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`
    - `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`
    - `tests/functional/unit/pacframework/core/navigation/controllers/test_controllers.py`

- **WP2: Cutscene Entity Capability Abstraction (Case B)**
  - Introduce capability methods on `Entity` and `MovingEntity`:
    - `Entity.pause_movement() -> None`: Default no-op.
    - `Entity.resume_movement() -> None`: Default no-op.
    - `Entity.navigate_to(*, target: Point, walkbox: Polygon | None = None, on_arrival: Callable[[], None] | None = None, obstacles: Sequence[Polygon] | None = None) -> bool`: Default no-op returning `False`.
    - `MovingEntity.pause_movement()`: Pushes `StaticMovementController` onto stack and sets `self.paused = True`.
    - `MovingEntity.resume_movement()`: Pops stack if present, sets `self.paused = False`, and calls `self.movement_controller.resume_movement()`.
    - `MovingEntity.navigate_to(...)`: If `movement_controller` is not a `NavigableMovementController`, dynamically pushes `DestinationMovementController`, then calls `set_destination(...)` and returns `True`.
    - `MovingEntity.set_destination(...)`: Refactored to delegate cleanly without outer isinstance checks or logging when handled.
    - Refactor `cutscene_handlers.py` (`handle_pause_entity`, `handle_resume_entity`, `handle_move_entity`, `handle_return_to_origin`): Invoke `entity.pause_movement()`, `entity.resume_movement()`, and `entity.navigate_to(...)` directly without `isinstance(entity, MovingEntity)` or `isinstance(controller, NavigableMovementController)` branching.
  - Source files:
    - `src/pacframework/core/scene/entities.py`
    - `src/pacframework/core/registries/cutscene_handlers.py`
  - Tests:
    - `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py`
    - `tests/functional/unit/pacframework/core/scene/test_entities.py`

- **WP3: Unified Scenery Drawable Protocol & SceneSection Lifecycle (Case C)**
  - Ensure all scenery drawables inherit from `BaseDrawable` or implement `Drawable`:
    - `BaseDrawable.update(*, delta_time: float) -> None: pass`
    - `BaseDrawable.ensure_entity() -> None: pass`
    - Ensure `Drawable` protocol in `src/pacframework/core/navigation/geometry.py` includes `update(*, delta_time: float) -> None` and `ensure_entity() -> None` with default/protocol declarations so static typing is satisfied.
  - Remove dynamic type filtering in `SceneSection`:
    - `SceneSection.update()` directly invokes `renderer.update(delta_time=delta_time)` on all registered renderers.
    - `SceneSection._re_register_cached_entities()` and `SceneSection._load_new_scene_assets()` directly invoke `renderer.ensure_entity()` without checking `isinstance(renderer, BaseDrawable)`.
  - Source files:
    - `src/pacframework/core/navigation/geometry.py`
    - `src/pacframework/rendering/drawables/base.py`
    - `src/pacframework/presentation/ui/scene_section.py`
  - Tests:
    - `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`

- **WP4: QA Gate & Full Regression**
  - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Movement Models & Drawables (WP1)**
  - [MODIFY] `src/pacframework/core/navigation/controllers/base.py`
  - [MODIFY] `src/pacframework/core/navigation/controllers/patrol.py`
  - [MODIFY] `src/pacframework/core/navigation/controllers/ellipse.py`
  - [MODIFY] `src/pacframework/core/navigation/controllers/stationary.py`
  - [MODIFY] `src/pacframework/core/navigation/controllers/destination.py`
  - [MODIFY] `src/pacframework/rendering/drawables/animated_sprite.py`
  - [MODIFY] `src/pacframework/rendering/drawables/moving_image.py`
- [x] **Component: Cutscene Handlers & Entities (WP2)**
  - [MODIFY] `src/pacframework/core/scene/entities.py`
  - [NEW] `src/pacframework/core/scene/entities_animator.py`
  - [MODIFY] `src/pacframework/core/registries/cutscene_handlers.py`
- [x] **Component: Scenery Renderers & SceneSection (WP3)**
  - [MODIFY] `src/pacframework/core/navigation/geometry.py`
  - [MODIFY] `src/pacframework/rendering/drawables/player.py`
  - [MODIFY] `src/pacframework/rendering/drawables/base.py`
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Tests**
  - [MODIFY] `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/scene/test_entities.py`
  - [NEW] `tests/functional/unit/pacframework/core/scene/test_entities_animator.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`

### 3. Execution Log / Notes
- **WP1 (Movement Configs):** Introduced `BaseMovementConfig(BaseModel)` with `get_initial_spawn_position() -> Point` and `render_y_offset: float = Field(default=0.0)`. Subclasses (`PatrolMovementConfig`, `EllipseMovementConfig`, `StationaryMovementConfig`, `DestinationMovementConfig`) implement `get_initial_spawn_position()` polymorphically. `AnimatedSprite` and `MovingImage` now resolve initial spawn and effective vertical offset without concrete type checking.
- **WP2 (Cutscene Entity Capability):** Added `pause_movement()`, `resume_movement()`, `navigate_to(...)`, `pop_movement_controller()`, and `set_direction(...)` to `Entity` (safe default no-ops) and `MovingEntity` (controller stack manipulation and navigation dispatch). Refactored `cutscene_handlers.py` (`handle_pause_entity`, `handle_resume_entity`, `handle_face_entity`, `handle_walk_to`, `handle_return_to_origin`) to invoke these capability methods directly. Submodule `entities_animator.py` was introduced to keep `entities.py` strictly under 400 lines (rule CDE-PYT-018).
- **WP3 (Scenery Drawables & SceneSection):** Added `update(*, delta_time: float) -> None` and `ensure_entity() -> None` to `Drawable` and `BaseDrawable`. Subclassed `PlayerDrawable` from `BaseDrawable`. Removed type-filtering with `isinstance(renderer, Updatable)` and `isinstance(renderer, BaseDrawable)` in `SceneSection.update()`, `_re_register_cached_entities()`, and `_load_new_scene_assets()`.
- **WP4 (QA Gate):** All 11 QA stages passed successfully with 100% compliance.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/`
- [x] **Static Code Analysis:** `poetry run ruff check .` and `poetry run pyright`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] No ad-hoc `isinstance` branches in business or presentation flow.
- [x] Interfaces/protocols provide safe default implementations (no crashes on unhandled types).
- [x] Test coverage meets threshold (>90%).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure FULL QA CHECK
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
- [ ] Zip the conversation log folder to `TASK-139-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

