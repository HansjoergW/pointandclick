---
id: UG-DSN-CANVAS
title: 3-Pane Canvas & Direct Manipulation
type: userguide
status: active
description: Complete guide to the Scene Designer 3-pane canvas (GamePane, GuidePane, EditorPane), viewport navigation, parallax scrollbars, and selection-exclusive direct manipulation handles.
tags: [userguide, designer, canvas, gizmos, direct-manipulation]
---

# 3-Pane Canvas & Direct Manipulation

The central viewport in Scene Designer separates visual presentation, passive reference guides, and interactive handle editing into **three autonomous `Canvas Pane`s**. This eliminates accidental click-throughs while keeping game-accurate art parity with **PACFramework**.

---

## 1. The Three Autonomous Canvas Panes

Each pane can be toggled independently via the toolbar or **View → Panes** (`F-DSN-CANVAS-001`, `F-DSN-CANVAS-007`). Master pane toggles override individual hierarchy checkboxes without mutating those checkbox states.

| Pane | Z-Order | Shortcut | Interactivity | Responsibility |
| :--- | :---: | :---: | :--- | :--- |
| **GamePane** (`F-DSN-CANVAS-008`) | `Z=1` | `Ctrl+1` | 0% (passive) | Game-accurate world preview: background, parallax layers, depth-sorted drawables (by `ground_y`) rendered from their bottom-center ground anchor and unified `(width, height)` dimensions, player character preview (default framework base scale `1.5`), and toggleable foreground (hidden by default). Animated sprites show Frame 0 at rest; drop shadows are omitted; `visible_if` drawables stay visible by default; aerial entities apply visual altitude while preserving `ground_y` depth sorting. |
| **GuidePane** (`F-DSN-CANVAS-009`) | `Z=2` | `Ctrl+2` | 0% (passive) | Neutral, text-label-free reference wireframes for all Scene elements: color-coded `Walkbox`, exit `Hotspot`, and regular `Hotspot` polygons; walk-to dashed connectors; ground anchor crosshairs; scaled idle bounding frames; hatched obstacle footprints (`blocks_movement: true`); patrol paths with ghost waypoints; ellipse orbits and vertical altitude stems; player/entrance pins; and concentric `min_distance` / `max_distance` audio attenuation circles. Defaults to ON. |
| **EditorPane** (`F-DSN-CANVAS-010`, `011`) | `Z=3` | `Ctrl+3` | Exclusive | High-contrast, zoom-invariant manipulation handles (`Gizmo`s) strictly for the **single entity currently selected** in the Scene Hierarchy: vertex drag/insert/delete handles, bottom-center ground anchor crosshair, 5 zoom-invariant drawable resize handles (`NW`, `N`, `NE`, `W`, `E` preserving the bottom-center anchor and committing a single `UpdateDrawingSizeCommand` on release), elevation handle, and movement gizmos. Remains active even when `GuidePane` is turned OFF. |

### Selection-Exclusive Editing Discipline (`F-DSN-CANVAS-007`, `F-DSN-CANVAS-015`)
- **Hierarchy drives selection:** Clicking passive art or wireframes on the canvas never steals or changes the selected entity.
- **Selection retention:** Clicking empty canvas space deselects active vertex handles while keeping the current entity selected in the Hierarchy tree. To clear entity selection entirely, click empty space in the Scene Hierarchy.
- **Zoom-invariant handles:** Vertex handles, ground anchor crosshairs, walk-to pins, and emitter handles preserve a constant screen diameter and click tolerance at any zoom level.

---

## 2. Coordinate Parity, Viewport Clipping & Parallax Scrollbars

### Y-Axis Coordinate Parity (`F-DSN-CANVAS-002`)
PACFramework uses a bottom-left `(0, 0)` virtual-pixel coordinate system, whereas Qt uses top-left `(0, 0)`. Scene Designer converts coordinates automatically using the Scene height so every `Walkbox`, `Hotspot`, drawable, and trajectory overlays background art with exact 1:1 parity to the Arcade runtime.

