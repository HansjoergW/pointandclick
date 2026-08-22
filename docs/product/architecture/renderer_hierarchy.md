# Entity, Drawable, and Renderer Hierarchy

## 1. Overview & Core Concept

In `pacframework`, visual objects and interactive scene actors follow a clean separation of concerns:

1. **Entities (`src/pacframework/core/scene/entities.py`):** Pure runtime game-state and logic models (spatial coordinates, movement state, kinematics, path targets). They are framework-agnostic regarding specific rendering APIs.
2. **Drawables / Scenery Components (`src/pacframework/rendering/drawables/`):** JSON-configurable scene objects registered in the `drawable_registry`. Each drawable pairs a declarative Pydantic configuration model with a lifecycle adapter class (`BaseDrawableRenderer`).
3. **Primitive/Dedicated Renderers (`src/pacframework/rendering/`):** Dedicated rendering engines (such as `MovingEntityRenderer`) that translate logical entities and animation states into concrete visual draw calls in Arcade.

---

## 2. Structural & Class Relationships

```mermaid
classDiagram
    %% Core Entity Layer
    class Entity {
        +float x
        +float y
        +float scale
        +float ground_offset
        +float render_y_offset
        +set_position(x, y)
        +get_ground_pivot() int
    }

    class MovingEntity {
        +float speed
        +float facing_angle
        +bool is_moving
        +MovementController movement_controller
        +SpriteSheetAnimator animator
        +update(delta_time)
    }

    class PlayerCharacterEntity {
        +set_destination(target, walkbox, on_arrival)
    }

    class DynamicSceneryEntity {
        +list patrol_path
        +str patrol_mode
    }

    Entity <|-- MovingEntity
    MovingEntity <|-- PlayerCharacterEntity
    MovingEntity <|-- DynamicSceneryEntity

    %% Protocol / Interface
    class Drawable {
        <<Protocol>>
        +draw()
        +get_ground_pivot() int
    }

    class BaseDrawableRenderer {
        <<Abstract>>
        +draw()*
        +update(delta_time)*
        +get_ground_pivot()* int
        +get_relative_bounding_box()* tuple
    }

    Drawable <|.. BaseDrawableRenderer

    %% Concrete Drawable Adaptors
    class StaticImageSceneryRenderer {
        +StaticImageDrawingModel model
        +arcade_Texture _texture
        +draw()
        +get_ground_pivot() int
    }

    class AnimatedSpriteRenderer {
        +AnimatedSpriteDrawingModel model
        +DynamicSceneryEntity character
        +MovingEntityRenderer _renderer
        +update(delta_time)
        +draw()
        +get_ground_pivot() int
    }

    BaseDrawableRenderer <|-- StaticImageSceneryRenderer
    BaseDrawableRenderer <|-- AnimatedSpriteRenderer

    %% Dedicated Concrete Renderer
    class MovingEntityRenderer {
        +MovingEntity entity
        +get_current_direction() AnimationDirection
        +draw()
        +get_ground_pivot() int
    }

    Drawable <|.. MovingEntityRenderer
    AnimatedSpriteRenderer *-- MovingEntityRenderer : delegates draw
    AnimatedSpriteRenderer *-- DynamicSceneryEntity : owns entity instance
    MovingEntityRenderer o-- MovingEntity : renders
```

---

## 3. Detailed Component Breakdown

### 3.1 Entities Layer (`pacframework.core.scene.entities`)

- **`Entity`**: The base class for all positioned objects in the scene. Holds `(x, y)`, `scale`, `ground_offset` (for Z-sorting), and `render_y_offset`.
- **`MovingEntity`**: Extends `Entity` with kinematics: `speed`, `facing_angle`, `is_moving`, dynamic perspective scaling, and a pluggable `MovementController` (`DestinationMovementController`, `PatrolMovementController`, `StationaryMovementController`, etc.).
- **`PlayerCharacterEntity`**: Specialized `MovingEntity` representing the player avatar, controlled by user input and pathfinding.
- **`DynamicSceneryEntity`**: Autonomous `MovingEntity` representing NPCs, creatures, or animated props.

### 3.2 Drawables & Scenery System (`pacframework.rendering.drawables`)

Drawables are the units instantiated by the scene loader from scene JSON definitions:

