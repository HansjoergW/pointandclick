---
id: TASK-059
title: Decouple Drawables and MovementControllers via Component Registry Pattern
type: task
status: completed
task_type: REFACTORING
description: "Decouple `Drawable` rendering and `MovementController` creation in `pacframework` by introducing a component registry pattern. Each component encapsulates both its configuration data model (Pydantic)."
tags: [task, refactoring, decouple, drawables, movement, controllers]
conversation_id: 64bba4d3-78f4-4a92-883f-2c2d3376f44f
---

# TASK-059: Decouple Drawables and MovementControllers via Component Registry Pattern

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/registry.md](../../../../docs/product/architecture/registry.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `64bba4d3-78f4-4a92-883f-2c2d3376f44f`
  - **Design & Thought Log:** [TASK-059-thoughts.md](../../../scratch/TASK-059-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-059-logs.zip](./TASK-059-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple `Drawable` rendering and `MovementController` creation in `pacframework` by introducing a component registry pattern. Each component encapsulates both its configuration data model (Pydantic) and its runtime logic (Renderer / Movement Controller), allowing new components to be added or registered from outside the framework without modifying core framework code.

### 2. Functional & Technical Acceptance Criteria
- [x] A generic or dedicated registry mechanism exists for `MovementController` and `Drawable` components.
- [x] Movement controllers (`patrol`, `ellipse`, `stationary`, `destination`) and their respective configuration schemas are co-located in modular units and registered via the registry.
- [x] Drawing models (`static_image`, `moving_character`, etc.) and their renderers are co-located and resolved via the registry instead of hardcoded `if/elif` or centralized discriminator unions.
- [x] `MovingCharacterRenderer._ensure_character` uses the `MovementControllerRegistry` to instantiate movement controllers dynamically.
- [x] Scene JSON parsing/deserialization dynamically supports registered drawing models and movement models.
- [x] Custom movement controllers and custom drawables can be registered from external game code (`src/game/`) without modifying `pacframework`.
- [x] Existing scene behaviors and all existing functional/compliance tests remain 100% working.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->

#### A. Proposed Package & Module Structure

```text
src/pacframework/
├── core/
│   ├── components/                     # Component base abstractions & registries
│   │   ├── __init__.py
│   │   ├── registry.py                 # Generic ComponentRegistry / factory dispatch
│   │   ├── movement.py                 # MovementController Protocol & MovementRegistry
│   │   └── drawable.py                 # Drawable Protocol & DrawableRegistry
│   ├── navigation/
│   │   ├── geometry.py
│   │   ├── pathfinding.py
│   │   └── controllers/                # Co-located movement components (Model + Controller)
│   │       ├── __init__.py             # Auto-registers built-in controllers
│   │       ├── base.py                 # BaseMovementController abstraction / protocol
│   │       ├── patrol.py               # PatrolMovementConfig + PatrolMovementController
│   │       ├── ellipse.py              # EllipseMovementConfig + EllipseMovementController
│   │       └── stationary.py           # StationaryMovementConfig + StationaryMovementController
│   ├── json/
│   │   ├── models.py                   # Core scene models (delegates dynamic models to registries)
│   │   └── registry_deserializer.py    # Deserializes polymorphic items via ComponentRegistry
│   └── scene/
│       └── entities.py                 # MovingEntity, SceneryCharacter
└── rendering/
    ├── animation/
    │   └── ...
    ├── drawables/                      # Co-located drawable components (Model + Renderer)
    │   ├── __init__.py                 # Auto-registers built-in drawables
    │   ├── base.py                     # BaseDrawableRenderer abstraction / protocol
    │   ├── static_image.py             # StaticImageDrawingModel + StaticImageRenderer
    │   └── moving_character.py         # MovingCharacterDrawingModel + MovingCharacterRenderer
    └── renderers.py                    # MovingEntityRenderer & scene rendering facade
```

#### B. Component Architecture Details

1. **Movement Component Co-Location (`src/pacframework/core/navigation/controllers/`):**
   - **`patrol.py`**:
     - `PatrolMovementConfig` (Pydantic Model with discriminator `"patrol"` / `"patrol_movement"`).
     - `PatrolMovementController` (Logic implementing movement / waypoints / pingpong / loop).
     - Registration hook registering schema & controller in `MovementRegistry`.
   - **`ellipse.py`**:
     - `EllipseMovementConfig` (Pydantic Model with discriminator `"ellipse"` / `"ellipse_movement"`).
     - `EllipseMovementController` (Logic implementing orbit, stochastic drift, render_y_offset).
     - Registration hook in `MovementRegistry`.
   - **`stationary.py`**:
     - `StationaryMovementConfig` (Pydantic Model with discriminator `"stationary"`).
     - `StationaryMovementController` (Logic for static position, action looping, custom fps).
     - Registration hook in `MovementRegistry`.

2. **Drawable Component Co-Location (`src/pacframework/rendering/drawables/`):**
   - **`static_image.py`**:
     - `StaticImageDrawingModel` (Pydantic Model with discriminator `"static_img_object"`).
     - `StaticImageRenderer` (Implements `Drawable`, handles texture rect & ground pivot offset).
     - Registration hook in `DrawableRegistry`.
   - **`moving_character.py`**:
     - `MovingCharacterDrawingModel` (Pydantic Model with discriminator `"moving_character"`).
     - `MovingCharacterRenderer` (Uses `MovementRegistry` to spawn controller, manages `SceneryCharacter`).
     - Registration hook in `DrawableRegistry`.

3. **Registry & Deserialization Mechanism (`src/pacframework/core/components/`):**
   - **`ComponentRegistry[TConfig, TComponent]`**:
     - Generic registry storing `type_name -> (config_model_cls, factory_callable)`.
     - `register(type_name: str, config_cls: Type[TConfig], factory: FactoryCallable)` (usable via decorator `@registry.register(...)`).
     - `create(config: TConfig, **kwargs) -> TComponent` creates runtime logic instances without `if/elif`.
     - Dynamic Pydantic validator / deserializer support to parse raw JSON dictionaries into the registered `TConfig` type.

4. **Data Model Changes & JSON Compatibility:**
   - `SceneryModel.drawings` and `MovingCharacterDrawingModel.movement` use polymorphic deserialization powered by the respective registries.
   - 100% backward-compatible with existing scene JSON files and schemas (`data/scenes/*.json`).

5. **External Extensibility Example (`src/game/` or Plugins):**
   - External game code can register new movements and drawables without touching `pacframework`:
     ```python
     @movement_registry.register("chase_player")
     class ChasePlayerController(BaseMovementController):
         config_model = ChasePlayerConfig
         ...
     ```

- **ADR Reference:** (To be created if required by architectural alignment)

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (including `ARC-LAY-004` and `ARC-LAY-005` clean layer boundaries where drawing models reside in `pacframework.core.scene.drawings` and rendering logic in `pacframework.rendering.drawables`).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Component Registry Infrastructure (`src/pacframework/core/components/`)**
  - [NEW] [registry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/components/registry.py)
  - [NEW] [movement.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/components/movement.py)
  - [NEW] [drawable.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/components/drawable.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/components/__init__.py)
- [x] **Component: Movement Controllers (`src/pacframework/core/navigation/controllers/`)**
  - [NEW] [base.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/base.py)
  - [NEW] [patrol.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/patrol.py)
  - [NEW] [ellipse.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/ellipse.py)
  - [NEW] [stationary.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/stationary.py)
  - [NEW] [destination.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/destination.py)
  - [NEW] [destination.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/destination.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/__init__.py)
  - [DELETE] `movement_controller.py` (legacy shim removed)
- [x] **Component: Scene Drawings & Polymorphic Deserialization (`src/pacframework/core/scene/` & `src/pacframework/core/json/`)**
  - [NEW] [drawings.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/drawings.py)
  - [NEW] [registry_deserializer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/registry_deserializer.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
- [x] **Component: Drawables Rendering (`src/pacframework/rendering/drawables/`)**
  - [NEW] [base.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/base.py)
  - [NEW] [static_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/static_image.py)
  - [NEW] [moving_character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/moving_character.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/__init__.py)
  - [NEW] [entity_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/entity_renderer.py)
  - [DELETE] `renderers.py` (legacy shim removed)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/__init__.py)

#### Test Code Changes
- [x] **Functional Tests**
  - [NEW] [test_component_registry_extensibility.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_component_registry_extensibility.py)

### 3. Execution Log / Notes
- Separated pure drawing data models into `pacframework.core.scene.drawings` to respect clean architecture layering constraints (`ARC-LAY-004`/`ARC-LAY-005`), preventing `core` from depending on `arcade` or `rendering`.
- Implemented `ComponentRegistry` with generic type parameters, factory dispatch, dynamic Pydantic validator, and decorator API.
- Refactored `SceneSection` to remove hardcoded `if/elif` branches and use `drawable_registry.create(drawing_model)` dynamically.
- Refactored `MovingCharacterRenderer` to create movement controllers dynamically via `movement_registry.create(movement_model)`.
- Fully unified all built-in component auto-registration at a single central point in `src/pacframework/__init__.py`.
- Purged all legacy backward compatibility aliases and deleted deprecated shim files (`movement_controller.py`, `renderers.py`).
- Added and updated architectural guidelines (`ARC-GAM-004`) and specification reference document `docs/product/architecture/registry.md`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Full QA Suite:** `poetry run python run_qa.py` (Ruff Format, Ruff Lint, Pyright Type Check, Pytest + Coverage: All Passed)

### 2. Compliance Check
- [x] Layer boundaries are respected (Verified via compliance layer test suite).
- [x] Test coverage meets framework requirements (91 passed tests).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure QA Check
========================================================================
  Ruff Format Check: PASSED
  Ruff Lint Check: PASSED
  Pyright Type Check: PASSED
  Pytest + Coverage: PASSED (91 passed, 0 failures)
========================================================================
  SUMMARY: All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-059-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