### Pan, Zoom & 3-Pane Viewport Clipping (`F-DSN-CANVAS-001`, `F-DSN-CANVAS-016`)
- **Zoom & Pan:** Scroll the mouse wheel to zoom smoothly around the cursor without handle offset drift; drag to pan freely across and beyond `world_bounds`; press `Ctrl+0` for **Zoom to Fit**.
- **Viewport Frame Clipping:** `GamePane` clips rendering to the active camera viewport frame resolved from `game_config` (`window.width` × `window.height`, fallback `1280×720`), while `GuidePane` and `EditorPane` render unclipped across the full `world_bounds`.
- **Parallax Scrollbars & `Pin GamePane`:** When `world_bounds` exceeds the viewport dimensions, horizontal and vertical parallax scrollbars appear to scrub virtual `camera_x` / `camera_y` independently of canvas zoom/pan:
  - **`Pin GamePane` ON (default, persisted in `QSettings`):** The `GamePane` frame stays stationary on screen while the scrollbars shift the world and parallax layers underneath.
  - **`Pin GamePane` OFF:** The scrollbars move the `GamePane` frame across the Scene world.

---

## 3. Direct Manipulation on EditorPane

Every drag or keyboard nudge on `EditorPane` updates `GuidePane`, `GamePane`, and the Property Inspector immediately and commits a single atomic `QUndoCommand`.

- **Keyboard Nudging (Universal):** With any handle(s) selected on `EditorPane`, press arrow keys to nudge by **`1 px`** in Scene resolution, or **`Shift + Arrow`** to nudge by **`5 px`**.

### Walkboxes & Hotspots (`F-DSN-CANVAS-003`, `F-DSN-CANVAS-004`, `F-DSN-CANVAS-010`, `F-DSN-CANVAS-013`, `F-DSN-CANVAS-015`)
- **Polygon Vertices:** Selecting a `Walkbox` or `Hotspot` displays its polygon outline wireframe (plus translucent fill for `Hotspot`s, independent of `GuidePane`) and draggable vertex handles.
- **Multi-Selection:** Click a handle to select it; `Shift+Click` additional handles to build a multi-selection and drag or nudge all selected vertices synchronously.
- **Handle-Driven Editing:** Dragging inside a filled polygon body does not accidentally move the polygon — use handles (or select all handles). Adding/deleting vertices is performed in the Inspector coordinate table and reflects immediately on `EditorPane`.
- **Hotspot Walk-To Pin (`F-DSN-CANVAS-013`):** When a `Hotspot` defines `walk_to`, `EditorPane` renders a distinct walk-to target pin connected by a dashed guide line. You can select it alone or `Shift+Click` it together with polygon vertices to move the pin and vertices synchronously.

### Drawables, Ground Pivots & Obstacles (`F-DSN-CANVAS-005`, `F-DSN-CANVAS-011`)
- Every drawing receives a unique identifier (legacy Scenes auto-assign stable IDs on load). When `blocks_movement` is enabled, a hatched obstacle collision footprint renders on `GuidePane`.
- **Drawables, 5-Handle Resize & Unified Elevation Handle (`F-DSN-CANVAS-011`):** Selecting any drawing parent node displays its **ground anchor crosshair** (`ground_y`) on `EditorPane` for `(x, y)` translation and 5 zoom-invariant **Resize Handles** (`NW`, `N`, `NE`, `W`, `E`) along the top and side edges of its visual bounding box (preserving the bottom-center anchor, locking aspect ratio on corners by default, dividing visual drag deltas by active `Perspective Scaling`, and committing a single `UpdateDrawingSizeCommand` on release). When `elevation != 0`, `GuidePane` renders a vertical elevation stem and marker and `EditorPane` renders a vertically constrained, zoom-invariant draggable **Elevation Handle** (supporting vertical drag and 1px / `Shift+5px` vertical arrow-key nudging with atomic undo/redo and preserved handle selection). `anchor_offset_y` remains strictly Inspector-driven.

