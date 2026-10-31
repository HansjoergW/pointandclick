---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: "Scene Designer Canvas Viewport, Visual Tools, and Interactive Guides"
type: specification
status: ACTIVE
description: "Interactive canvas viewport, layered scene rendering, coordinate transformation, pan and zoom navigation, and direct manipulation tools."
last_updated: 2026-10-19
tags: [specification, designer, canvas, viewport, tools, gizmos]
related_specs:
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-SHELL
---

# SPEC-DSN-CANVAS: Scene Designer Canvas Viewport, Visual Tools, and Interactive Guides

## Context

### Scope & Boundaries
- **In Scope:** Central canvas viewport and 3-pane rendering coordinator (`CanvasPaneManager`, `CanvasPaneView`), coordinate transformation between screen and scene space, canvas zoom/pan navigation, the three autonomous rendering planes (`GamePane`, `GuidePane`, `EditorPane`), unified scene data projection (`CanvasSceneModel`, `CanvasElement`), strategy-composed drawables (`StaticDrawing`, `AnimatedDrawing`), movement trajectory gizmos (`MovementGizmo`), and selection-exclusive direct manipulation.
- **Out of Scope:** Undo/redo command storage and stack dispatch mechanics (handled by `DSN-COMMAND-UNDO`), standalone property inspection forms (handled by `DSN-INSPECTOR`), scene hierarchy tree display (handled by `DSN-HIERARCHY`), and application window menus/toolbars (handled by `DSN-SHELL`).


### Narrative Story
> **As a** game designer configuring scene geometry,
> **I want to** visually inspect, pan, zoom, and directly manipulate walkbox polygons, interactive hotspot boundaries, and scenery trajectory guides on the central canvas,
> **So that** I can accurately position walk zones, character spawn pivots, and interaction triggers against background scenery art with clean visual feedback.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Dispatches drag, vertex insert, and delete commands to the undo stack.
- [SPEC-DSN-HIERARCHY](./DSN-HIERARCHY.md) — Bidirectional synchronization between selected canvas items and tree nodes.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Updates canvas visual handles when properties are changed in property forms.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Hosts the canvas view widget within the application layout and routes toolbar tool triggers.

---

## Features

### F-DSN-CANVAS-001: Interactive Scene Viewport Navigation and Multi-Pane Coordination
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `8ad2f`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Renders layered graphics items across three autonomous canvas panes including background scenery, depth-sorted objects, disabled-by-default foreground, passive guides, and the active edit plane.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-001-C-001` | Canvas supports continuous zoom and pan centered on mouse position without vertex handle offset drift. | `IMPLEMENTED` | `true` | `90ac5` |
| `F-DSN-CANVAS-001-C-002` | Canvas strictly separates rendering into three autonomous planes (GamePane, GuidePane, EditorPane) with internal depth sorting. | `DEFINED` | `false` | `e0fe6` |
| `F-DSN-CANVAS-001-C-003` | CanvasPaneManager coordinates three independent visibility toggles for GamePane, GuidePane, and EditorPane preserving item state and positions. | `DEFINED` | `false` | `b56e1` |
| `F-DSN-CANVAS-001-C-004` | Global master pane toggles override individual element visibility; disabling a master pane hides its content without altering hierarchy checkbox states or forcing master panes visible on selection. | `DEFINED` | `false` | `f7c64` |
| `F-DSN-CANVAS-001-C-005` | CanvasElement implementations expose uniform polymorphic visibility setters (set_visible_in_game_pane, set_visible_in_guide_pane) allowing SceneProjectionBuilder to dispatch visibility updates without class type checking. | `DEFINED` | `false` | `c36be` |
| `F-DSN-CANVAS-001-C-006` | Scene projection from DocumentContext models to CanvasElement instances uses decoupled Strategy Registries (DrawingProjectorRegistry, MovementTrajectoryRegistry) to ensure open-closed extensibility without procedural isinstance branching in coordinators. | `DEFINED` | `false` | `2b2a4` |






### F-DSN-CANVAS-002: Y-Axis Inverted Coordinate Transformation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `79ba2`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Maps between bottom-left engine coordinates and top-left Qt canvas coordinates using background height with zero offset drift.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-002-C-001` | All visual items overlay background scenery in exact 1:1 orientation parity with the in-game Arcade viewport. | `IMPLEMENTED` | `true` | `e3fb2` |

