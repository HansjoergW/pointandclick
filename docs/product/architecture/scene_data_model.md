---
id: ARC-SCENE-DATA-MODEL
title: "Scene Data Model Specification"
type: architecture
status: approved
description: Definitive canonical architecture and schema specification for Point & Click adventure scene data, detailing the 3-pillar taxonomy, entity-component drawings, navigation, audio, and declarative hotspots.
date: 2026-10-28
tags: [architecture, scene, models, data-model, pydantic, schema, pacframework, pacdesigner]
---

# Scene Data Model Specification

## 1. Overview & Architectural Philosophy

A scene in the Point & Click engine represents a self-contained, data-driven room (`room_*.yaml` or `*.json`) conforming to `SceneModel`. 

The architecture strictly follows a **Single Source of Truth** for scene data:
- **Declarative Headless Models:** Pure Pydantic v2 data models defined under `src/pacframework/core/scene/` and `src/pacframework/core/interactions/`. They are completely decoupled from rendering frameworks (Arcade) and authoring GUI frameworks (PySide6).
- **Coordinate Space Standard:** All spatial coordinates (`[x, y]`, `drawbox`, `polygon`, `walk_to`) operate strictly in **Virtual Game Space**:
  - Origin `(0, 0)` is at the **bottom-left** corner of the world.
  - Coordinate values increase **rightwards (+X)** and **upwards (+Y)**.
- **3-Pillar Taxonomy:** To achieve clean separation of concerns, every scene structure organizes into three distinct pillars:
  1. **Environment Pillar:** Passive visual layers, ambient acoustics, and environment-bound interactive surfaces.
  2. **Player & Navigation Pillar:** Player spawn points, navigation mesh (`walkbox`), entrances, and static obstacle geometry.
  3. **Drawings Pillar (Entities):** Interactive or dynamic scene actors composed of visual, movement, collision, and interactive components.

---

## 2. The 3-Pillar Scene Architecture

```
                          ┌───────────────────────────────────────────────┐
                          │                  SceneModel                   │
                          │   (id, world_bounds, cutscenes, initial)      │
                          └──────────────────────┬────────────────────────┘
                                                 │
            ┌────────────────────────────────────┼────────────────────────────────────┐
            ▼                                    ▼                                    ▼
┌───────────────────────────┐      ┌───────────────────────────┐      ┌───────────────────────────┐
│    1. ENVIRONMENT         │      │  2. PLAYER & NAVIGATION   │      │       3. DRAWINGS         │
├───────────────────────────┤      ├───────────────────────────┤      ├───────────────────────────┤
│ • Background & Foreground │      │ • Player Start & Initial  │      │ Composite Scenery Objects │
│ • Parallax Layers         │      │ • Walkbox Polygon         │      │ (Characters, Props):      │
│ • Audio (Music, Ambience, │      │ • Entrances Map           │      │ ├─ Visual (Sprite/Static) │
│   Positional Emitters)    │      │ • Static Obstacles        │      │ ├─ Movement Controller    │
│ • Scenery Hotspots        │      │ • Perspective Scaling     │      │ ├─ Obstacle Footprint     │
│   (Polygon triggers)      │      │                           │      │ └─ Embedded Hotspot (ADR) │
└───────────────────────────┘      └───────────────────────────┘      └───────────────────────────┘
```

---

## 3. Pillar 1: Environment

The Environment represents the backdrop and static ambiance of the scene.

### 3.1 Background & Parallax Layers (`SceneryModel`)
- **`background_image` & `foreground_image`:** Basic backdrop and foreground overlay textures (rendered at 1.0 parallax).
- **`layers` (`list[SceneryLayerModel]`):** Multi-depth parallax backgrounds:
  - `z_index`: Integer ordering (`< 0` behind gameplay actors, `> 0` in front of gameplay actors).
  - `scroll_factor_x` / `scroll_factor_y`: Camera parallax velocity multipliers.
  - `repeat_x` / `repeat_y`: Infinite tiling flags.
  - `visible_if`: Optional Ink variable condition expression controlling layer visibility.

### 3.2 Audio Configuration (`SceneAudioConfig`)
Declarative sound configuration consisting of:
- **`music` & `ambience` (`SceneAudioTrackModel`):** Ambient streams with volume, loop, and fade-in/fade-out parameters.
- **`emitters` (`list[AudioEmitterModel]`):** Positional 2D audio sources positioned in game coordinates with falloff radius.

### 3.3 Standalone Scenery Hotspots (`list[HotspotModel]`)
Hotspots defined in the top-level `scene.hotspots` list that do **not** reference a target entity are **Scenery Hotspots**:
- Designed for background features lacking their own movable sprite (e.g. doors, windows, signs painted directly into the background art).
- Mandatory: Explicit clickable region defined via `polygon: [[x1, y1], [x2, y2], ...]`.
- `walk_to`: Approach coordinate where the player walks before triggering interactions.
- `actions`: Dictionary mapping interaction verbs (`look`, `use`, `talk`, item IDs) to Ink knots or action tokens.

---

## 4. Pillar 2: Player & Navigation (`PlayerSceneModel`)

The navigation pillar specifies how characters spawn and move across the scene.

### 4.1 Player Defaults & Entrances
- **`start_point` (`Point`):** Default fallback coordinate `[x, y]` if the player enters the scene without a designated entrance.
- **`entrances` (`dict[str, EntranceModel]`):** Named entry portals (e.g. `street_east`, `door_tavern`) storing `position: [x, y]` and optional `direction`.
- **`initial_action`:** Default character animation state on scene spawn (default `"wait"`).

