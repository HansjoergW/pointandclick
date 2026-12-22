---
id: ARC-DRAWABLES-AND-RENDERING
title: Drawables And Rendering
type: architecture
status: approved
description: Architecture specification for Drawables And Rendering.
tags: [architecture, subsystem, drawables, and, rendering]
---

# Subsystem: Drawables, Plugin Registry & Rendering Engine

## 1. Overview & Motivation

The **Drawables & Rendering Subsystem** serves as the graphical execution arm of the framework. To enable future visual effects (e.g. animated particles, light cones, video loops, dynamic fog) without modifying the engine core, the framework implements an **Extensible Plugin Pattern**:

- **Plugin Co-Location:** Each visual component defines its Pydantic configuration model (`*DrawingModel`) and its corresponding runtime class (`*Drawable`) within a single module.
- **Component Registry:** New visual elements register declaratively with the `ComponentRegistry`. The `SceneLoader` instantiates them automatically when deserializing scene JSON files.
- **Stateless Renderers:** Drawables do not invoke raw `arcade.draw_*` calls directly; instead, they delegate to stateless `*Renderer` utilities.

```mermaid
graph TD
    subgraph RegistrySystem ["1. Extensible Plugin Registration"]
        Registry["ComponentRegistry (drawable_registry)"]
        Plugin1["static_image -> StaticImageDrawingModel + StaticImageDrawable"]
        Plugin2["animated_sprite -> AnimatedSpriteDrawingModel + AnimatedSpriteDrawable"]
        Plugin3["moving_image -> MovingImageDrawingModel + MovingImageDrawable"]
    end

    subgraph RuntimeExecution ["2. Runtime Execution (rendering/drawables/)"]
        Drawable["*Drawable (holds DrawingModel + Entity state)"]
        GroundPivot["get_ground_pivot() -> (X, Y) for Y-Sorting"]
    end

    subgraph RenderUtilities ["3. Stateless Renderers (rendering/)"]
        StaticRenderer["StaticImageRenderer (Draw Call)"]
        SpriteRenderer["EntitySpriteRenderer (Draw Call + Scaling)"]
    end

    Plugin1 --> Registry
    Plugin2 --> Registry
    Plugin3 --> Registry
    Registry --> Drawable
    Drawable --> GroundPivot
    Drawable --> StaticRenderer
    Drawable --> SpriteRenderer
```

---

## 2. Plugin Architecture Pattern (`BaseDrawable` & `DrawingBaseModel`)

Each drawable inherits from two base classes in `pacframework/rendering/drawables/base.py`:

```python
# 1. Pydantic schema for scene definition files
class CustomEffectDrawingModel(DrawingBaseModel):
    effect_name: str
    intensity: float = 1.0


# 2. Runtime graphics component
class CustomEffectDrawable(BaseDrawable):

    def __init__(self, model: CustomEffectDrawingModel, entity: Entity) -> None:
        self.model = model
        self.entity = entity

    def get_ground_pivot(self) -> tuple[float, float]:
        """Returns the ground pivot point for layer Y-sorting."""
        return (self.entity.x, self.entity.y)

    def draw(self, x_offset: float = 0.0, y_offset: float = 0.0) -> None:
        """Delegates to a stateless renderer."""
        CustomEffectRenderer.draw(self.model, self.entity, x_offset, y_offset)
```

---

## 3. Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Rendering** | `rendering/drawables/base.py` | `DrawingBaseModel`, `BaseDrawable` | Abstract base class and mandatory contract (`draw`, `get_ground_pivot`). |
| **Rendering** | `rendering/drawables/animated_sprite.py` | `AnimatedSpriteDrawingModel`, `AnimatedSpriteDrawable` | Generic manifest-driven character and scenery animations (see [sprites_and_animations.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/sprites_and_animations.md)). |
| **Rendering** | `rendering/drawables/static_image.py` | `StaticImageDrawingModel`, `StaticImageDrawable` | Static textures and `Object-Sheet Manifest` sub-region props (`image` + optional `object_id`). |
| **Rendering** | `rendering/drawables/moving_image.py` | `MovingImageDrawingModel`, `MovingImageDrawable` | Moving standalone sprites or `Object-Sheet Manifest` sub-regions (`image` + optional `object_id`). |
| **Rendering** | `rendering/object_sheet.py` | `ObjectRegionModel`, `ObjectSheetManifestModel`, `resolve_object_sheet_region`, `load_static_image_texture`, `clear_object_sheet_texture_cache` | Declarative `Object-Sheet Manifest` schema (`DR-007` integers), pure region resolution shared with `pacdesigner`, and cached `arcade.Texture.crop(...)` sub-region loading. |
| **Rendering** | `rendering/static_image_renderer.py` | `StaticImageRenderer` | Executes low-level texture draw calls in Arcade. |
| **Rendering** | `rendering/entity_sprite_renderer.py` | `EntitySpriteRenderer` | Executes optimized sprite draw calls with perspective scaling. |
| **Rendering** | `rendering/layout.py` | `calculate_entity_sprite_rect`, `calculate_drawbox_rect`, `calculate_entity_shadow_rect`, `project_bottom_left_to_top_left` | Pure mathematical functions computing canonical bounding boxes, shadow geometry, and canvas projections. |
| **Debug** | `debug/entity_bounds_overlay.py` | `EntityBoundsDebugOverlay` | Renders bounding boxes, pivots, and entity footprints. |

---

## 4. Canonical Layout Geometry & Tooling Parity

To prevent visual drift between the runtime engine (Arcade) and authoring tools (such as `pacdesigner` using PySide6/Qt), all spatial bounding box calculations across all four visual placement categories are factored out into pure, platform-agnostic mathematical functions in `pacframework.rendering.layout`:

1. **Sprites with Ground Pivot & Elevation:**
   - `calculate_entity_sprite_rect(*, x, y, frame_width, frame_height, scale, ground_offset=0.0, render_y_offset=0.0)` $\to$ `(min_x, min_y, width, height)` in bottom-left game space, factoring in ground offset and unscaled altitude offsets.
2. **Entity Drop Shadows:**
   - `calculate_entity_shadow_rect(*, x, y, radius, scale_factor=1.0)` $\to$ `(min_x, min_y, width, height)` in bottom-left game space for the drop-shadow ellipse.
3. **Static Images & Drawbox Objects:**
   - `calculate_drawbox_rect(*, bottom_left_x, bottom_left_y, top_right_x, top_right_y)` $\to$ `(min_x, min_y, width, height)` and canonical ground pivot `(pivot_x, pivot_y)`.
4. **Deterministic Top-Left Projection:**
   - `project_bottom_left_to_top_left(*, x, y, width, height, scene_height)` $\to$ `(canvas_x, canvas_y, width, height)` mapping canonical game rectangles into top-left canvas space (`canvas_y = scene_height - (y + height)`).
5. **Full-Frame Scene Canvas Layers:**
   - Full scene extent `(0.0, 0.0, scene_width, scene_height)`.

Both `EntitySpriteRenderer` / `StaticImageRenderer` (Arcade) and `pacdesigner` canvas elements (`DrawableElement`, `PlayerCharacterElement`) must consume these canonical layout functions as the single source of truth.
