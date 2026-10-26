---
id: SPEC-SESSION-008
session_id: SPEC-SESSION-008
title: "Scene Designer Hierarchy Tree View"
type: specification
status: completed
description: "SpecSession defining the restructured 3-pillar SceneTree hierarchy (Environment, Player & Navigation, and Component-Composed Drawings with Visual, Movement, Audio, Hotspot, and Obstacle aspects) and dual-column GamePane/GuidePane visibility toggles."
created_at: 2026-10-26
conversation_ids:
  - 8438dc37-7711-4412-845c-fb296a5d0253
tags: [spec_session, designer, hierarchy, tree_view, drawings, components, movement, hotspot, obstacle, environment, navigation, visibility]
---

# SPEC-SESSION-008: Scene Designer Hierarchy Tree View

## Metadata
- **Session ID:** `SPEC-SESSION-008`
- **Status:** COMPLETED
- **Conversation ID:** `8438dc37-7711-4412-845c-fb296a5d0253`
- **Related Tasks:**
  - `TASK-217`: Restructure Scene Hierarchy Tree to 3-Pillar Taxonomy with Dual-Column Visibility Toggles (Implementation Task)
  - `TASK-214`: Support Embedded Hotspot Definitions on Scenery Drawings (Deferred/Aligned)
  - `TASK-215`: Refactor Canvas Scene Projection into Strategy Registries (Aligned)
  - `TASK-216`: Support Global Scene Perspective Scaling with Entity Overrides (Planned)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001`, `F-DSN-HIERARCHY-002`, `F-DSN-HIERARCHY-003`)
- **Source Notes & Directives:**
  - [notes.txt](../../../notes.txt): SpecSession defining detailed Tree structure, 3-pillar categorization, and dual-column visibility controls.

---


## I. Context & Motivation

Currently, the Scene Designer hierarchy tree and property inspectors exhibit structural limitations:
1. **Separation of Interactive Drawings & Hotspots:** Interactive NPCs/props (e.g. `old_man`, `gem_ring` in `room_street.yaml`) require separate definitions under `scenery.drawings` and `hotspots` with `target_entity_id`, scattering entity configuration across unrelated categories.
2. **Flat / Rigid Entity Hierarchy:** Drawings in the tree view are flat nodes. Changing an entity's movement type, editing its visual sprite properties, toggling its pathfinding obstacle footprint, inspecting its sound emitter, or configuring its verb reactions lack dedicated component sub-structures.
3. **Inspector Gaps:** Selecting a drawing does not expose responsive controls to switch movement strategies (`stationary`, `patrol`, `ellipse`), and edits in inspector fields do not cleanly update active trajectory guides on the `GuidePane`.
4. **Scenery Hotspots Ambiguity:** Polygon-based background areas (doors, exits, examination zones) are mixed with entity-bound hotspots under a generic "Hotspots" label.
5. **Drawings as Obstacles:** Drawings can block character movement (`blocks_movement`, `obstacle_depth_y`, `obstacle_width`), but this collision aspect is not visually presented as a first-class component.

---

## II. Aligned Architectural Decisions: The 3-Pillar Tree Taxonomy

The Scene Tree Hierarchy is structured into **3 core pillars** reflecting pure scene data and human design intuition:

```text
Tree Nodes & Components                                     [🎮 Game]  [🧭 Guide]
Scene: <scene_name> (e.g. room_street)
├── 🌍 Environment
│   ├── 🖼️ Background (background asset, dimensions)           [👁️]        [-]
│   ├── 🖼️ Foreground (optional foreground overlay)            [ ]         [-]
│   ├── 🔊 Audio / Ambiance (scene background music, loops)    [-]         [-]
│   └── 🎯 Scenery Hotspots (Polygon room areas & exits)       [-]         [-]
│       ├── door (Polygon + walk_to + use/look)                [-]         [👁️]
│       ├── exit_to_alley (Polygon + walk)                     [-]         [👁️]
│       └── exit_to_wide_street (Polygon + walk)               [-]         [👁️]
│
├── 🚶 Player & Navigation
│   ├── 👤 Player (Start position [540, 50], facing, action)   [-]         [👁️]
│   │   └── 📈 Perspective Scaling (optional individual)       [-]         [👁️]
│   ├── 🚪 Entrances (Spawn coordinates per origin scene)      [-]         [👁️]
│   ├── 📐 Walkbox (Playable ground polygon)                   [-]         [👁️]
│   └── 🚧 Static Obstacles (Fixed collision footprints)       [-]         [👁️]
│
└── 🎨 Drawings (Entities & Props)
    ├── 📦 old_man (composite entity master)                   [👁️]        [👁️]
    │   ├── 🖼️ Visual (Sprite asset, scale: 0.85, shadow)      [👁️]        [-]
    │   ├── 🚶 Movement: patrol (waypoints, speed: 40)         [-]         [👁️]
    │   └── 🎯 Hotspot (old_man: localized name, actions)      [-]         [👁️]
    ├── 📦 rat (composite entity master)                       [👁️]        [👁️]
    │   ├── 🖼️ Visual (Sprite asset, scale: 0.8)               [👁️]        [-]
    │   ├── 🚶 Movement: patrol (waypoints, speed)             [-]         [👁️]
    │   └── 📈 Perspective Scaling (y_near: 65, scale: 0.1)    [-]         [👁️]
    ├── 📦 barrel_crate (composite entity master)              [👁️]        [👁️]
    │   ├── 🖼️ Visual (static_image)                           [👁️]        [-]
    │   ├── 🚶 Movement: stationary (position: [120, 60])      [-]         [👁️]
    │   └── 🚧 Obstacle (blocks_movement, width, depth_y)      [-]         [👁️]
    ├── 📦 gem_ring (composite entity master)                  [👁️]        [👁️]
    │   ├── 🖼️ Visual (animated_sprite)                        [👁️]        [-]
    │   ├── 🚶 Movement: stationary                            [-]         [👁️]
    │   └── 🎯 Hotspot (gem_ring: actions: look, use, walk)    [-]         [👁️]
    └── 📦 bat (composite entity master)                       [👁️]        [👁️]
        ├── 🖼️ Visual (animated_sprite)                        [👁️]        [-]
        ├── 🚶 Movement: ellipse (center, radius_x, radius_y)  [-]         [👁️]
        └── 🔊 Audio (Positional emitter: clip, radius)        [-]         [👁️]