### 4.2 Walkbox & Obstacles
- **`walkbox` (`Polygon`):** A 2D polygon enclosing the valid walkable floor surface. The A* pathfinding system constrains character movement to this boundary.
- **`perspective_scaling` (`PerspectiveScalingModel`):** Global room perspective configuration mapping vertical depth ($Y$) to character scale factors ($[y_{near}, scale_{near}]$ to $[y_{far}, scale_{far}]$).

---

## 5. Pillar 3: Drawings (Composite Entity-Component Model)

The Drawings pillar (`scenery.drawings`) defines interactive and dynamic scene actors (characters, animated props, dynamic foreground elements).

### 5.1 Component Composition on `DrawingBaseModel`

Rather than treating entities as flat sprites, every drawing is a composite parent entity featuring up to five optional components:

| Component | Responsibility | Relevant Model Attributes |
| :--- | :--- | :--- |
| **Visual** | Visual rendering & animation | Subclass type (`static_img_object`, `animated_sprite`, `moving_image`), `image`, optional `object_id` (required when `image` references an `Object-Sheet Manifest` `.yaml`/`.yml`, forbidden for standalone images), `drawbox`. |
| **Movement** | Path & kinematics controller | `movement` configuration (`patrol`, `ellipse`, `random_walk`, or stationary). |
| **Obstacle** | Pathfinding obstruction footprint | `blocks_movement: bool`, `obstacle_depth_y: float`, `obstacle_width: float \| None`. |
| **Perspective** | Entity-specific depth scaling | `perspective_scaling: PerspectiveScalingModel \| None`. |
| **Hotspot** | Interactive surface (see [ADR-013](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-013-embedded-hotspots-on-scenery-drawings.md)) | `hotspot: HotspotModel \| None` (embedded interaction configuration). |

### 5.2 Embedded Hotspots vs. Standalone Hotspots

Per [ADR-013](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-013-embedded-hotspots-on-scenery-drawings.md):
- **Embedded Hotspots (`drawing.hotspot`):**
  - Configured directly on the drawing entity.
  - Omit explicit `polygon` definitions; the engine automatically computes the interaction surface from the drawing's active `drawbox` / sprite dimensions.
  - Automatically inherit the parent drawing's `visible_if` lifecycle.
- **Legacy Standalone Target Binding (`hotspot.target_entity_id`):**
  - Standalone hotspots in `scene.hotspots` that reference `target_entity_id` are dynamically bound to the target drawing at runtime for backwards compatibility.

---

## 6. Scene-Bound Narrative Cutscenes (`cutscenes` & `initial_cutscene`)

A scene can define declarative, non-interactive or semi-scripted cinematic sequences via `cutscenes: dict[str, list[CutsceneStepModel]]`:
- **`initial_cutscene: str | None`:** Optional identifier of a cutscene in `cutscenes` to automatically trigger when entering the scene.
- **Compositional Steps:** Steps support recursive nesting through `parallel` and `sequential` composite blocks, enabling synchronized camera work, entity movements, and dialogue.

### Cutscene Step Catalog

| Action Type (`action`) | Step Model Class | Primary Parameters | Purpose |
| :--- | :--- | :--- | :--- |
| `pause_entity` | `CutsceneStepPauseEntity` | `entity_id` | Halts patrol/movement on dynamic entity. |
| `resume_entity` | `CutsceneStepResumeEntity` | `entity_id` | Resumes paused entity movement controller. |
| `face_entity` | `CutsceneStepFaceEntity` | `entity_id`, `direction` (`left`/`right`/`up`/`down`) | Turns entity towards a cardinal direction. |
| `walk_to` | `CutsceneStepWalkTo` | `entity_id`, `position` or `target_entity_id`+`offset`, `store_origin` | Directs character/entity to navigate to a target. |
| `return_to_origin` | `CutsceneStepReturnToOrigin` | `entity_id` | Moves entity back to its pre-cutscene origin. |
| `start_dialog` | `CutsceneStepStartDialog` | `dialog` (text or `'ink:knot'`), `speaker` | Displays dialogue line or invokes Ink narrative knot. |
| `camera_zoom` | `CutsceneStepCameraZoom` | `zoom`, `duration`, `target_entity_id`, `wait` | Smoothly zooms camera onto an entity or point. |
| `camera_reset` | `CutsceneStepCameraReset` | `duration`, `wait` | Smoothly returns camera zoom to default 1.0. |
| `parallel` | `CutsceneStepParallel` | `steps: list[CutsceneStepModel]` | Executes child steps simultaneously. |
| `sequential` | `CutsceneStepSequential` | `steps: list[CutsceneStepModel]` | Executes child steps sequentially in order. |

---

## 7. Model Class Reference (`pacframework`)

| Model Class | Location | Primary Purpose |
| :--- | :--- | :--- |
| `SceneModel` | `core/scene/models.py` | Top-level root container for the complete room definition. |
| `SceneryModel` | `core/scene/models.py` | Environment graphics, parallax layers, and drawings collection. |
| `SceneryLayerModel` | `core/scene/models.py` | Individual parallax background / foreground texture layers. |
| `PlayerSceneModel` | `core/scene/models.py` | Navigation rules, walkbox boundary, entrances, and player defaults. |
| `DrawingBaseModel` | `core/scene/drawings.py` | Base class for composite drawing entities with ground pivot, obstacles, and embedded hotspots. |
| `HotspotModel` | `core/interactions/models.py` | Interaction metadata (verbs, walk-to coordinate, condition, hover text). |
| `EntranceModel` | `core/interactions/models.py` | Entryway coordinates and orientations. |
| `PerspectiveScalingModel`| `core/scene/drawings.py` | Linear interpolation parameters for depth-based entity scaling. |
| `CutsceneStepModel` | `core/narrative/cutscenes/models.py` | Discriminated union of declarative cinematic and narrative steps. |
