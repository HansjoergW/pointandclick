---
id: IDEA-PARALLAX-SCENES
title: "Ideas Gathering: Parallax Scenes, Layers & Multi-Plane Navigation"
type: general
status: draft
tags: [ideas, parallax, scenes, layers, designer]
---

# Ideas Gathering: Parallax Scenes, Layers & Multi-Plane Navigation

**Status:** Draft / Conceptual Exploration  
**Date:** 2026-11-11  
**Area:** Engine Framework (`pacframework`), Scene Format (`data/schemas/scene.schema.json`), Scene Designer (`pacdesigner`)

---

## 1. Context & Motivation

Scenes in point & click adventures frequently require depth and horizontal scale beyond a static single-screen view (e.g. `room_wide_street.yaml` with 3840px width). 
While the runtime engine (`src/pacframework/presentation/rendering/parallax_scenery_renderer.py`) already supports multi-layer rendering with `scroll_factor_x/y`, `z_index`, and `repeat_x/y`, several core capabilities are currently missing:

1. **Scene Designer Integration:** The Designer canvas cannot visually display or edit `world_bounds` or multiple parallax layers with different dimensions and scroll speeds.
2. **Layer-Bound Decorations & Animations:** Currently, animated drawings (e.g. chimney smoke, birds, lights) live in global world coordinates and are not bound to specific parallax layers.
3. **Actor Depth & Multi-Plane Navigation:** Whether the player character and NPCs are confined to a single plane (playfield layer) or can transition between foreground, midground, and background planes (e.g. walking through an archway into the background, scaling down in size, and moving behind midground structures).

---

## 2. Core Architectural Questions & Dimensions

### 2.1 Designer Visual Representation & Editing
Parallax layers move at varying speeds relative to the camera frustum during gameplay. On a static 2D editing canvas, they cannot all be displayed at their runtime perspective simultaneously without a defined reference frame.

![Designer Canvas & Parallax Scrubber](assets/designer_canvas_parallax_scrubber.svg)

- **World-Space Reference Alignment:**
  - The canvas size is defined by `world_bounds` (e.g. $3840 \times 720$).
  - Layers are placed relative to the camera origin $(0, 0)$ or scene center.
  - Tiling layers (`repeat_x = true`) repeat across the full `world_bounds` width.
- **Hierarchy Tree Integration (Decided):**
  - `Layers` live directly in the **Hierarchy Tree** (alongside `Background` and `Foreground`), ordered by `z_index`.
  - Per-layer visibility toggles (👁️) allow showing/hiding individual layers; selecting a layer opens its properties (`image`, `z_index`, `scroll_factor_x/y`, `offset_x/y`, `repeat_x/y`) in the right-hand **Inspector**.
- **3-Pane Viewport Clipping & Parallax Scrollbar (Decided):**
  - **`GamePane` (Game Layer):** Clipped to a **Viewport Frame** matching the game's camera resolution (e.g., `1280×720`). When `world_bounds` exceeds the viewport, a **horizontal/vertical scrollbar** at the bottom/side of the canvas scrubs the camera frustum from `0` to `world_bounds.width - viewport.width`, shifting layers in real time by their `scroll_factor_x/y`.
  - **`GuidePane` & `EditorPane`:** Drawn **unclipped across the full `world_bounds`** (and beyond when zoomed out), keeping `world_bounds` guides, walkboxes, hotspots, and edit handles visible and editable at any zoom level.

![3-Pane Viewport Clipping & Hierarchy Tree](assets/designer_3pane_viewport_clipping.svg)

### 2.2 Scenery Stacking & Layer Order

![Parallax Layer Stacking](assets/parallax_layers_stacking.svg)

### 2.2 World Bounds Configuration
- `world_bounds` (`width`, `height`) must be fully first-class in the Scene Inspector.
- Visual bounds rectangle on the canvas with resize handles or numeric constraints.
- Camera clamping guides showing where the camera stops scrolling at edges.

### 2.3 Layer Attachment for Drawings & Animations
- Distant background smoke or ambient animations should scroll with their respective layer rather than floating at ground speed.
- Introducing an optional `layer_id` on drawings/entities links their rendering pass and coordinate frame directly to that layer's parallax transform.

---

## 3. Maturity Levels (Phased Evolution)

To balance immediate authoring needs with advanced multi-plane adventure gameplay, the following staged roadmap is proposed:

```mermaid
flowchart LR
    M1["Level 1: Single Playfield & Layer Authoring"] --> M2["Level 2: Layer-Bound Animations & Preview"]
    M2 --> M3["Level 3: Multi-Plane Actor Transitions"]
```

---

### Level 1: Static Layer Authoring & Single Playfield Baseline (Foundation)
*Goal: Enable full creation and editing of parallax scenes and world bounds in the Designer, keeping actor logic simple and robust.*

- **Actor Constraints:**
  - The player character and NPCs walk **strictly on the main playfield plane** (`scroll_factor = 1.0`, baseline `z_index = 0`).
  - Perspective scaling applies standard depth scaling along the Y-axis within the single playfield.
- **Layer Stacking:**
  - Negative `z_index` (< 0): Background layers (render behind all actors and walkboxes).
  - Positive `z_index` (> 0): Foreground overlay layers (render in front of actors and walkboxes, e.g. lampposts, archways, tree branches).
- **Animations / Drawings:**
  - Animated sprites remain strictly in the main world space (`scroll_factor = 1.0`, main layer).
