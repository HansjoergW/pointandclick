# Entity, Drawable, and Renderer Hierarchy

## 1. Overview & Core Concept

In `pacframework`, visual objects and interactive scene actors follow a clean separation of concerns:

1. **Entities (`src/pacframework/core/scene/entities.py`):** Pure runtime game-state and kinematics models (spatial coordinates, movement state, kinematics, path targets). They are framework-agnostic regarding specific rendering APIs.
2. **Drawables (`src/pacframework/rendering/drawables/`):** Unified visual units implementing the `Drawable` protocol (`get_ground_pivot()`, `draw()`) participating in the Z-ordered scene rendering pass.
   - **`PlayerDrawable`:** Bridges the global player avatar (`PlayerCharacterEntity`) into the `Drawable` pipeline.
   - **`AnimatedSpriteRenderer` / Scenery Drawables:** JSON-configured scene objects registered in the `drawable_registry` that manage local entities and movement controllers.
3. **Drawing Engine (`EntitySpriteRenderer` in `src/pacframework/rendering/`):** A dedicated, stateless drawing service that translates logical `MovingEntity` instances and their animation state into concrete Arcade draw calls (shadows, LPC/manifest animations, direction mapping, vector fallbacks).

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

    Entity <|-- MovingEntity
    MovingEntity <|-- PlayerCharacterEntity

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
    Drawable <|.. PlayerDrawable

    %% Concrete Drawable Adaptors
    class StaticImageSceneryRenderer {
        +StaticImageDrawingModel model
        +arcade_Texture _texture
        +draw()
        +get_ground_pivot() int
    }

    class AnimatedSpriteRenderer {
        +AnimatedSpriteDrawingModel model
        +MovingEntity entity
        +update(delta_time)
        +draw()
        +get_ground_pivot() int
    }

    class PlayerDrawable {
        +PlayerCharacterEntity player
        +draw()
        +get_ground_pivot() int
    }

    BaseDrawableRenderer <|-- StaticImageSceneryRenderer
    BaseDrawableRenderer <|-- AnimatedSpriteRenderer

    %% Dedicated Stateless Drawing Service
    class EntitySpriteRenderer {
        <<Service>>
        +get_current_direction(entity) AnimationDirection
        +draw_entity(entity)
    }

    AnimatedSpriteRenderer ..> EntitySpriteRenderer : uses to draw
    PlayerDrawable ..> EntitySpriteRenderer : uses to draw
    AnimatedSpriteRenderer *-- MovingEntity : owns
    PlayerDrawable o-- PlayerCharacterEntity : wraps
```

---

## 3. Detailed Component Breakdown

### 3.1 Entities Layer (`pacframework.core.scene.entities`)

- **`Entity`**: The base class for all positioned objects in the scene. Holds `(x, y)`, `scale`, `ground_offset` (for Z-sorting), and `render_y_offset`.
- **`MovingEntity`**: Extends `Entity` with kinematics: `speed`, `facing_angle`, `is_moving`, dynamic perspective scaling, and a pluggable `MovementController` (`DestinationMovementController`, `PatrolMovementController`, `StationaryMovementController`, `EllipseMovementController`, etc.). Serves as the entity for all dynamic scenery objects, NPCs, creatures, and animated props.
- **`PlayerCharacterEntity`**: Specialized `MovingEntity` representing the player avatar, adding player-specific movement commands (`set_destination`) and arrival callbacks.

### 3.2 Drawables & Scenery System (`pacframework.rendering.drawables`)

Drawables are the units rendered during the Z-ordered pass:

- **`PlayerDrawable` (`drawables.player`):** Wraps `PlayerCharacterEntity` and provides `get_ground_pivot()` and `draw()`.
- **`StaticImageSceneryRenderer` (`drawables.static_image`):** Self-contained renderer for static decorative images.
- **`AnimatedSpriteRenderer` (`drawables.animated_sprite`):** Manages a dynamic scenery object (`MovingEntity` + `MovementController`) loaded from scene JSON.

---

## 4. Unified Scene Rendering Pipeline

```mermaid
graph TD
    subgraph Scene_Layer ["Scene Rendering Pass (SceneSection)"]
        SceneSection["SceneSection (Sorted Z-Order Loop)"]
    end

    subgraph Drawables_Layer ["Drawables Pipeline (Uniform List)"]
        PlayerDraw["PlayerDrawable"]
        SceneryDraw["AnimatedSpriteRenderer"]
        StaticDraw["StaticImageSceneryRenderer"]
    end

    subgraph Entities_State ["Logical State"]
        PlayerEntity["PlayerCharacterEntity"]
        SceneryEntity["MovingEntity"]
    end

    subgraph Drawing_Engine ["Stateless Drawing Engine"]
        SpriteRenderer["EntitySpriteRenderer (Arcade Draw Calls)"]
    end

    SceneSection -->|renders all| PlayerDraw
    SceneSection -->|renders all| SceneryDraw
    SceneSection -->|renders all| StaticDraw

    PlayerDraw -->|delegates draw| SpriteRenderer
    PlayerDraw -.->|reads state| PlayerEntity

    SceneryDraw -->|delegates draw| SpriteRenderer
    SceneryDraw -.->|reads state| SceneryEntity

    SpriteRenderer -->|draws textures & shadows| Screen["Arcade Screen"]
    StaticDraw -->|draws static texture| Screen
```

### Key Design Benefits:
1. **Zero Duplication:** `EntitySpriteRenderer` is the single source of truth for rendering any `MovingEntity` (player or NPC):
   - 4-way facing direction calculation.
   - Spritesheet animation (walk, idle, wait, custom actions).
   - Dynamic perspective drop shadows.
   - Vector fallbacks.
2. **Unified `Drawable` Collection:** `SceneSection.on_draw()` treats the player and all scenery objects identically as items implementing `Drawable`.
3. **No Double-Wrapping / Over-Engineering:** `AnimatedSpriteRenderer` does not instantiate another wrapper renderer; it simply invokes `EntitySpriteRenderer.draw_entity(self.entity)`.

---

## 5. Lifecycle & Execution Sequence

```mermaid
sequenceDiagram
    autonumber
    participant SceneSec as SceneSection
    participant PDr as PlayerDrawable
    participant ASR as AnimatedSpriteRenderer
    participant ME as MovingEntity
    participant ESR as EntitySpriteRenderer

    Note over SceneSec,ESR: 1. Update Loop (every frame)
    SceneSec->>ASR: update(delta_time)
    ASR->>ME: update(delta_time)
    Note over ME: MovementController updates position, facing angle & anim_time

    Note over SceneSec,ESR: 2. Render Pass (sorted by get_ground_pivot)
    SceneSec->>PDr: get_ground_pivot()
    SceneSec->>ASR: get_ground_pivot()
    Note over SceneSec: Sorts all drawables by pivot Y descending
    SceneSec->>PDr: draw()
    PDr->>ESR: draw_entity(player)
    SceneSec->>ASR: draw()
    ASR->>ESR: draw_entity(entity)
    Note over ESR: Performs Arcade draw calls for shadow & sprite frame
```