### F-DSN-CANVAS-003: Direct Walkbox Polygon and Vertex Manipulation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `75370`
- **References:** [Ref: Walkbox Manipulation](#ref-walkbox-manipulation), [UC-DSN-001](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

Renders walkbox polygons with draggable vertex handles and supports adding, moving, and deleting vertices.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-003-C-001` | Dragging vertex handles translates coordinates in real time and flags active document as dirty. | `IMPLEMENTED` | `true` | `b9ed1` |
| `F-DSN-CANVAS-003-C-002` | Double-clicking polygon edge inserts a new vertex; selecting a vertex and pressing Delete removes it. | `DEFINED` | `false` | `8366e` |

### F-DSN-CANVAS-004: Interactive Hotspot Outlines and Bounding Box Manipulation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `57576`
- **References:** [Ref: Hotspot Manipulation](#ref-hotspot-manipulation)

Renders hotspot boundaries with visual ID labels and interactive bounding handles for translation and resizing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-004-C-001` | Dragging the body of a hotspot moves all vertices and walk-to target synchronously. | `IMPLEMENTED` | `true` | `6e254` |
| `F-DSN-CANVAS-004-C-002` | Dragging bounding resize handles updates the dimensions of the hotspot. | `DEFINED` | `false` | `6032b` |

### F-DSN-CANVAS-005: Static Scenery Drawables, Ground Pivots, and Obstacle Gizmos
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `4d569`
- **References:** [Ref: Scenery Drawables Architecture](#ref-scenery-drawables-architecture)

Renders static image objects, animated sprites, draggable ground pivot crosshairs, and hatched obstacle collision outlines.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-005-C-001` | Every drawing possesses a unique identifier, with stable default IDs auto-assigned upon loading legacy scenes. | `IMPLEMENTED` | `true` | `793b8` |
| `F-DSN-CANVAS-005-C-002` | When blocks_movement is true, a hatched obstacle footprint is rendered to visualize pathfinding collision. | `DEFINED` | `false` | `553e6` |

### F-DSN-CANVAS-006: Movement Trajectory Gizmo Registry and Visual Guides
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `4cbe4`
- **References:** [Ref: Gizmo Registry Architecture](#ref-gizmo-registry-architecture)

Extensible visual trajectory subsystem decoupling runtime controllers from Qt canvas items via MovementGizmoRegistry.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-006-C-001` | Patrol movements render numbered waypoint handles connected by directional line segments. | `IMPLEMENTED` | `true` | `c080c` |
| `F-DSN-CANVAS-006-C-002` | Ellipse movements render ground orbital ellipses, elevated orbit rings, and dashed altitude drift limits. | `IMPLEMENTED` | `true` | `80271` |
| `F-DSN-CANVAS-006-C-003` | Unrecognized movement configurations render a safe fallback spawn point gizmo without canvas errors. | `DEFINED` | `false` | `78a09` |

### F-DSN-CANVAS-007: Three-Mode Guide Visibility and Selection-Exclusive Editing
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `5886d`
- **References:** [Ref: Guide Visibility Modes](#ref-guide-visibility-modes)

Dedicated passive guide lines layer and selection-exclusive interactive edit plane.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-007-C-001` | Global guide lines toggle in toolbar and menu switches passive guide visualization on and off for all scene objects simultaneously. | `DEFINED` | `false` | `bc2d7` |
| `F-DSN-CANVAS-007-C-002` | Guide lines layer renders neutral, non-interactive trajectory paths, walkbox boundaries, hotspot outlines, and ground pivots with zero mouse hit-testing. | `DEFINED` | `false` | `c51b1` |
| `F-DSN-CANVAS-007-C-003` | Interactive manipulation handles are hosted exclusively on the top Edit Plane strictly for the single entity currently selected in the hierarchy tree. | `DEFINED` | `false` | `38b6a` |
| `F-DSN-CANVAS-007-C-004` | Direct canvas selection is disabled; entity selection occurs strictly through the Scene Tree Hierarchy view. | `DEFINED` | `false` | `2e077` |
| `F-DSN-CANVAS-007-C-005` | Turning off the global guide lines toggle preserves interactive handles and trajectory guides for the currently selected entity on the Edit Plane. | `DEFINED` | `false` | `2938a` |

### F-DSN-CANVAS-008: Passive Game World Presentation (GamePane)
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `97298`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Renders a 100% passive, game-accurate visual preview of the scene world (Z=1) consisting of background scenery, depth-sorted scenery and character drawables, player character preview, and an independently toggleable foreground layer, with zero event handling.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-008-C-001` | GamePane renders background, depth-sorted drawables (by ground_y), and foreground back-to-front. | `DEFINED` | `false` | `fb6f9` |
| `F-DSN-CANVAS-008-C-002` | Foreground layer visibility is toggled independently and is disabled by default upon loading any scene. | `DEFINED` | `false` | `04d4c` |
| `F-DSN-CANVAS-008-C-003` | Animated sprites on GamePane render initial keyframe (Frame 0) statically at rest. | `DEFINED` | `false` | `a4c2c` |
| `F-DSN-CANVAS-008-C-004` | Moving objects on GamePane render at initial spawn coordinates without trajectories or gizmos. | `DEFINED` | `false` | `44623` |
| `F-DSN-CANVAS-008-C-005` | Player character sprite is rendered on GamePane at active spawn point with perspective scaling applied for spatial verification. | `DEFINED` | `false` | `7acd5` |
| `F-DSN-CANVAS-008-C-006` | Player character position defaults to scene start_point or selected entrance without rendering gizmos on GamePane. | `DEFINED` | `false` | `ac8bd` |
| `F-DSN-CANVAS-008-C-007` | All drawables and character sprites are rendered applying base scale and perspective scaling if defined. | `DEFINED` | `false` | `19e50` |
| `F-DSN-CANVAS-008-C-008` | Walkboxes, hotspots, and entrance navigation markers are never drawn on GamePane in any form. | `DEFINED` | `false` | `4770f` |
| `F-DSN-CANVAS-008-C-009` | GamePane mouse event dispatch returns False for all interactions with zero click interception. | `DEFINED` | `false` | `135d1` |
| `F-DSN-CANVAS-008-C-010` | Static drawings compute their ground anchor and visual bounding rect using canonical framework calculations. | `DEFINED` | `false` | `ffa04` |
| `F-DSN-CANVAS-008-C-011` | Entity drop shadows are omitted on GamePane to maintain a clean, uncluttered authoring preview. | `DEFINED` | `false` | `c965d` |
| `F-DSN-CANVAS-008-C-012` | Aerial entities apply visual altitude offset to sprite elevation while preserving ground_y for depth sorting. | `DEFINED` | `false` | `145c6` |
| `F-DSN-CANVAS-008-C-013` | Drawings with conditional visibility expressions (visible_if) remain visible by default in the authoring canvas. | `DEFINED` | `false` | `11fa1` |

### F-DSN-CANVAS-009: Neutral Reference Guides and Trajectories (GuidePane)
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `1a135`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Guide Visibility Modes](#ref-guide-visibility-modes)

Renders neutral, non-interactive reference wireframes and motion trajectories for all scene entities (Z=2) when global guide lines are enabled, displaying walkbox polygons, color-coded hotspot outlines, obstacle footprints, anchor points, animation bounding frames, entrance pins, and movement trajectories without any text labels.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-009-C-001` | GuidePane is toggled globally via Show Guide Lines toolbar button and defaults to active. | `DEFINED` | `false` | `0a92e` |
| `F-DSN-CANVAS-009-C-002` | GuidePane mouse event dispatch returns False unconditionally for all interactions with zero click interception. | `DEFINED` | `false` | `9750b` |
| `F-DSN-CANVAS-009-C-003` | Text labels are strictly omitted from GuidePane to maintain a clean, uncluttered visual overlay. | `DEFINED` | `false` | `15133` |
| `F-DSN-CANVAS-009-C-004` | Background and foreground layers render zero guide lines on GuidePane. | `DEFINED` | `false` | `4dd25` |
| `F-DSN-CANVAS-009-C-005` | GuidePane renders distinct color-coded polygons for walkboxes, exit hotspots, and regular interaction hotspots. | `DEFINED` | `false` | `ee143` |
| `F-DSN-CANVAS-009-C-006` | GuidePane renders ground anchor points for player character preview and stationary static drawings. | `DEFINED` | `false` | `aa648` |
| `F-DSN-CANVAS-009-C-007` | GuidePane renders a ground anchor point and a neutral bounding frame matching the scaled idle frame for stationary animated drawings. | `DEFINED` | `false` | `494d2` |
| `F-DSN-CANVAS-009-C-008` | GuidePane renders an anchor point and non-interactive movement trajectory path with circular waypoint ghost markers for patrol movement. | `DEFINED` | `false` | `063a5` |
| `F-DSN-CANVAS-009-C-009` | GuidePane renders a ground anchor crosshair, flight altitude orbital ellipse, and connecting vertical stem line for ellipse movement. | `DEFINED` | `false` | `6f825` |
| `F-DSN-CANVAS-009-C-010` | When a drawing has blocks_movement set to True, GuidePane renders a hatched obstacle footprint. | `DEFINED` | `false` | `5ff31` |
| `F-DSN-CANVAS-009-C-011` | GuidePane renders entrance markers and player spawn point pins. | `DEFINED` | `false` | `ab9f8` |
| `F-DSN-CANVAS-009-C-012` | When a hotspot defines a walk_to coordinate, GuidePane renders a target pin connected by a thin dashed line to the polygon. | `DEFINED` | `false` | `2b8ca` |
| `F-DSN-CANVAS-009-C-013` | Scene geometry elements (walkboxes, hotspots, entrances) are projected as CanvasElement instances in CanvasSceneModel and delegate rendering to draw_guide_pane. | `DEFINED` | `false` | `1fbc9` |
| `F-DSN-CANVAS-009-C-014` | Disabling GuidePane does not affect or hide the interactive edit handles of the currently selected entity on EditorPane. | `DEFINED` | `false` | `15756` |

---

## References

### Ref: Canvas Architecture
- Implementation: `src/pacdesigner/canvaspane/pane_manager.py`, `src/pacdesigner/canvaspane/scene_model.py`, `src/pacdesigner/canvaspane/protocols.py`, and `src/pacdesigner/canvaspane/panes/`.
- Architectural context: `docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md` and `docs/product/architecture/subsystems/scene_designer_canvas.md`.
- Migration Backlog: `docs/engineering/backlogs/canvas_3_pane_migration_backlog.md`.

### Ref: Walkbox Manipulation
- Implementation: `src/pacdesigner/canvaspane/elements/walkbox_element.py` and `src/pacdesigner/canvaspane/panes/editor_pane.py`.
- Specification: `docs/product/specs/dsn/DSN-CANVAS.md`.

### Ref: Hotspot Manipulation
- Implementation: `src/pacdesigner/canvaspane/elements/hotspot_element.py` and `src/pacdesigner/canvaspane/panes/editor_pane.py`.
- Specification: `docs/product/specs/dsn/DSN-CANVAS.md`.

### Ref: Scenery Drawables Architecture
- Implementation: `src/pacdesigner/canvaspane/elements/drawable_element.py` and `src/pacdesigner/canvaspane/drawing/`.
- Specification: `docs/product/architecture/subsystems/scene_designer_canvas.md`.

### Ref: Gizmo Registry Architecture
- Implementation: `src/pacdesigner/canvaspane/gizmos/` (`patrol_gizmo.py`, `ellipse_gizmo.py`, `stationary_gizmo.py`).
- Specification: `docs/product/architecture/subsystems/scene_designer_canvas.md`.

### Ref: Guide Visibility Modes
- Implementation: `src/pacdesigner/canvaspane/panes/guide_pane.py` and `src/pacdesigner/canvaspane/panes/editor_pane.py`.
- Architectural context: `docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md`.

