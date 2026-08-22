# Entity, Drawable, and Renderer Hierarchy

## 1. Overview & Core Concept

In `pacframework`, visual objects and interactive scene actors follow a clean separation of concerns:

1. **Entities (`src/pacframework/core/scene/entities.py`):** Pure runtime game-state and kinematics models (`Entity`, `StaticSceneryEntity`, `MovingEntity`, `PlayerCharacterEntity`). They manage spatial coordinates, bounding boxes, speed, angles, and waypoints without any dependency on rendering libraries.
2. **Drawables (`src/pacframework/rendering/drawables/`):** Unified visual scene objects implementing the `Drawable` protocol (`get_ground_pivot()`, `draw()`) participating in the Z-ordered scene rendering pass.
   - **`PlayerDrawable`:** Wraps the player avatar (`PlayerCharacterEntity`).
   - **`StaticImageDrawable`:** Wraps a static decorative image (`StaticSceneryEntity` + `BoundingBox`).
   - **`MovingImageDrawable`:** Wraps a moving static image/texture (`MovingEntity` + `MovementController`).
   - **`AnimatedSpriteDrawable`:** Wraps a dynamic/animated scenery object (`MovingEntity` + `MovementController` + `SpriteSheetAnimator`).
3. **Stateless Drawing Engines (`src/pacframework/rendering/`):** Pure rendering utilities executing Arcade draw calls:
   - **`EntitySpriteRenderer`:** Draws animated sprites (shadows, LPC/manifest animations, direction mapping, vector fallbacks).
   - **`StaticImageRenderer`:** Draws static image textures within given bounding boxes.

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
        +set_position(x, y)
        +get_ground_pivot() int
    }

    class StaticSceneryEntity {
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

    Entity <|-- StaticSceneryEntity
    Entity <|-- MovingEntity
    MovingEntity <|-- PlayerCharacterEntity

    %% Protocol / Interface
    class Drawable {
        <<Protocol>>
        +draw()
        +get_ground_pivot() int
    }

    class BaseDrawable {
        <<Abstract>>
        +draw()*
        +update(delta_time)*
        +get_ground_pivot()* int
        +get_relative_bounding_box()* tuple
    }

    Drawable <|.. BaseDrawable
    Drawable <|.. PlayerDrawable

    %% Concrete Drawable Adaptors
    class StaticImageDrawable {
        +StaticImageDrawingModel model
        +StaticSceneryEntity entity
        +arcade_Texture _texture
        +draw()
        +get_ground_pivot() int
    }

    class MovingImageDrawable {
        +MovingImageDrawingModel model
        +MovingEntity entity
        +arcade_Texture _texture
        +update(delta_time)
        +draw()
        +get_ground_pivot() int
    }

    class AnimatedSpriteDrawable {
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

    BaseDrawable <|-- StaticImageDrawable
    BaseDrawable <|-- MovingImageDrawable
    BaseDrawable <|-- AnimatedSpriteDrawable

    %% Dedicated Stateless Drawing Services
    class EntitySpriteRenderer {
        <<Service>>
        +get_current_direction(entity) AnimationDirection
        +draw_entity(entity)
    }

    class StaticImageRenderer {
        <<Service>>
        +draw_texture(texture, drawbox)
    }

    AnimatedSpriteDrawable ..> EntitySpriteRenderer : uses to draw
    PlayerDrawable ..> EntitySpriteRenderer : uses to draw
    StaticImageDrawable ..> StaticImageRenderer : uses to draw
    MovingImageDrawable ..> StaticImageRenderer : uses to draw
    AnimatedSpriteDrawable *-- MovingEntity : owns
    MovingImageDrawable *-- MovingEntity : owns
    StaticImageDrawable *-- StaticSceneryEntity : owns
    PlayerDrawable o-- PlayerCharacterEntity : wraps
```

---

## 3. Detailed Component Breakdown

### 3.1 Entities Layer (`pacframework.core.scene.entities`)

- **`Entity`**: The base class for all positioned objects in the scene. Holds `(x, y)`, `scale`, `ground_offset` (for Z-sorting), and `render_y_offset`.
- **`StaticSceneryEntity`**: Represents stationary objects (props, signs, stationary scenery).
- **`MovingEntity`**: Extends `Entity` with kinematics: `speed`, `facing_angle`, `is_moving`, dynamic perspective scaling, and a pluggable `MovementController` (`DestinationMovementController`, `PatrolMovementController`, `StationaryMovementController`, `EllipseMovementController`, etc.).
- **`PlayerCharacterEntity`**: Specialized `MovingEntity` representing the player avatar, adding player-specific movement commands (`set_destination`) and arrival callbacks.

### 3.2 Drawables & Scenery System (`pacframework.rendering.drawables`)

Drawables are the units rendered during the Z-ordered pass:

- **`PlayerDrawable` (`drawables.player`):** Wraps `PlayerCharacterEntity` and provides `get_ground_pivot()` and `draw()`.
- **`StaticImageDrawable` (`drawables.static_image`):** Holds a `StaticSceneryEntity` and uses `StaticImageRenderer` to draw static textures.
- **`MovingImageDrawable` (`drawables.moving_image`):** Holds a `MovingEntity` and uses `StaticImageRenderer` to draw a moving texture along a path.
- **`AnimatedSpriteDrawable` (`drawables.animated_sprite`):** Manages a dynamic scenery object (`MovingEntity` + `MovementController`) and uses `EntitySpriteRenderer` for frame animation.

---

## 4. Unified Scene Rendering Pipeline

```mermaid
graph TD
    subgraph Scene_Layer ["Scene Rendering Pass (SceneSection)"]
        SceneSection["SceneSection (Sorted Z-Order Loop)"]
    end

    subgraph Drawables_Layer ["Drawables Pipeline (Uniform List)"]
        PlayerDraw["PlayerDrawable"]
        AnimatedDraw["AnimatedSpriteDrawable"]
        MovingImageDraw["MovingImageDrawable"]
        StaticDraw["StaticImageDrawable"]
    end

    subgraph Entities_State ["Logical State"]
        PlayerEntity["PlayerCharacterEntity"]
        MovingEntityState["MovingEntity"]
        StaticEntityState["StaticSceneryEntity"]
    end

    subgraph Drawing_Engine ["Stateless Drawing Services"]
        SpriteRenderer["EntitySpriteRenderer"]
        StaticRenderer["StaticImageRenderer"]
    end

    SceneSection -->|renders all| PlayerDraw
    SceneSection -->|renders all| AnimatedDraw
    SceneSection -->|renders all| MovingImageDraw
    SceneSection -->|renders all| StaticDraw

    PlayerDraw -->|delegates draw| SpriteRenderer
    PlayerDraw -.->|reads state| PlayerEntity

    AnimatedDraw -->|delegates draw| SpriteRenderer
    AnimatedDraw -.->|reads state| MovingEntityState

    MovingImageDraw -->|delegates draw| StaticRenderer
    MovingImageDraw -.->|reads state| MovingEntityState

    StaticDraw -->|delegates draw| StaticRenderer
    StaticDraw -.->|reads state| StaticEntityState

    SpriteRenderer -->|draws textures & shadows| Screen["Arcade Screen"]
    StaticRenderer -->|draws textures| Screen
```

### Key Design Benefits:
1. **Zero Duplication:** `EntitySpriteRenderer` and `StaticImageRenderer` are single sources of truth for draw calls.
2. **Unified `Drawable` Collection:** `SceneSection.on_draw()` treats all scene elements identically via the `Drawable` interface.
3. **Orthogonal Entities:** All visual scene objects have an underlying `Entity` (`StaticSceneryEntity` or `MovingEntity`) holding spatial coordinates.

---

## 5. Lifecycle & Execution Sequence

```mermaid
sequenceDiagram
    autonumber
    participant SceneSec as SceneSection
    participant PDr as PlayerDrawable
    participant ASD as AnimatedSpriteDrawable
    participant MID as MovingImageDrawable
    participant SID as StaticImageDrawable
    participant ME as MovingEntity
    participant ESR as EntitySpriteRenderer
    participant SIR as StaticImageRenderer

    Note over SceneSec,SIR: 1. Update Loop (every frame)
    SceneSec->>ASD: update(delta_time)
    ASD->>ME: update(delta_time)
    SceneSec->>MID: update(delta_time)
    MID->>ME: update(delta_time)

    Note over SceneSec,SIR: 2. Render Pass (sorted by get_ground_pivot)
    SceneSec->>PDr: get_ground_pivot()
    SceneSec->>ASD: get_ground_pivot()
    SceneSec->>MID: get_ground_pivot()
    SceneSec->>SID: get_ground_pivot()
    Note over SceneSec: Sorts all drawables by pivot Y descending
    SceneSec->>PDr: draw()
    PDr->>ESR: draw_entity(player)
    SceneSec->>ASD: draw()
    ASD->>ESR: draw_entity(entity)
    SceneSec->>MID: draw()
    MID->>SIR: draw_texture(texture, drawbox)
    SceneSec->>SID: draw()
    SID->>SIR: draw_texture(texture, drawbox)
```
