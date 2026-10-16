---
id: REQ-DSN3-SCENE-DESIGNER-PHASE3
title: "Technical Requirements: Standalone Scene Designer (Phase 3 Drawables, Trajectories & Animation Preview)"
type: requirement
status: approved
description: Technical requirements specification for the Standalone PySide6 Scene Designer Phase 3, covering static and stationary drawables, ground pivot anchors, blocking collision gizmos, extensible movement trajectory gizmo registry, patrol/ellipse guides, in-canvas live animation playback, and engine Z-sorting depth parity.
tags: [requirement, technical, designer, scene-editor, pyside6, drawables, movement, gizmos, trajectories, animation-preview, z-order]
prefix: REQ-DSN3
---

# Technical Requirements: Standalone Scene Designer (Phase 3 Drawables, Trajectories & Animation Preview)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - PRD: [PRD: Standalone Visual Scene Editor (docs/product/prd/scene-editor.md)](../prd/scene-editor.md) (`PRD-EDT-005A`, `PRD-EDT-005B`, `PRD-EDT-005C`, `PRD-EDT-005D`)
  - Architectural Decision Record: [ADR-009: Standalone PySide6 Scene Editor Architecture (docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)](../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md) (`Room / Scene`, `Walkbox`, `Hotspot`, `Gizmo`, `Point`, `Dimension`, `Z-Sorting / Parallax`, `Sprite-Sheet Manifest`)
  - Domain Rules: [docs/domain/domain_rules.md](../../domain/domain_rules.md) (`DR-004`, `DR-005`)
  - Engine Schemas & Models: `data/schemas/scene.schema.json`, `pacframework.core.scene.models.SceneryModel`, `pacframework.core.navigation.controllers.base.BaseMovementConfig`

---

## REQ-DSN3-001: Static & Stationary Drawable Rendering, Ground Pivot & Blocking Area Gizmos
* **Status:** Implemented
* **Type:** Functional / Visual
* **References:** `PRD-EDT-005A`, `ADR-009`
* **Technical Description:**
  The `QGraphicsScene` canvas in `pacdesigner` must load, render, and manage visual scenery elements defined in `scenery.drawings` (`static_img_object`, `animated_sprite`, and stationary entities).
  Each drawable entity on the canvas is represented by a dedicated `DrawableItem` (inheriting from `QGraphicsItem`).
  The item architecture specifies:
  1. **Mandatory Identification & Auto-Assignment:** Every drawing must possess a unique identifier. For legacy/existing scene files where `drawing.id` is null (such as street lanterns in `room_street.yaml`), `DocumentContext` automatically assigns a clean, stable default ID upon loading (e.g. `lantern_1`, `lantern_2` or `<type>_<index>`), ensuring consistent selection and undo/redo tracking.
  2. **Direct Visual Dragging:** Authors can select and drag the drawable's drawbox bounding area across the canvas. Dragging moves the visual texture, the ground pivot, and the obstacle box synchronously. A dedicated draggable Ground Pivot handle allows adjusting `ground_offset` independently.
  3. **Ground Pivot Gizmo ("Nullpunkt"):** Renders a distinct crosshair/anchor circle on the ground plane at the entity's simulation coordinate `[x, y]` computed with `ground_offset`. For elevated entities, a vertical altitude guide connects the ground pivot to the elevated visual sprite.
  4. **Blocking Area Gizmo ("Blockierender Bereich"):** When `blocks_movement: true` (e.g. for street lanterns or obstacles), the obstacle footprint (`drawbox.to_obstacle_polygon()` with `obstacle_depth_y` and optional `obstacle_width`) is rendered as a distinct semi-transparent, hatched obstacle polygon/rectangle.
  5. **Layer Stacking (Z-Bands):** For Phase 3.1, canvas items follow structured Z-bands: Background at $Z=0.0$, Walkbox at $Z=5.0$, Static Drawables at $Z=10.0$ (fine-tuned by ground-pivot Y), Hotspots at $Z=20.0$, Foreground at $Z=30.0$, and Gizmos/Handles at $Z=50.0$.
  6. **Inspector Calibration:** `DrawingInspector` provides numeric spinboxes and property controls for ID, image path, drawbox coordinates, `ground_offset`, `blocks_movement`, `obstacle_depth_y`, and `obstacle_width`, with changes immediately reflected on the canvas.