### Movement Trajectories (`F-DSN-CANVAS-006`, `F-DSN-CANVAS-011`, `F-DSN-CANVAS-012`)
Trajectory gizmos are projected through an extensible `MovementGizmoRegistry` (unrecognized movement types fall back safely to a spawn point gizmo). To edit trajectory handles, select the drawing's **`Movement` child node** in the Scene Hierarchy:
- **Patrol Movement (`F-DSN-CANVAS-011`):** Renders numbered waypoint handles connected by directional segments. Click or `Shift+Click` waypoints to drag or nudge synchronously while preserving selection. Add/remove waypoints via the Inspector waypoint table.
- **Ellipse Movement (`F-DSN-CANVAS-012`):** Renders the ground anchor crosshair, vertical altitude stem, orbital ellipse wireframe, and axis-constrained handles:
  - **Ground Anchor:** Translates the entire flight orbit in X and Y.
  - **Vertical Elevation Handle** (shown when the drawing's `elevation != 0`): Constrained strictly to vertical movement and commits edits directly to the drawing's `elevation`.
  - **Right Apex (`radius_x`) & Bottom Apex (`radius_y`) Handles:** Constrained to their respective axes and clamped to a non-negative minimum threshold to prevent radius inversion.

### Player Spawn & Scene Entrances (`F-DSN-CANVAS-014`)
- **Player Node:** Selecting **Player** displays the player spawn ground anchor crosshair on `EditorPane` for drag/nudge repositioning, plus a vertically constrained draggable **Elevation Handle** whenever `player.elevation != 0`.
- **Individual Entrance Node:** Selecting an entrance under **Entrances** displays its target pin handle on `EditorPane` and opens a dedicated single-entrance form in the Inspector.

### Static Positional Audio Emitters (`F-DSN-CANVAS-017`)
- Selecting a static emitter under **Environment → Audio** renders a zoom-invariant draggable position handle and concentric `min_distance` (inner) and `max_distance` (outer dashed) attenuation circles on `EditorPane` (independent of `GuidePane`).
- Dragging or arrow-nudging the handle updates `emitter.position` atomically; adjusting `min_distance` / `max_distance` radii is strictly Inspector-driven and updates the canvas rings live.

### Global Scene Perspective Horizon Guides (`F-DSN-CANVAS-008`, `F-DSN-CANVAS-009`)
- When `scene.scenery.perspective_scaling` is enabled in the Scene Environment Inspector, `GuidePane` renders two non-interactive horizontal dashed reference lines across the full scene width at `y_near` and `y_far` (without text labels, per `F-DSN-CANVAS-009`).
- `GamePane` previews `Player` and moving/animated drawables using the canonical `resolve_perspective_scaling` hierarchy (updating live whenever scene-level or entity-level perspective scaling changes).

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-CANVAS-001` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Interactive viewport zoom/pan, 3-pane separation, master toggles, and strategy registries |
| `F-DSN-CANVAS-002` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Y-axis inverted coordinate transformation with 1:1 Arcade parity |
| `F-DSN-CANVAS-003` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Direct `Walkbox` polygon and vertex manipulation |
| `F-DSN-CANVAS-004` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Interactive `Hotspot` outlines and bounding box manipulation |
| `F-DSN-CANVAS-005` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Static scenery drawables, ground pivots, and hatched obstacle footprints |
| `F-DSN-CANVAS-006` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Extensible `MovementGizmoRegistry` for patrol, ellipse, and fallback gizmos |
| `F-DSN-CANVAS-007` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Three-mode guide visibility and selection-exclusive editing |
| `F-DSN-CANVAS-008` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Passive game-accurate world presentation on `GamePane` (`Z=1`) |
| `F-DSN-CANVAS-009` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Neutral, label-free reference guides, trajectories, and audio rings on `GuidePane` (`Z=2`) |
| `F-DSN-CANVAS-010` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Selection-exclusive polygon handle multi-selection, dragging, and nudging on `EditorPane` |
| `F-DSN-CANVAS-011` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Stationary drawable anchor and patrol waypoint direct manipulation on `EditorPane` |
| `F-DSN-CANVAS-012` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Ellipse trajectory ground anchor, altitude, and axis-constrained radius handles |
| `F-DSN-CANVAS-013` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | `Hotspot` walk-to pin direct manipulation and unified multi-selection with vertices |
| `F-DSN-CANVAS-014` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Player spawn crosshair and individual Scene entrance pin manipulation |
| `F-DSN-CANVAS-015` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Zoom-invariant handle sizing, contextual `Hotspot` wireframes, and selection retention |
| `F-DSN-CANVAS-016` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | `GamePane` viewport clipping, parallax scrollbars, and `Pin GamePane` mode |
| `F-DSN-CANVAS-017` | [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md) | Static positional audio emitter attenuation guides and draggable position handle |
