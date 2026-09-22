---
id: TASK-039
title: Refactor Scene Models and Rendering Responsibilities
type: task
status: completed
task_type: REFACTORING
description: Decouple data loading, gameplay state, and rendering in the framework by introducing a stateless SceneLoader in `pacframework.json.loader` and moving debug state to SceneSection.
tags: [task, refactoring, refactor, scene, models]
conversation_id: 0187c8d9-05e9-4160-a825-9ddef56ce2b0
---

# TASK-039: Refactor Scene Models and Rendering Responsibilities

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Active Guidelines: [COD-PYT-001](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0187c8d9-05e9-4160-a825-9ddef56ce2b0`
  - **Design & Thought Log:** [TASK-039-thoughts.md](../../../scratch/TASK-039-thoughts.md)
  - **Execution Logs Archive:** [TASK-039-logs.zip](./TASK-039-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple data loading, gameplay states, and rendering in the framework:
- Introduce a stateless `SceneLoader` in `pacframework.json.loader` to parse and validate JSON scenes.
- `SceneManager` retains gameplay state management (active scene, collision queries `is_walkable`, `get_hotspot_at`).
- `debug_mode` (formerly in `SceneManager`) is moved to presentation layer (`SceneSection`) as it purely controls debug visualization.
- Cache `StaticImageSceneryRenderer` and textures in `SceneSection` to prevent per-frame reloading.

### 2. Functional & Technical Acceptance Criteria
- [x] `SceneManager` no longer contains `draw_background()`, `draw_foreground()`, or `draw_debug()` methods.
- [x] `SceneManager` delegates JSON loading to stateless `SceneLoader` in the `json` package.
- [x] `SceneManager` no longer holds `debug_mode` flag. This flag is managed by `SceneSection`.
- [x] `SceneSection` instantiates `StaticImageSceneryRenderer` and loads textures only during scene changes (caching).
- [x] All existing tests verify correct behavior.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Class Diagram
```mermaid
    class SceneModel {
        +id: str
        +player: PlayerSceneModel
        +scenery: SceneryModel
        +hotspots: List~HotspotModel~
    }
    class Drawable {
        <<interface>>
        +get_ground_pivot() int
        +draw() void
    }
    class StaticImageSceneryRenderer {
        -model: StaticImageDrawingModel
        -texture: arcade.Texture
        +get_ground_pivot() int
        +draw() void
    }
    class SceneManager {
        +current_scene: SceneModel
        +load_scene(scene_id)
    }
    class SceneSection {
        +scene_manager: SceneManager
        +background_texture: arcade.Texture
        +foreground_texture: arcade.Texture
        +scenery_renderers: List~Drawable~
        +on_draw()
        +update_scene_assets()
    }

    SceneModel *-- SceneryModel
    StaticImageSceneryRenderer ..|> Drawable
    SceneSection --> Drawable
    SceneSection --> SceneManager
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Implementation matches specified diagram above.
- [x] Separation of concerns between data structure, state management, and visualization strictly preserved.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.json**
  - [NEW] [loader.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/json/loader.py)
- [x] **Component: pacframework.scene**
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Compliance Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis:** `poetry run ruff check src/ tests/` and `poetry run pyright src/`

### 2. Compliance Check
- [x] `SceneManager` has no dependencies on Arcade rendering methods.
- [x] Caching in `SceneSection` operates performantly.

### 3. Test & Verification Output
```bash
55 passed, 116 warnings in 6.17s
All checks passed!
Ruff Format Check: PASSED
Ruff Lint Check: PASSED
Pyright Type Check: PASSED
Pytest + Coverage: PASSED
```

---

## IV. Post-Implementation & Archiving
- [x] Execute archiving upon completion.