* **Technical Acceptance Criteria:**
  * [x] Canvas resolves asset image paths for `static_img_object` and `animated_sprite` from the project assets root and paints them with proper scaling and coordinate inversion.
  * [x] `DocumentContext` guarantees that every drawing has a valid, unique `id`, synthesizing stable default names for un-identified drawings in legacy scenes upon load.
  * [x] A distinct Ground Pivot Gizmo is painted at the base simulation position $(x, y)$, accurately accounting for `ground_offset`.
  * [x] If `blocks_movement: true`, a distinct colored/hatched obstacle outline indicates the exact collision area blocking character pathfinding.
  * [x] Drawables appear in `SceneHierarchyTree` under a dedicated category ("Drawables" / "Scenery"). Selecting a node highlights the item and gizmos on the canvas.
  * [x] Selecting a drawable opens its property form in `PropertyInspector`, displaying image path, scale, `ground_offset`, `blocks_movement`, `obstacle_depth_y`, `obstacle_width`, and coordinates.
  * [x] Dragging the drawbox on the canvas repositions the entity and updates numeric coordinates in real time.
  * [x] Changes made to spinboxes in `DrawingInspector` update the canvas item, ground pivot, and obstacle footprint immediately.

---

## REQ-DSN3-002: Movement Trajectory Gizmo Registry & Visual Path Guides
* **Status:** Implemented
* **Type:** Architecture / Visual
* **References:** `PRD-EDT-005B`, `ADR-009`
* **Technical Description:**
  `pacdesigner` must establish an extensible visual trajectory subsystem completely decoupled from runtime engine controllers.
  A central registry (`MovementGizmoRegistry` in `pacdesigner.canvas.items.gizmos.registry`) maps movement configuration types (`patrol`, `ellipse`, or third-party registered types) to dedicated `QGraphicsItem` gizmo renderers implementing a standard `MovementGizmoProtocol`:
  - **Patrol Gizmo (`PatrolGizmo`):** Renders connected vector lines between sequential waypoints, directional flow arrows indicating direction, loop/pingpong markers, and interactive draggable vertex handles for each waypoint `Point`.
  - **Ellipse Gizmo (`EllipseGizmo`):** Renders the ground-plane orbital ellipse based on `center`, `radius_x`, and `radius_y`. For elevated paths (`render_y_offset > 0`, such as the bat), it renders a corresponding elevated orbital ring connected to the ground ellipse via an altitude guide stem, as well as dashed boundary bands visualizing vertical random drift (`render_y_offset_random`).
  - **Fallback Gizmo (`DefaultSpawnGizmo`):** For custom or external movement patterns registered dynamically in the engine's `movement_registry` without a specialized editor gizmo, `pacdesigner` gracefully renders a default spawn marker at `get_initial_spawn_position()`.
* **Technical Acceptance Criteria:**
  * [x] `MovementGizmoRegistry` registers and instantiates gizmo renderers by discriminator type string without coupling `pacframework` to Qt.
  * [x] Entities with `movement.type: "patrol"` render numbered waypoint handles connected by directional line segments. Authors can drag waypoint handles to reshape the patrol path.
  * [x] Entities with `movement.type: "ellipse"` render the ground orbital ellipse, the elevated orbit ring (when `render_y_offset > 0`), the vertical connection stem, and dashed drift limits (`render_y_offset_random`).
  * [x] Dragging ellipse center or radius handles on the canvas updates the configuration model and inspector fields in real time.
  * [x] Any movement type without a dedicated gizmo renders the generic fallback spawn gizmo without throwing exceptions or crashing the canvas.

---

## REQ-DSN3-003: In-Canvas Live Animation Playback & Entity-Isolated Preview
* **Status:** Draft
* **Type:** Functional / Interactive
* **References:** `PRD-EDT-005C`, `ADR-009`
* **Technical Description:**
  The editor provides a direct in-canvas simulation tick driven by a lightweight `QTimer` (e.g. running at 30 or 60 FPS) to advance animations and movement trajectories without launching the external game subprocess.
  A dedicated Transport Toolbar provides controls:
  - **Play / Pause / Reset:** Toggle live execution of sprite animations and movement paths.
  - **Solo Preview (Entity-Isolated Playback):** Authors can toggle solo playback for an individual selected entity (e.g. bat or patrolling NPC). In solo mode, only the selected entity updates its animation and position, while all other canvas elements remain static and editable.
  - **Sprite Manifest Animation:** For `animated_sprite` entities backed by sprite sheets or manifests (`*.yaml` / `*.json`), the renderer advances frame rectangles in sync with elapsed delta time.
  - **Movement Step Advancement:** Moving entities evaluate their movement patterns per tick, updating their canvas $(x, y)$ positions along their trajectories.
  - **Dynamic Perspective Scaling:** Entities with `perspective_scaling` configured interpolate their visual scale dynamically based on current vertical ground $y$ position relative to $y_{near}$ and $y_{far}$, matching `pacframework.core.scene.entities.current_scale`.