- **Configuration Model (`DrawingBaseModel`):** Pydantic model parsed from scene JSON (e.g. `StaticImageDrawingModel`, `AnimatedSpriteDrawingModel`).
- **Drawable Lifecycle Adapter (`BaseDrawableRenderer`):** Implements `Drawable` (`draw()`, `get_ground_pivot()`) plus lifecycle hooks (`update(delta_time)`).

#### Static Objects vs. Dynamic Animated Sprites:
- **`StaticImageSceneryRenderer`:** A lightweight self-contained renderer. It loads an image texture and draws it directly within a configured `BoundingBox`.
- **`AnimatedSpriteRenderer`:** A **composition wrapper / bridge**. It instantiates and manages the lifecycle of:
  1. A `MovementController` (from `movement_registry`).
  2. A `DynamicSceneryEntity` (runtime state and kinematics).
  3. A `MovingEntityRenderer` (to delegate sprite/shadow rendering).

---

## 4. Why `AnimatedSpriteRenderer` uses `MovingEntityRenderer` (Composition vs. Duplication)

```mermaid
graph TD
    subgraph Scene_Layer ["Scene & Section Pass"]
        SceneSection["SceneSection (Z-Order Loop)"]
    end

    subgraph Player_Subsystem ["Player Rendering"]
        PlayerEntity["PlayerCharacterEntity (Entity)"]
        PlayerRenderer["MovingEntityRenderer"]
    end

    subgraph Scenery_Subsystem ["Scenery NPC / Props (Drawable Registry)"]
        SceneryDrawable["AnimatedSpriteRenderer (Drawable Adapter)"]
        SceneryEntity["DynamicSceneryEntity (Entity)"]
        DelegatedRenderer["MovingEntityRenderer (Internal Helper)"]
    end

    SceneSection -->|draws player| PlayerRenderer
    PlayerRenderer -->|reads state & spritesheet| PlayerEntity

    SceneSection -->|draws scenery objects| SceneryDrawable
    SceneryDrawable -->|update logic| SceneryEntity
    SceneryDrawable -->|delegates draw| DelegatedRenderer
    DelegatedRenderer -->|reads state & spritesheet| SceneryEntity
```

### Key Design Benefits:
1. **Single Source of Truth for Character & Sprite Drawing:** `MovingEntityRenderer` contains all sprite animation and facing logic:
   - Calculating 4-way facing direction from `facing_angle` (North, South, East, West).
   - Animating walk / wait / custom actions via `SpriteSheetAnimator` (LPC or Manifest spritesheets).
   - Drawing elliptical drop shadows scaled with perspective.
   - Vector fallback rendering when no spritesheet is available.
2. **Reuse across Player and Scenery:** Both `PlayerCharacterEntity` (in `GameplayView`) and `DynamicSceneryEntity` (inside `AnimatedSpriteRenderer`) share the exact same visual representation and animation rules without duplicating code.
3. **Uniform Scene Drawing Interface:** `SceneSection` iterates over all objects implementing the `Drawable` protocol (`get_ground_pivot()`, `draw()`) and draws them in sorted Z-order.

---

## 5. Lifecycle & Execution Sequence

```mermaid
sequenceDiagram
    autonumber
    participant SceneSec as SceneSection
    participant ASR as AnimatedSpriteRenderer
    participant DSE as DynamicSceneryEntity
    participant Ctrl as MovementController
    participant MER as MovingEntityRenderer

    Note over SceneSec,MER: 1. Update Loop (every frame)
    SceneSec->>ASR: update(delta_time)
    ASR->>DSE: update(delta_time)
    DSE->>Ctrl: update(delta_time, entity=DSE)
    Note over Ctrl,DSE: Controller updates position (x, y), angle, and animation state

    Note over SceneSec,MER: 2. Render Pass (sorted by get_ground_pivot)
    SceneSec->>ASR: get_ground_pivot()
    ASR->>DSE: get_ground_pivot()
    DSE-->>SceneSec: returns Y coordinate
    SceneSec->>ASR: draw()
    ASR->>MER: draw()
    MER->>DSE: reads (x, y), current_scale, animator, facing_angle
    MER->>MER: renders shadow & active texture frame via arcade
```
