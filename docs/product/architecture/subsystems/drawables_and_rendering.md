---
id: ARC-DRAWABLES-AND-RENDERING
title: Drawables And Rendering
type: architecture
status: approved
description: Architecture specification for Drawables And Rendering.
tags: [architecture, subsystem, drawables, and, rendering]
---

# Subsystem: Drawables, Plugin Registry & Rendering Engine

## 1. Überblick & Motivation

Das **Drawables & Rendering Subsystem** ist das grafische Ausführungsorgan des Frameworks. Um zukünftige visuelle Effekte (z. B. animierte Partikel, Lichtkegel, Video-Loops, dynamischen Nebel) ohne Modifikation des Engine-Kerns zu ermöglichen, setzt das Framework auf ein **Extensible Plugin Pattern**:

- **Plugin-Ko-Lokation:** Jedes visuelle Element definiert sein eigenes Pydantic-Konfigurationsmodell (`*DrawingModel`) und die zugehörige Laufzeitklasse (`*Drawable`) in einem einzigen Modul.
- **Component Registry:** Neue visuelle Typen registrieren sich deklarativ in der `ComponentRegistry`. Der `SceneLoader` instanziiert sie automatisch beim Parsen von Szenen-JSONs.
- **Stateless Renderers:** Drawables führen keine direkten `arcade.draw_*` Low-Level-Befehle aus, sondern delegieren an zustandslose `*Renderer`-Utilities.

```mermaid
graph TD
    subgraph RegistrySystem["1. Extensible Plugin Registration"]
        Registry["ComponentRegistry (drawable_registry)"]
        Plugin1["static_image -> StaticImageDrawingModel + StaticImageDrawable"]
        Plugin2["animated_sprite -> AnimatedSpriteDrawingModel + AnimatedSpriteDrawable"]
        Plugin3["moving_image -> MovingImageDrawingModel + MovingImageDrawable"]
    end

    subgraph RuntimeExecution["2. Laufzeit-Ausführung (rendering/drawables/)"]
        Drawable["*Drawable (hält DrawingModel + Entity-Zustand)"]
        GroundPivot["get_ground_pivot() -> (X, Y) für Y-Sorting"]
    end

    subgraph RenderUtilities["3. Stateless Renderer (rendering/)"]
        StaticRenderer["StaticImageRenderer (Draw Call)"]
        SpriteRenderer["EntitySpriteRenderer (Draw Call + Skalierung)"]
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

## 2. Das Plugin-Muster im Detail (`BaseDrawable` & `DrawingBaseModel`)

Jedes neue Drawable erbt von zwei Basisklassen in `pacframework/rendering/drawables/base.py`:

```python
# 1. Pydantic-Schema für die JSON-Szenendatei
class CustomEffectDrawingModel(DrawingBaseModel):
    effect_name: str
    intensity: float = 1.0

# 2. Laufzeit-Grafikkomponente
class CustomEffectDrawable(BaseDrawable):
    def __init__(self, model: CustomEffectDrawingModel, entity: Entity) -> None:
        self.model = model
        self.entity = entity

    def get_ground_pivot(self) -> tuple[float, float]:
        """Liefert den Fußpunkt für das Y-Sorting im Layer."""
        return (self.entity.x, self.entity.y)

    def draw(self, x_offset: float = 0.0, y_offset: float = 0.0) -> None:
        """Delegiert an einen zustandslosen Renderer."""
        CustomEffectRenderer.draw(self.model, self.entity, x_offset, y_offset)
```

---

## 3. Schichten-Zuordnung

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Rendering** | `rendering/drawables/base.py` | `DrawingBaseModel`, `BaseDrawable` | Abstrakte Basisklasse und Pflicht-Protokoll (`draw`, `get_ground_pivot`). |
| **Rendering** | `rendering/drawables/animated_sprite.py` | `AnimatedSpriteDrawingModel`, `AnimatedSpriteDrawable` | LPC- und Spritesheet-Animationen mit Richtungswechseln. |
| **Rendering** | `rendering/drawables/static_image.py` | `StaticImageDrawingModel`, `StaticImageDrawable` | Statische Texturen und Hintergrunddekorationen. |
| **Rendering** | `rendering/drawables/moving_image.py` | `MovingImageDrawingModel`, `MovingImageDrawable` | Bewegte Einzelbilder (z. B. Schiffe, Wolken). |
| **Rendering** | `rendering/static_image_renderer.py` | `StaticImageRenderer` | Führt Low-Level-Textur-Drawcalls in Arcade aus. |
| **Rendering** | `rendering/entity_sprite_renderer.py` | `EntitySpriteRenderer` | Führt optimierte Sprite-Drawcalls mit Skalierung aus. |
| **Debug** | `debug/entity_bounds_overlay.py` | `EntityBoundsDebugOverlay` | Zeichnet visuelle Begrenzungsboxen, Pivots und Footprints. |