* **Technical Acceptance Criteria:**
  * [ ] The transport toolbar provides Play, Pause, and Reset actions, triggering a `QTimer` loop in `SceneGraphicsScene`.
  * [ ] During playback, animated sprites advance through animation frames according to frame duration and manifest cycles.
  * [ ] During playback, moving entities advance along their trajectory (e.g. bat flies along ellipse orbit, NPC walks along patrol waypoints).
  * [ ] During playback, entities with `perspective_scaling` update their canvas scale dynamically as they move along their trajectory.
  * [ ] Activating "Solo Preview" executes movement and animation exclusively for the selected entity while freezing all other scene elements.
  * [ ] Pausing or stopping playback cleanly restores initial preview state or freezes positions for inspection without corrupting document models.

---

## REQ-DSN3-004: Engine-Parity Z-Order Depth Calculation & Dynamic Sorting
* **Status:** Draft
* **Type:** Functional / Verification
* **References:** `PRD-EDT-005D`, `ADR-009`
* **Technical Description:**
  To guarantee that what the author sees in the editor canvas matches the runtime engine with 100% mathematical fidelity, canvas items must determine their visual stacking order (`QGraphicsItem.zValue`) using the exact depth sorting logic shared with `pacframework.core.scene`:
  - Static background and foreground layers occupy fixed base Z-bands.
  - Dynamic scenery, characters, and props calculate their ground pivot Y-coordinate using `ground_offset` and baseline position $(x, y)$.
  - Inverted coordinate mapping is accounted for so that objects with lower ground Y in Arcade (closer to screen bottom / foreground) are drawn on top of objects higher up in the scene (further in the background).
  - During live animation playback or when an author drags entities across the canvas, `zValue` is dynamically recomputed, allowing entities to naturally weave in front of and behind static obstacles (e.g. walking behind a street lantern).
* **Technical Acceptance Criteria:**
  * [ ] Canvas items compute and set `zValue` using the ground-pivot depth formula consistent with `pacframework.presentation.ui.scene_section`.
  * [ ] Moving or dragging an entity updates its `zValue` in real time, correctly sorting it in front of or behind other scene drawables.
  * [ ] Parity unit tests verify that sorting an arbitrary list of scene entities (including elevated flying objects with high `render_y_offset` and static props with `ground_offset`) yields the identical ordering between `pacdesigner` canvas items and `pacframework` render lists.

---

## REQ-DSN3-005: Individual Drawing Visibility & Simplified Trajectory Display Mode
* **Status:** Draft
* **Type:** Functional / Visual
* **References:** `PRD-EDT-005A`, `PRD-EDT-005B`, `ADR-009`
* **Technical Description:**
  `pacdesigner` must support fine-grained authoring visibility controls and a lightweight display mode for drawings and movement trajectories to prevent visual clutter in dense scenes:
  1. **Individual Entity Visibility Toggle:** Each drawing node in `SceneTreeModel` / `SceneTreeView` features an interactive visibility toggle (eye icon / checkbox). Toggling individual visibility hides or shows the specific `DrawableGraphicsItem` and its associated gizmos on the canvas without altering global layer visibility.
  2. **Simplified Display Mode ("Show Path / Ghost Trajectory"):** The authoring canvas provides an uncluttered representation for stationary and moving drawables. When unselected or when "Simplified Display" is enabled, movement trajectories render as clean, non-intrusive vector paths/outlines (ghost guides) without interactive vertex manipulation handles, coordinate numbers, or editing clutter. Full editing gizmos and vertex handles appear exclusively when the drawing is actively selected for editing.
* **Technical Acceptance Criteria:**
  * [ ] Scene hierarchy tree displays an eye icon or toggle state per drawing item, allowing independent hide/show control on the canvas.
  * [ ] Hiding an entity hides both the sprite texture item and any associated movement/obstacle gizmos.
  * [ ] Moving drawables support an unobtrusive "path preview / guide" mode that visualizes the patrol or orbital path as a simple line or curve without interactive resize/vertex handles when unselected.
  * [ ] Selecting the entity dynamically upgrades the guide to the full interactive gizmo with editable handles.

