---
id: ARC-SCENE-AND-SCENERY
title: Scene And Scenery
type: architecture
status: approved
description: Architecture specification for Scene And Scenery.
tags: [architecture, subsystem, scene, and, scenery]
---

# Subsystem: Scene, Scenery & Layer Pipeline

## 1. Overview & Motivation

> [!NOTE]
> For the comprehensive specification of scene structures, declarative schema attributes, and the 3-pillar taxonomy, see the canonical [Scene Data Model Specification](../scene_data_model.md).

A scene in a Point & Click adventure is far more than a static background image. It represents a **multi-layered, interactive space** comprising several components:
- **Parallax Layers:** Backgrounds (mountains, sky), main gameplay level, and foreground elements (trees, door frames).
- **Dynamic Scenery Objects:** Animated fireplaces, flickering lamps, waving banners (`SceneryModel`).
- **Perspective Scaling:** Characters scale dynamically based on vertical depth (`PerspectiveScalingModel`).
- **Depth Sorting (Y-Sorting):** Entities positioned farther down the screen (closer to the camera lens) render in front of objects farther up toward the horizon.

```mermaid
graph TD
    subgraph CoreModels ["1. Declarative Pydantic Models (core/scene/models.py)"]
        SceneModel["SceneModel (ID, Name, WorldBounds)"]
        SceneryModel["SceneryModel (ID, Position, Layer, Condition)"]
        LayerModel["SceneryLayerModel (Parallax, Z-Index)"]
        PerspModel["PerspectiveScalingModel (Min/Max Scale, Y-Bounds)"]
    end

    subgraph CoreLogic ["2. Headless Scene Management (core/scene/scene_manager.py)"]
        Manager["SceneManager (State, Transitions, Lifecycle)"]
        Entity["PlayerCharacterEntity / SceneryEntity"]
    end

    subgraph RenderingLayer ["3. Graphics & Layer Pipeline (rendering/ & presentation/)"]
        LayerPipeline["Layer-Rendering Pipeline (Parallax + Y-Sort)"]
        SceneSection["SceneSection (Arcade Section)"]
    end

    SceneModel --> Manager
    SceneryModel --> Manager
    PerspModel --> Entity
    Manager --> LayerPipeline
    LayerPipeline --> SceneSection
```

---

## 2. Layer & Render Pipeline

During each frame, scene layers render in strict sequential order:

```text
┌─────────────────────────────────────────────────────────────┐
│ 1. BACKGROUND LAYER (Parallax Factor < 1.0, e.g. 0.3)       │  -> Mountains, clouds
├─────────────────────────────────────────────────────────────┤
│ 2. SCENERY BACKGROUND (Static Background Props)             │  -> Wall shelves, windows
├─────────────────────────────────────────────────────────────┤
│ 3. MAIN GAMEPLAY LAYER (Parallax Factor = 1.0, Y-SORTED)    │
│    - Static & animated props (e.g. table at Y=100)          │
│    - Player character (at Y=120 -> behind table)            │  -> Y-Sorting!
│    - NPC guard (at Y=80 -> in front of table)               │
├─────────────────────────────────────────────────────────────┤
│ 4. FOREGROUND LAYER (Parallax Factor > 1.0, e.g. 1.3)       │  -> Columns, hanging vines
├─────────────────────────────────────────────────────────────┤
│ 5. DEBUG / GUI OVERLAY                                      │  -> Walkboxes, UI bars
└─────────────────────────────────────────────────────────────┘
```

### Y-Sorting
On the gameplay layer, an entity's **ground pivot (foot position)** dictates draw order:
- Lower Y coordinate = Closer to the camera = Drawn later (on top).
- Higher Y coordinate = Farther toward the horizon = Drawn earlier (behind).

---

## 3. Perspective Scaling (`PerspectiveScalingModel`)

To convey visual depth across rooms, characters scale smoothly as they traverse the walkable area:

```mermaid
graph LR
    Far["Deep in room: Y = 300<br/>scale = 0.6 (Small)"]
    Near["Front of room: Y = 50<br/>scale = 1.2 (Large)"]
    Far -->|Linear Interpolation / Y-Mapping| Near
```

### Scaling Formula:
$$\text{scale}(y) = \text{min\_scale} + \frac{y - \text{min\_y}}{\text{max\_y} - \text{min\_y}} \cdot (\text{max\_scale} - \text{min\_scale})$$

### Global Scene Perspective Scaling & Resolution Hierarchy (`resolve_perspective_scaling`)
`SceneryModel.perspective_scaling` defines an optional room-level perspective horizon (`y_near`, `scale_near`, `y_far`, `scale_far`). `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` each declare `is_inheriting_perspective: bool = True` and resolve effective scaling uniformly via `pacframework.core.scene.drawings.resolve_perspective_scaling`:
1. **Custom Override:** Entity `perspective_scaling != None` → uses entity override.
2. **Inherit Scene Default:** Entity `perspective_scaling is None` and `is_inheriting_perspective is True` → inherits `scene.scenery.perspective_scaling` (or falls back to base `entity.scale` if unset).
3. **Disabled:** Entity `perspective_scaling is None` and `is_inheriting_perspective is False` → disables perspective scaling (always uses base `entity.scale`).

---

## 4. Scene Lifecycle & Transitions (`SceneManager`)

The `SceneManager` handles loading and unloading room data:

```mermaid
sequenceDiagram
    autonumber
    actor Player as Player
    participant GM as GameplayView
    participant SM as SceneManager
    participant Loader as SceneLoader
    participant Ink as InkRunner

    Player->>GM: Click entrance (Entrance: "door_to_hall")
    GM->>SM: change_scene("scene_hall", entrance_id="from_courtyard")
    SM->>Loader: load_scene_json("data/scenes/scene_hall.json")
    Loader-->>SM: SceneModel
    SM->>SM: Unload old drawables & textures
    SM->>SM: Initialize new scenery, hotspots & walkbox
    SM->>SM: Position player at target entrance ("from_courtyard")
    SM->>Ink: Update narrative flag (e.g. current_scene = "scene_hall")
    SM-->>GM: Scene active & ready to render
```

---

## 5. Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Core** | `core/scene/models.py` | `SceneModel`, `SceneryModel`, `SceneryLayerModel`, `PerspectiveScalingModel` | Declarative data models for room structure and perspective scaling. |
| **Core** | `core/scene/entities.py` | `PlayerCharacterEntity`, `MovingEntity`, `Entity` | Headless physical entities (position, kinematics, bounding boxes). |
| **Core** | `core/scene/scene_manager.py` | `SceneManager` | Lifecycle management for scene transitions, active hotspots, and scenery states. |
| **Rendering** | `rendering/drawables/` | `*Drawable` | Runtime graphical elements across scene layers. |
| **Presentation** | `presentation/ui/scene_section.py` | `SceneSection` | Arcade UI Section for rendering scenes and receiving clicks. |
| **Debug** | `debug/scene_overlay.py` | `SceneDebugOverlay` | Diagnostic rendering for room boundaries, layer offsets, and pivots. |
