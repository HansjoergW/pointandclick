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
| **Rendering** | `rendering/drawables/animated_sprite.py` | `AnimatedSpriteDrawingModel`, `AnimatedSpriteDrawable` | LPC and spritesheet animations with directional changes. |
| **Rendering** | `rendering/drawables/static_image.py` | `StaticImageDrawingModel`, `StaticImageDrawable` | Static textures and scene decorations. |
| **Rendering** | `rendering/drawables/moving_image.py` | `MovingImageDrawingModel`, `MovingImageDrawable` | Moving standalone sprites (e.g. ships, floating clouds). |
| **Rendering** | `rendering/static_image_renderer.py` | `StaticImageRenderer` | Executes low-level texture draw calls in Arcade. |
| **Rendering** | `rendering/entity_sprite_renderer.py` | `EntitySpriteRenderer` | Executes optimized sprite draw calls with perspective scaling. |
| **Debug** | `debug/entity_bounds_overlay.py` | `EntityBoundsDebugOverlay` | Renders bounding boxes, pivots, and entity footprints. |
