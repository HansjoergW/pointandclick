---
id: ARC-RENDERER-HIERARCHY
title: Renderer Hierarchy
type: architecture
status: approved
description: Architecture specification for Renderer Hierarchy.
tags: [architecture, subsystem, renderer, hierarchy]
---

# Entity, Drawable, and Renderer Hierarchy

## 1. Overview & Core Architectural Layers

In `pacframework`, visual scene objects and interactive elements follow a clean multi-tier separation of concerns, anchored by a platform-agnostic **Layout & Geometry** calculation layer:

```mermaid
graph TD
    JSON["Scene JSON Configuration"] -->|"Pydantic Deserialization"| Model["<b>1. Model (Data / Config)</b><br/><code>DrawingBaseModel</code>, <code>*DrawingModel</code><br/><i>Stateless data schema & validation</i>"]
    Model -->|"Factory / Instantiation"| Drawable["<b>3. Drawable (Adapter / Orchestrator)</b><br/><code>Drawable</code>, <code>BaseDrawable</code><br/><i>Holds textures, links Entity & Model, implements draw() & update()</i>"]
    Drawable -->|"Instantiates & Registers"| Entity["<b>2. Entity (Pure Logic & Kinematics)</b><br/><code>Entity</code>, <code>MovingEntity</code>, <code>PlayerCharacterEntity</code><br/><i>Coordinates (x,y), speed, waypoints, ground pivot (No Arcade/UI dependencies)</i>"]
    Entity & Model -->|"Spatial inputs (x, y, scale, offsets)"| Layout["<b>Core: Layout Geometry (Pure Math)</b><br/><code>pacframework.rendering.layout</code><br/><i>Canonical bounding boxes & shadows in game space (Pure Python)</i>"]
    Layout -->|"Kanonische Bounding Boxes (min_x, min_y, w, h)"| Renderer["<b>4. Runtime Renderer (Arcade Engine)</b><br/><code>EntitySpriteRenderer</code>, <code>StaticImageRenderer</code><br/><i>Direct Arcade draw calls, GPU batching, shadow rendering</i>"]
    Layout -->|"Kanonische Bounding Boxes (min_x, min_y, w, h)"| EditorTooling["<b>External Tooling (e.g. pacdesigner)</b><br/><code>DrawableElement</code>, <code>PlayerCharacterElement</code><br/><i>Inverted-Y Qt projection & QPainter draw calls</i>"]
```

### Roles & Interplay

| Layer | Responsibility | Typical Classes / Modules | Dependencies |
|---|---|---|---|
| **1. Model** (Data / Config) | Defines and validates deserialized JSON data from scene files (paths, offsets, speeds, polygon bounds). Stateless, pure data container. | `StaticImageDrawingModel`, `AnimatedSpriteDrawingModel`, `MovingImageDrawingModel`, `DrawingBaseModel` | Pydantic (`BaseModel`) |
| **2. Entity** (State & Kinematics) | Manages game-state coordinates `(x, y)`, scale, velocity, waypoints, direction angles, and ground pivot for depth sorting. Completely headless & testable without a window/GPU. | `Entity`, `StaticSceneryEntity`, `MovingEntity`, `PlayerCharacterEntity` | Pure Python, `geometry.py`, movement controllers |
| **Layout** (Pure Geometry Math) | Computes canonical bounding boxes, shadow dimensions, and coordinate projections. Single source of geometric truth shared by runtime and tools. | `calculate_entity_sprite_rect`, `calculate_drawbox_rect`, `calculate_entity_shadow_rect`, `project_bottom_left_to_top_left` in `pacframework.rendering.layout` | Pure Python (no Arcade, no Qt) |
| **3. Drawable** (Adapter & Lifecycle) | Ties Model and Entity together. Holds visual resources (Arcade textures, animators), controls update tick lifecycle, exposes `get_ground_pivot()` for Z-sorting, and delegates drawing. | `PlayerDrawable`, `StaticImageDrawable`, `AnimatedSpriteDrawable`, `MovingImageDrawable` | `BaseDrawable`, `arcade.Texture`, Entity, Model |
| **4. Renderer** (Stateless Drawing) | Performs the actual drawing operations (OpenGL / Arcade draw calls). Stateless helper/utility classes taking texture, scale, rotation, and screen coordinates. | `EntitySpriteRenderer`, `StaticImageRenderer` | `arcade`, `arcade.draw_lrbt_rectangle_textured` |

