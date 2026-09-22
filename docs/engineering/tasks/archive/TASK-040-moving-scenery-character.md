---
id: TASK-040
title: Implement Moving Scenery Character (Old Man) and Sprite Hierarchy Refactoring
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Add an autonomously moving character ("Old Man") to the game scene, refactoring sprite and movement hierarchies with shared base abstractions.
tags: [task, feature_implementation, moving, scenery, character]
conversation_id: 0187c8d9-05e9-4160-a825-9ddef56ce2b0
---

# TASK-040: Implement Moving Scenery Character (Old Man) and Sprite Hierarchy Refactoring

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Active Guidelines: [COD-PYT-001](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0187c8d9-05e9-4160-a825-9ddef56ce2b0`
  - **Design & Thought Log:** [TASK-040-thoughts.md](../../../scratch/TASK-040-thoughts.md)
  - **Execution Logs Archive:** [TASK-040-logs.zip](./TASK-040-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Add an autonomously moving character ("Old Man") to the game scene.
To model this cleanly and extensibly (for future animations like flames, static, or patrolling objects), design a modular sprite and motion hierarchy. Common logic (such as position, z-order pivot, update loops) between `PlayerCharacter` and the new `SceneryCharacter` is extracted into abstract base classes and components.

### 2. Functional & Technical Acceptance Criteria
- [x] Scene JSON definitions can declare dynamic `ScenerySprite` entries in the `scenery.drawings` array.
- [x] A `ScenerySprite` can specify a movement path (`path` as list of coordinates) and behavior (`loop` / `pingpong` / `once`) in JSON.
- [x] The "Old Man" patrols in a loop (pingpong or loop) between defined coordinates back and forth.
- [x] The engine instantiates an appropriate `Drawable` object for these definitions with an update loop (`update(delta_time)`).
- [x] `PlayerCharacter` and `SceneryCharacter` inherit from a common base class (e.g. `CharacterBase` or `MovingEntity`) to eliminate redundancy.
- [x] All classes implement the `Drawable` protocol.
- [x] Automated tests verify NPC movement and proper deserialization from scene definitions.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Class Hierarchy Design
```mermaid
classDiagram
    class Drawable {
        <<interface>>
        +get_ground_pivot() int
        +draw() void
    }

    class Updatable {
        <<interface>>
        +update(delta_time) void
    }

    class Entity {
        <<abstract>>
        +float x
        +float y
        +float scale
        +get_ground_pivot() int
    }

    class MovingEntity {
        <<abstract>>
        +float speed
        +list~Point~ waypoints
        +update(delta_time) void
    }

    class PlayerCharacter {
        +on_arrival: Callback
        +set_destination(target, walkbox)
    }

    class SceneryCharacter {
        +list~Point~ patrol_path
        +str patrol_mode
        +update(delta_time) void
    }

    class AnimatedScenerySprite {
        +update(delta_time) void
    }

    Entity ..|> Drawable
    MovingEntity --|> Entity
    MovingEntity ..|> Updatable
    PlayerCharacter --|> MovingEntity
    SceneryCharacter --|> MovingEntity
    AnimatedScenerySprite --|> Entity
    AnimatedScenerySprite ..|> Updatable
```

#### JSON Schema Extension (`data/schemas/scene.schema.json`)
A new type for `drawings` is introduced in the JSON schema:
*   `type: "patrolling_character"` or more generic `animated_sprite`.
*   Additional model fields: `image`, `spritesheet_config`, `patrol_path` (list of Points), `patrol_mode` ("pingpong" | "loop").

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Implementation matches specified diagram above.
- [x] Layer separation between data structure, state management, and visualization strictly preserved.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.json**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/json/models.py) (Extending data models for patrolling sprites)
- [x] **Component: pacframework.navigation**
  - [MODIFY] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/character.py) (Hierarchy restructuring)
- [x] **Component: pacframework.scene**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/renderers.py) (Adding renderer/drawable adapter for patrolling character)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py) (Integrating Updatables into game update loop)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_npc_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_npc_movement.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
* Abstractions `Entity` and `MovingEntity` in `character.py` eliminate duplicate logic.
* Pyright type checking completed with 0 errors.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis:** `poetry run ruff check src/ tests/` and `poetry run pyright src/`

### 2. Compliance Check
- [x] NPC character accurately follows designated path.
- [x] Z-order sorting works seamlessly with newly introduced patrolling NPC.

### 3. Test & Verification Output
```bash
58 passed, 116 warnings in 5.94s
All checks passed!
Ruff Format Check: PASSED
Ruff Lint Check: PASSED
Pyright Type Check: PASSED
Pytest + Coverage: PASSED
```

## IV. Post-Implementation & Archiving
- [x] Archiving complete.