- **Designer Capabilities:**
  - Scene Inspector exposes `world_bounds` editing (`width`, `height`).
  - Scene Inspector / Panel allows adding, modifying, and reordering `scenery.layers` (`image`, `z_index`, `scroll_factor_x`, `offset_x/y`, `repeat_x/y`).
  - Canvas renders all layers at origin camera position $(0, 0)$ with visibility and opacity controls.

---

### Level 2: Layer-Bound Animations & Interactive Parallax Preview (Decorations across Layers)
*Goal: Allow decorative animations (smoke, birds, distant lights, atmospheric effects) to be defined on specific layers and scroll with them, plus real-time parallax preview in the Designer.*

![Level 2 Layer-Bound Animations](assets/level2_layer_bound_animations.svg)

- **Animations across Layers:**
  - `DrawingModel` / `AnimatedSpriteModel` gains an optional `layer_id: str | None = None`.
  - When `layer_id` is assigned (e.g. `layer_id: layer_buildings_mid`):
    - The animation automatically inherits that layer's `scroll_factor_x` and `scroll_factor_y`.
    - Coordinates are positioned relative to the layer's coordinate frame / offset.
    - Sorting and rendering pass are bound to that layer's z-index (e.g. smoke rising from a midground chimney renders behind foreground promenade structures).
  - When `layer_id` is omitted / `null`: The animation defaults to the main playfield layer (`scroll_factor = 1.0`).
- **Drawables with Movement on Layers:**
  - Drawables using movement controllers (`Patrol`, `Ellipse`, `Destination`) with an assigned `layer_id` define their waypoints, ellipse center, and radii in **layer-local coordinates**.
  - Both the moving drawable and its movement trajectory gizmo inherit the layer's `scroll_factor_x/y` and `z_index` sorting (e.g., a boat patrolling a distant lake renders behind a foreground pier).
- **Designer Capabilities:**
  - **Parallax Playhead / Frustum Scrubbing:** A viewport scrubber in the Designer toolbar allowing the author to drag the camera horizontally from $X = 0$ to $X = \text{world\_bounds.width} - \text{viewport.width}$. All layers and attached animations shift dynamically at their configured speeds.
  - Drawings can be assigned to a layer via a `Layer` dropdown in the Drawing Inspector.
  - Selecting a layer highlights all animations attached to that layer.
- **Actor Constraints:**
  - Actors still remain on the primary playfield layer (cannot change planes yet).

---

### Level 3: Multi-Plane Actor Navigation (Player & NPC Layer Switching)
*Goal: Allow the player character (and NPCs) to transition between layers—walking "into the depth" (e.g. stepping through an archway into a back street, moving onto an elevated balcony, or walking behind midground structures).*

![Level 3 Multi-Plane Navigation](assets/level3_multi_plane_navigation.svg)

- **Concept & Mechanics:**
  - **Layer / Plane Assignment on Walkboxes:**
    - Walkboxes can specify an associated `layer_id` (or `plane_z_index`).
    - The default walkbox plane is the main ground (`z_index = 0`, `scroll_factor = 1.0`).
    - Background walkbox planes (e.g. back street) associate with a background layer (e.g. `z_index = -5`).
  - **Plane Transition & Depth Crossing:**
    - Dedicated transition zones or walkbox connectors (e.g. staircases, archways, doorways, ramp slopes).
    - When the actor crosses a transition trigger:
      - The actor's active plane changes.
      - Render sorting shifts: the actor now renders *behind* layers that have a higher z-index (e.g. player disappears behind the front building wall).
  - **Perspective & Scale Transformation:**
    - Stepping onto a deeper plane automatically applies perspective scaling (e.g. player base scale drops to 50%–60%).
    - Speed scaling: Actor movement speed scales proportionately to perspective scale.
  - **Navigation & Pathfinding Considerations:**
    - A* graph connects walkboxes across plane transitions via explicit connection edges or portal nodes.
    - Interaction & Hotspots: Hotspots are tagged with `layer_id` or plane constraints—an actor on the back street can only interact with back-street hotspots.
- **Designer Capabilities:**
  - Walkbox Inspector: Assign `layer_id` / depth plane to walkboxes.
  - Visual color-coding of walkboxes based on their assigned plane/layer.
  - Plane connection editor: Defining and visualizing transitions (stairs, gates, ramps).

---

## 4. Open Discussion Points

1. **Coordinate Systems for Background Planes (Deferred to Level 3):**
   - In Level 3, decide whether background-plane walkboxes/actors use unified world coordinates ($0 \dots 3840$) or layer-local coordinates. Deferred until Level 1 & Level 2 are implemented.
2. **Designer Layer Management UX:**
   - Should layers be managed in a floating dockable tool window (like Photoshop/GIMP/Aseprite layers), or integrated into the existing right-hand Inspector dock?
3. **Asset Boundary & Tiling Visuals:**
   - How should non-tiling layers that are smaller than `world_bounds` be visually bounded on the canvas? (e.g. dashed borders showing the texture extents).

---

## 5. Next Steps

- [ ] Review and gather feedback on the proposed maturity levels.
- [ ] Decide whether Level 1 is sufficient for immediate upcoming scenes (like `room_wide_street`).
- [ ] Initiate a formal Specification Session (`/create-spec-doc` or `/review-spec`) when ready to implement Level 1.