### Zero-Divergence Invariant & The 4 Visual Placement Categories

Visual scene presentation across runtime and authoring tools is structured into **four canonical visual placement categories**, all governed strictly by `pacframework.rendering.layout`:

1. **Sprites with Ground Pivot & Elevation (Animated Sprites, Player, NPCs, Flying Entities):**
   - Positioned via ground pivot `(x, y)`, base dimensions `(frame_w, frame_h)`, effective scale (base $\times$ perspective), `ground_offset` (e.g. feet alignment), and unscaled `render_y_offset` (altitude).
   - Canonical calculation: `calculate_entity_sprite_rect(...) -> (draw_x, draw_y, draw_w, draw_h)`.
2. **Entity Drop Shadows (Runtime Arcade Only):**
   - Elliptical shadow rendered at the entity's ground contact point in the runtime game engine, dynamically sized by collision radius and perspective scale factor.
   - Canonical calculation: `calculate_entity_shadow_rect(...) -> (draw_x, draw_y, draw_w, draw_h)`.
   - *Editor Policy:* To keep the authoring canvas clean and focused on scene layout, entity drop shadows are omitted on the `pacdesigner` `GamePane` (`F-DSN-CANVAS-008-C-011`).
3. **Static Images & Drawbox Objects (Scenery Objects, Static Props):**
   - Positioned via explicit scene bounding boxes (`drawbox` with `bottom_left` and `top_right` coordinates).
   - Both `StaticImageDrawingModel` and `MovingImageDrawingModel` support standalone image paths as well as `Object-Sheet Manifest` (`.yaml`/`.yml`) paths paired with an explicit `object_id`, delegating path resolution, bounds validation, and cached sub-region cropping to `pacframework.rendering.object_sheet` (`resolve_object_sheet_region` / `load_static_image_texture`) and `StaticDrawing` (`QPixmap.copy(...)`) in `pacdesigner`.
   - Canonical calculation: `calculate_drawbox_rect(...) -> (draw_x, draw_y, draw_w, draw_h)` with canonical ground pivot `(cx, bottom_left.y)`.
4. **Full-Frame Scene Canvas Layers (Background & Foreground):**
   - Full-bleed scene dimensions spanning `(0, 0, scene_width, scene_height)`.

#### Deterministic Projection Rule (Game Space to Top-Left Canvas)
External tools (such as `pacdesigner` using PySide6/Qt) must never guess, re-implement, or approximate layout math. Any bottom-left game space rectangle `(x, y, w, h)` is deterministically projected into top-left canvas space using the canonical helper:
$$\text{project\_bottom\_left\_to\_top\_left}(x, y, w, h, scene\_height) \longrightarrow (\text{canvas\_x}, \text{canvas\_y}, w, h)$$
where:
$$\text{canvas\_x} = x$$
$$\text{canvas\_y} = scene\_height - (y + h)$$

### Typical Flow & Lifecycle
1. **Loading:** `SceneSection` loads JSON data into **Models** via the `drawable_registry`.
2. **Setup:** The registry instantiates a **Drawable** for each model, which creates and owns an underlying **Entity** (and registers the entity in `SceneManager` if it has an `id`).
3. **Update Loop (`update(delta_time)`):** `SceneSection` updates drawables $\rightarrow$ Drawables advance their **Entity** (kinematics, pathfinding, movement controllers).
4. **Render Loop (`draw()`):** `SceneSection` sorts all **Drawables** by `get_ground_pivot()` (Z-ordering) and calls `drawable.draw()` $\rightarrow$ Drawables fetch current state from their **Entity** and invoke the appropriate **Renderer** to draw to the screen.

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
        +get_current_direction(entity) Direction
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