```


---

## III. Detailed Explanation of the 3 Pillars

### Pillar 1: 🌍 Environment
- **Purpose:** Defines the static world space and room properties that exist independently of characters and dynamic items.
- **Child Nodes:**
  - **Background:** Primary scene backdrop image and virtual canvas dimensions.
  - **Foreground:** Optional visual overlay rendered in front of gameplay entities.
  - **Audio / Ambiance:** Scene background music (`bgm`) and ambient background audio loops.
  - **Scenery Hotspots:** Static spatial polygons authored against the room art (doors, windows, wall examination areas, scene transition exits). Each scenery hotspot owns its polygon vertices, arrival target (`walk_to`), and verb action handlers.

### Pillar 2: 🚶 Player & Navigation
- **Purpose:** Consolidated area for character locomotion, playable territory, and scene transitions. Eliminates artificial separation between the player entity and the ground navigation mesh.
- **Child Nodes:**
  - **Player:** Default spawn position, initial facing direction, initial action state, and optional individual **Perspective Scaling** node (`y_near`, `scale_near`, `y_far`, `scale_far`).
  - **Entrances:** Dictionary of entry points mapped by origin scene ID (e.g. `room_alley -> [64, 75], facing right`), controlling where the player appears when entering from another room.
  - **Walkbox:** Playable boundary polygon confining character pathfinding.
  - **Static Obstacles:** Fixed collision zones cut out of or blocking the walkbox (pillars, furniture, walls).

### Pillar 3: 🎨 Drawings (Component-Oriented Entities & Props)
- **Purpose:** All dynamic or static graphical objects placed into the world space (NPCs, interactive props, stationary decorations, moving creatures).
- **Component Sub-Nodes:**
  - **🖼️ Visual:** Graphical asset path, sprite sheet animation manifest, display scale, ground offset, and shadow casting.
  - **🚶 Movement:** Locomotion strategy (`stationary`, `patrol`, `ellipse`).
    - *Inspector Selector:* Exposes a type dropdown allowing designers to switch movement strategy in-place.
    - *GuidePane Live Sync:* Changes in waypoints, center points, or radii immediately update the trajectory gizmos on the `GuidePane`.
  - **📈 Perspective Scaling (Optional Aspect):** Individual perspective configuration on the drawing (`y_near`, `scale_near`, `y_far`, `scale_far`). Existing in the model (e.g., `rat`), configurable directly via the inspector.
  - **🎯 Hotspot (Optional Aspect):** Embedded interaction configuration.
    - Eliminates foreign-key `target_entity_id` duplication.
    - Defines localized name key, verb actions (`look`, `use`, `talk`, `use_item_*`), and optional relative arrival offset.
    - Runtime bounding box is automatically synchronized to the entity's visual extent.
  - **🚧 Obstacle (Optional Aspect):** Dynamic pathfinding obstruction.
    - Configures `blocks_movement: true`, footprint width (`obstacle_width`), and depth (`obstacle_depth_y`).
    - Highlighted as a distinct collision footprint box in the `GuidePane`.
  - **🔊 Audio (Optional Aspect):** Positional audio emitter bound to the entity's world position.

---

## IV. Tree Selection Semantics & Active Document Synchronization

1. **Top-Level Group Selection (e.g. "Environment", "Player & Navigation", "Drawings"):**
   - Sets the active document selection category without activating entity vertex manipulation handles on the canvas.
2. **Drawing Parent Node Selection (`old_man`):**
   - Selects the composite entity as a whole, displaying the full entity boundary on the canvas Edit Plane.
3. **Drawing Component Sub-Node Selection (`Visual`, `Movement`, `Hotspot`, `Obstacle`, `Audio`):**
   - Directs document selection to that specific component aspect, activating its corresponding interactive handles on the canvas (e.g. trajectory gizmo for `Movement`, footprint box for `Obstacle`).
4. **Environment & Navigation Leaf Selection:**
   - Selecting `Walkbox` or `Obstacles` activates polygon vertex editing handles on the canvas Edit Plane.
   - Selecting a `Scenery Hotspot` activates its polygon boundary handles and arrival pin.

---

## V. Follow-Up Topics & Next SpecSessions

1. **Scene Designer Property Inspector SpecSession (Separate Session):**
   - Formal specification of component inspectors (`VisualComponentInspector`, `MovementComponentInspector` with type dropdown, `PerspectiveScalingInspector`, `EmbeddedHotspotInspector`, `ObstacleFootprintInspector`, `AudioEmitterInspector`) in `DSN-INSPECTOR.md`.
2. **Global Scene Perspective Scaling (`TASK-216`):**
   - Support optional scene-level default perspective scaling under `Environment` that Player and Drawings can inherit.
3. **Backwards Compatibility & Schema Migration (`TASK-214`):**
   - Support embedded drawing hotspots and runtime flattening into `scene.hotspots`.


