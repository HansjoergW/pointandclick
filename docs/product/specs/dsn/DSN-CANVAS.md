---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: "Scene Designer Canvas Viewport, Visual Tools, and Interactive Guides"
type: specification
status: ACTIVE
description: "Interactive canvas viewport, layered scene rendering, coordinate transformation, pan and zoom navigation, and direct manipulation tools."
last_updated: 2027-01-02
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
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)
- [UC-DSN-004: Hotspot and Walkbox Direct Manipulation in EditorPane](../../usecases/dsn/UC-DSN-004-hotspot-and-walkbox-direct-manipulation-in-editorpane.md)
- [UC-DSN-005: Movement Trajectory Direct Manipulation and Wireframe Editing in EditorPane](../../usecases/dsn/UC-DSN-005-movement-trajectory-direct-manipulation-in-editorpane.md)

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
| `F-DSN-CANVAS-001-C-002` | Canvas strictly separates rendering into three autonomous planes (GamePane, GuidePane, EditorPane) with internal depth sorting. | `IMPLEMENTED` | `true` | `e0fe6` |
| `F-DSN-CANVAS-001-C-003` | CanvasPaneManager coordinates three independent visibility toggles for GamePane, GuidePane, and EditorPane preserving item state and positions. | `IMPLEMENTED` | `true` | `b56e1` |
| `F-DSN-CANVAS-001-C-004` | Global master pane toggles override individual element visibility; disabling a master pane hides its content without altering hierarchy checkbox states or forcing master panes visible on selection. | `IMPLEMENTED` | `true` | `f7c64` |
| `F-DSN-CANVAS-001-C-005` | CanvasElement implementations expose uniform polymorphic visibility setters (set_visible_in_game_pane, set_visible_in_guide_pane) allowing SceneProjectionBuilder to dispatch visibility updates without class type checking. | `IMPLEMENTED` | `true` | `c36be` |
| `F-DSN-CANVAS-001-C-006` | Scene projection from DocumentContext models to CanvasElement instances uses decoupled Strategy Registries (DrawingProjectorRegistry, MovementTrajectoryRegistry) to ensure open-closed extensibility without procedural isinstance branching in coordinators. | `IMPLEMENTED` | `true` | `2b2a4` |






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
- **References:** [Ref: Walkbox Manipulation](#ref-walkbox-manipulation), [UC-DSN-001](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

Renders walkbox polygons with draggable vertex handles and supports adding, moving, and deleting vertices.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-003-C-001` | Dragging vertex handles translates coordinates in real time and flags active document as dirty. | `IMPLEMENTED` | `true` | `b9ed1` |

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
| `F-DSN-CANVAS-004-C-002` | Dragging bounding resize handles updates the dimensions of the hotspot in the inspector when the button is released. | `IMPLEMENTED` | `true` | `3b094` |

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
| `F-DSN-CANVAS-005-C-002` | When blocks_movement is true, a hatched obstacle footprint is rendered to visualize pathfinding collision. | `IMPLEMENTED` | `true` | `553e6` |
| `F-DSN-CANVAS-005-C-003` | `StaticDrawing` applies `flip_x` and `flip_y` strictly during pixmap loading (for both standalone images and cropped `Object-Sheet Manifest` sub-regions) so `GamePane` renders mirrored static and moving image drawables in 1:1 visual parity with `pacframework` without per-frame canvas transform overhead. | `IMPLEMENTED` | `true` | `edcac` |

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
| `F-DSN-CANVAS-006-C-003` | Unrecognized movement configurations render a safe fallback spawn point gizmo without canvas errors. | `IMPLEMENTED` | `true` | `78a09` |

### F-DSN-CANVAS-007: Three-Mode Guide Visibility and Selection-Exclusive Editing
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `5886d`
- **References:** [Ref: Guide Visibility Modes](#ref-guide-visibility-modes)

Dedicated passive guide lines layer and selection-exclusive interactive edit plane.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-007-C-001` | Global guide lines toggle in toolbar and menu switches passive guide visualization on and off for all scene objects simultaneously. | `IMPLEMENTED` | `true` | `bc2d7` |
| `F-DSN-CANVAS-007-C-002` | Guide lines layer renders neutral, non-interactive trajectory paths, walkbox boundaries, hotspot outlines, and ground pivots with zero mouse hit-testing. | `IMPLEMENTED` | `true` | `c51b1` |
| `F-DSN-CANVAS-007-C-003` | Interactive manipulation handles are hosted exclusively on the top Edit Plane strictly for the single entity currently selected in the hierarchy tree. | `IMPLEMENTED` | `true` | `38b6a` |
| `F-DSN-CANVAS-007-C-004` | Direct canvas selection is disabled; entity selection occurs strictly through the Scene Tree Hierarchy view. | `IMPLEMENTED` | `true` | `2e077` |
| `F-DSN-CANVAS-007-C-005` | Turning off the global guide lines toggle preserves interactive handles and trajectory guides for the currently selected entity on the Edit Plane. | `IMPLEMENTED` | `true` | `2938a` |

### F-DSN-CANVAS-008: Passive Game World Presentation (GamePane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `97298`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Renders a 100% passive, game-accurate visual preview of the scene world (Z=1) consisting of background scenery, depth-sorted scenery and character drawables, player character preview, and an independently toggleable foreground layer, with zero event handling.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-008-C-001` | GamePane renders background, depth-sorted drawables (by ground_y), and foreground back-to-front. | `IMPLEMENTED` | `true` | `fb6f9` |
| `F-DSN-CANVAS-008-C-002` | Foreground layer visibility is toggled independently and is disabled by default upon loading any scene. | `IMPLEMENTED` | `true` | `04d4c` |
| `F-DSN-CANVAS-008-C-003` | Animated sprites on GamePane render initial keyframe (Frame 0) statically at rest. | `IMPLEMENTED` | `true` | `a4c2c` |
| `F-DSN-CANVAS-008-C-004` | Moving objects on GamePane render at initial spawn coordinates without trajectories or gizmos. | `IMPLEMENTED` | `true` | `44623` |
| `F-DSN-CANVAS-008-C-005` | Player character sprite is rendered on GamePane at active spawn point with perspective scaling applied for spatial verification, defaulting to canonical framework base scale 1.5. | `IMPLEMENTED` | `true` | `3ef3b` |
| `F-DSN-CANVAS-008-C-006` | Player character position defaults to scene start_point or selected entrance without rendering gizmos on GamePane. | `IMPLEMENTED` | `true` | `ac8bd` |
| `F-DSN-CANVAS-008-C-007` | All drawables and character sprites are rendered applying base scale and perspective scaling if defined. | `IMPLEMENTED` | `true` | `19e50` |
| `F-DSN-CANVAS-008-C-008` | Walkboxes, hotspots, and entrance navigation markers are never drawn on GamePane in any form. | `IMPLEMENTED` | `true` | `4770f` |
| `F-DSN-CANVAS-008-C-009` | GamePane mouse event dispatch returns False for all interactions with zero click interception. | `IMPLEMENTED` | `true` | `135d1` |
| `F-DSN-CANVAS-008-C-010` | Static drawings compute their ground anchor and visual bounding rect using canonical framework calculations. | `IMPLEMENTED` | `true` | `ffa04` |
| `F-DSN-CANVAS-008-C-011` | Entity drop shadows are omitted on GamePane to maintain a clean, uncluttered authoring preview. | `IMPLEMENTED` | `true` | `c965d` |
| `F-DSN-CANVAS-008-C-012` | `GamePane` renders drawables and `Player` with `anchor_offset_y * current_scale` and unscaled `elevation` while preserving `ground_y` for depth sorting. | `IMPLEMENTED` | `true` | `f6675` |
| `F-DSN-CANVAS-008-C-013` | Drawings with conditional visibility expressions (visible_if) remain visible by default in the authoring canvas. | `IMPLEMENTED` | `true` | `11fa1` |
| `F-DSN-CANVAS-008-C-014` | When a `StaticImageDrawingModel` or `MovingImageDrawingModel` references an `Object-Sheet Manifest` with `object_id`, `StaticDrawing` resolves the manifest and crops the backing `QPixmap` to `(x, y, width, height)` via `QPixmap.copy(...)` so `GamePane` renders the exact sub-region in 1:1 visual parity with `pacframework`, caching the cropped pixmap and falling back cleanly if the manifest or `object_id` is invalid. | `IMPLEMENTED` | `true` | `78394` |
| `F-DSN-CANVAS-008-C-015` | `PlayerCharacterElement` and `DrawableElement` (`animated_sprite`, `moving_image`) resolve effective perspective scaling via the canonical `resolve_perspective_scaling` helper against `scene.scenery.perspective_scaling`, updating live on `GamePane` whenever scene-level or entity-level perspective scaling changes. | `IMPLEMENTED` | `true` | `73548` |
| `F-DSN-CANVAS-008-C-016` | `StaticDrawing` and `AnimatedDrawing` render all drawables (`static_img_object`, `moving_image`, `animated_sprite`) on `GamePane` from their bottom-center ground anchor (`position` or movement origin) and unified `(width, height)` dimensions (with independent X/Y scaling when non-uniform and perspective factor applied uniformly to both axes) using the canonical `pacframework` bottom-center layout helper for 1:1 visual parity. | `IMPLEMENTED` | `true` | `927e7` |

### F-DSN-CANVAS-009: Neutral Reference Guides and Trajectories (GuidePane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `1a135`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Guide Visibility Modes](#ref-guide-visibility-modes)

Renders neutral, non-interactive reference wireframes and motion trajectories for all scene entities (Z=2) when global guide lines are enabled, displaying walkbox polygons, color-coded hotspot outlines, obstacle footprints, anchor points, animation bounding frames, entrance pins, and movement trajectories without any text labels.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-009-C-001` | GuidePane is toggled globally via Show Guide Lines toolbar button and defaults to active. | `IMPLEMENTED` | `true` | `0a92e` |
| `F-DSN-CANVAS-009-C-002` | GuidePane mouse event dispatch returns False unconditionally for all interactions with zero click interception. | `IMPLEMENTED` | `true` | `9750b` |
| `F-DSN-CANVAS-009-C-003` | Text labels are strictly omitted from GuidePane to maintain a clean, uncluttered visual overlay. | `IMPLEMENTED` | `true` | `15133` |
| `F-DSN-CANVAS-009-C-004` | Background and foreground layers render zero guide lines on GuidePane. | `IMPLEMENTED` | `true` | `4dd25` |
| `F-DSN-CANVAS-009-C-005` | GuidePane renders distinct color-coded polygons for walkboxes, exit hotspots, and regular interaction hotspots. | `IMPLEMENTED` | `true` | `ee143` |
| `F-DSN-CANVAS-009-C-006` | GuidePane renders ground anchor points for player character preview and stationary static drawings. | `IMPLEMENTED` | `true` | `aa648` |
| `F-DSN-CANVAS-009-C-007` | GuidePane renders a ground anchor point and a neutral bounding frame matching the scaled idle frame for stationary animated drawings. | `IMPLEMENTED` | `true` | `494d2` |
| `F-DSN-CANVAS-009-C-008` | GuidePane renders an anchor point and non-interactive movement trajectory path with circular waypoint ghost markers for patrol movement. | `IMPLEMENTED` | `true` | `063a5` |
| `F-DSN-CANVAS-009-C-009` | GuidePane renders a ground anchor crosshair, flight altitude orbital ellipse, and connecting vertical stem line for ellipse movement. | `IMPLEMENTED` | `true` | `6f825` |
| `F-DSN-CANVAS-009-C-010` | When a drawing has blocks_movement set to True, GuidePane renders a hatched obstacle footprint. | `IMPLEMENTED` | `true` | `5ff31` |
| `F-DSN-CANVAS-009-C-011` | GuidePane renders entrance markers and player spawn point pins. | `IMPLEMENTED` | `true` | `ab9f8` |
| `F-DSN-CANVAS-009-C-012` | When a hotspot defines a walk_to coordinate, GuidePane renders a target pin connected by a thin dashed line to the polygon. | `IMPLEMENTED` | `true` | `2b8ca` |
| `F-DSN-CANVAS-009-C-013` | Scene geometry elements (walkboxes, hotspots, entrances) are projected as CanvasElement instances in CanvasSceneModel and delegate rendering to draw_guide_pane. | `IMPLEMENTED` | `true` | `1fbc9` |
| `F-DSN-CANVAS-009-C-014` | Disabling GuidePane does not affect or hide the interactive edit handles of the currently selected entity on EditorPane. | `IMPLEMENTED` | `true` | `15756` |
| `F-DSN-CANVAS-009-C-015` | When a drawing has an attached positional audio emitter and its `audio` guide toggle is enabled, GuidePane renders concentric non-interactive `min_distance` (inner) and `max_distance` (outer dashed) attenuation circles centered on the drawing's anchor position. | `IMPLEMENTED` | `true` | `7fdfc` |
| `F-DSN-CANVAS-009-C-016` | When `scene.scenery.perspective_scaling` is configured, `GuidePane` renders two non-interactive horizontal dashed reference lines across the full scene width at `y_near` and `y_far` (with no text labels, per `F-DSN-CANVAS-009-C-003`), updating automatically when scene perspective scaling or world bounds change. | `IMPLEMENTED` | `true` | `71585` |
| `F-DSN-CANVAS-009-C-017` | `GuidePane` renders every visible walkbox polygon from `player.walkboxes` (rendering conditional walkboxes with `enabled_if` set using a dashed outline) and highlights overlapping interior regions or shared positive-length portal edges between pairs of visible connected walkboxes with a subtle visual connectivity indicator without text labels (per `F-DSN-CANVAS-009-C-003`). | `IMPLEMENTED` | `true` | `a4167` |

### F-DSN-CANVAS-010: Selection-Exclusive Geometry Direct Manipulation (EditorPane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3dab3`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Walkbox Manipulation](#ref-walkbox-manipulation), [Ref: Hotspot Manipulation](#ref-hotspot-manipulation)

Interactive direct manipulation handles, vertex multi-selection, dragging, keyboard nudging, and polygon boundary wireframe rendering on EditorPane (Z=3) for selected scene geometry entities (walkboxes, hotspots) with atomic undo/redo dispatch.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-010-C-001` | When a walkbox or hotspot entity is selected in the hierarchy tree, EditorPane renders its polygon outline wireframe with high-contrast, visually prominent vertex handles. | `IMPLEMENTED` | `true` | `9cc22` |
| `F-DSN-CANVAS-010-C-002` | A single vertex handle on the selected entity can be selected via mouse click, highlighting the handle. | `IMPLEMENTED` | `true` | `34e18` |
| `F-DSN-CANVAS-010-C-003` | Multiple vertex handles can be selected additively by clicking with the Shift modifier key pressed. | `IMPLEMENTED` | `true` | `a4674` |
| `F-DSN-CANVAS-010-C-004` | Dragging one or more selected vertex handles moves all selected vertices synchronously in scene space by the mouse drag delta. | `IMPLEMENTED` | `true` | `6e522` |
| `F-DSN-CANVAS-010-C-005` | Dropping the dragged vertices commits the final coordinates to the model, synchronizes the inspector and other active panes, and pushes a single atomic QUndoCommand with previous and new coordinates. | `IMPLEMENTED` | `true` | `c053c` |
| `F-DSN-CANVAS-010-C-006` | Selected vertex handles can be nudged using keyboard arrow keys by exactly 1 pixel in scene resolution per keystroke. | `IMPLEMENTED` | `true` | `cfa87` |
| `F-DSN-CANVAS-010-C-007` | Holding Shift while pressing arrow keys nudges selected vertex handles by 5 pixels in scene resolution per keystroke. | `IMPLEMENTED` | `true` | `6fd60` |
| `F-DSN-CANVAS-010-C-008` | Each keyboard arrow nudge pushes an atomic QUndoCommand and immediately updates EditorPane, GuidePane, GamePane, and the Inspector. | `IMPLEMENTED` | `true` | `309e6` |
| `F-DSN-CANVAS-010-C-009` | Adding and deleting polygon vertices is managed exclusively through the Inspector coordinate list widget, updating all canvas panes immediately upon change. | `IMPLEMENTED` | `true` | `bf610` |
| `F-DSN-CANVAS-010-C-010` | Any vertex modification in the Inspector immediately synchronizes vertex handles on EditorPane and reference outlines on GuidePane without requiring tree reselection. | `IMPLEMENTED` | `true` | `5e3bb` |
| `F-DSN-CANVAS-010-C-011` | Clicking on empty canvas space outside any handle deselects all currently selected handles while maintaining entity selection in hierarchy tree. | `IMPLEMENTED` | `true` | `493b6` |
| `F-DSN-CANVAS-010-C-012` | Direct manipulation is strictly handle-driven; clicking or dragging inside the filled polygon body does not translate the polygon. | `IMPLEMENTED` | `true` | `729ef` |
| `F-DSN-CANVAS-010-C-013` | Polygon outlines and vertex handles are rendered in EditorPane regardless of whether the passive GuidePane toggle is enabled or disabled. | `IMPLEMENTED` | `true` | `e51f5` |
| `F-DSN-CANVAS-010-C-014` | When a `<walkbox_id>` child node is selected in the hierarchy tree, `EditorPane` hosts interactive vertex handles strictly for that selected walkbox while all other visible walkboxes remain rendered passively on `GuidePane` as alignment references (selecting the `Walkboxes` group node activates no edit handles); vertex drags, nudges, and inspector edits commit strictly to the selected `WalkboxModel` via atomic `QUndoCommand`s. | `IMPLEMENTED` | `true` | `17ead` |

### F-DSN-CANVAS-011: Drawable Anchor and Patrol Trajectory Direct Manipulation (EditorPane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `516dd`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Scenery Drawables Architecture](#ref-scenery-drawables-architecture), [Ref: Gizmo Registry Architecture](#ref-gizmo-registry-architecture)

Interactive direct manipulation on EditorPane (Z=3) for stationary drawables via anchor point crosshairs and moving drawables via patrol waypoint handles and connecting trajectory wireframes, with scaling delegated strictly to the Inspector.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-011-C-001` | Direct canvas scaling handles are omitted, and entity scaling is managed exclusively through Inspector property controls. | `IMPLEMENTED` | `true` | `87b3d` |
| `F-DSN-CANVAS-011-C-002` | When a stationary drawable is selected in the hierarchy tree, EditorPane renders solely its ground anchor crosshair as an interactive manipulation handle. | `IMPLEMENTED` | `true` | `fb3ce` |
| `F-DSN-CANVAS-011-C-003` | Dragging the ground anchor crosshair moves the stationary drawable position, pushing an atomic QUndoCommand on mouse release and updating Inspector coordinates immediately. | `IMPLEMENTED` | `true` | `8126b` |
| `F-DSN-CANVAS-011-C-004` | Selected stationary drawable anchor points can be nudged with keyboard arrow keys by 1 pixel, or 5 pixels with Shift held, dispatching atomic undo commands. | `IMPLEMENTED` | `true` | `6a959` |
| `F-DSN-CANVAS-011-C-005` | When a drawable's movement component node is selected in the hierarchy tree, EditorPane renders its trajectory path wireframe connecting waypoints and interactive waypoint handles; selecting the parent drawing node does not activate waypoint editing handles. | `IMPLEMENTED` | `true` | `c8cb9` |
| `F-DSN-CANVAS-011-C-006` | A single patrol waypoint handle can be selected via mouse click, and multiple waypoints can be selected additively by clicking with Shift held. | `IMPLEMENTED` | `true` | `95589` |
| `F-DSN-CANVAS-011-C-007` | Dragging one or more selected patrol waypoints translates all selected waypoints synchronously by the mouse drag delta, preserving vertex selection and pushing an atomic QUndoCommand on release. | `IMPLEMENTED` | `true` | `7cfd7` |
| `F-DSN-CANVAS-011-C-008` | Selected patrol waypoints can be nudged using keyboard arrow keys by 1 pixel, or 5 pixels with Shift held, preserving vertex selection and immediately updating coordinates and active panes. | `IMPLEMENTED` | `true` | `7f237` |
| `F-DSN-CANVAS-011-C-009` | Adding and removing patrol waypoints is managed exclusively through the Inspector waypoint coordinate list, synchronizing canvas handles immediately. | `IMPLEMENTED` | `true` | `e66fd` |
| `F-DSN-CANVAS-011-C-010` | Modifications to waypoint coordinates in the Inspector immediately update waypoint handles and connecting trajectory lines on EditorPane without requiring GuidePane activation. | `IMPLEMENTED` | `true` | `0ef45` |
| `F-DSN-CANVAS-011-C-011` | When a drawable or `Player` defines a non-zero `elevation` (`elevation != 0`), `EditorPane` renders a vertically constrained, zoom-invariant draggable elevation handle connected to the ground anchor crosshair by a vertical stem (supporting vertical drag and 1px / Shift+5px vertical arrow-key nudging with atomic `QUndoCommand` commits and preserved handle selection per `P-CDE-QT6-016`), while keeping the ground anchor crosshair exclusively for `(x, y)` object translation and `anchor_offset_y` strictly Inspector-driven. | `IMPLEMENTED` | `true` | `97920` |
| `F-DSN-CANVAS-011-C-012` | When any drawable (`static_img_object`, `moving_image`, or `animated_sprite`) parent node is selected in the hierarchy tree, `EditorPane` renders 5 zoom-invariant interactive resize handles along the top and side edges of its visual bounding box (`NW`, `N`, `NE`, `W`, `E`) alongside the bottom-center ground anchor crosshair (avoiding overlap with the ground anchor on the bottom baseline), enabling direct interactive resizing on the canvas (superseding `F-DSN-CANVAS-011-C-001`). | `IMPLEMENTED` | `true` | `78b4f` |
| `F-DSN-CANVAS-011-C-013` | Dragging a drawable resize handle (`NW`, `N`, `NE`, `W`, `E`) on `EditorPane` keeps the bottom-center ground anchor (`position` or movement origin) fixed in place while expanding or shrinking width symmetrically left/right (`+/-delta_w / 2`) and height upward (`+delta_h`) in live preview on `GamePane`; corner handles (`NW`, `NE`) preserve the active aspect ratio by default (unlockable via Inspector Lock Aspect Ratio toggle), edge handles adjust width (`E`/`W`) or height (`N`) independently, drags under active `Perspective Scaling` divide visual delta by `perspective_factor(ground_y)` and snap via `round()` (`DR-007`) to exact integer base `(width, height)` clamped to `>= 1`, and mouse release commits a single atomic `UpdateDrawingSizeCommand` (`QUndoCommand`). | `IMPLEMENTED` | `true` | `736b8` |

### F-DSN-CANVAS-012: Ellipse Trajectory Direct Manipulation (EditorPane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3aa4a`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Gizmo Registry Architecture](#ref-gizmo-registry-architecture)

Interactive direct manipulation on EditorPane (Z=3) for ellipse movement trajectories via ground anchor, vertical altitude flight center, orbital wireframe preview, and axis-constrained radius handles.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-012-C-001` | When a drawable's movement component node with ellipse movement is selected in the hierarchy tree, EditorPane renders the ground anchor, connecting altitude stem, orbital ellipse wireframe curve, and active manipulation handles. | `IMPLEMENTED` | `true` | `a7cde` |
| `F-DSN-CANVAS-012-C-002` | Ground anchor handle can be selected and translated horizontally and vertically via drag or arrow keys, translating the entire flight trajectory synchronously while preserving handle selection. | `IMPLEMENTED` | `true` | `37dd8` |
| `F-DSN-CANVAS-012-C-003` | `EllipseMovementGizmo` renders its elevated orbit ring using the parent drawing's `elevation` (no duplicate movement altitude field) and displays the vertical altitude handle only when `elevation != 0`. | `IMPLEMENTED` | `true` | `8dae4` |
| `F-DSN-CANVAS-012-C-004` | Vertical altitude handle manipulation is strictly constrained to vertical axis, adjusting flight altitude without modifying ground anchor position. | `IMPLEMENTED` | `true` | `5bff3` |
| `F-DSN-CANVAS-012-C-005` | Horizontal radius handle is positioned at right apex of orbital ellipse, constrained to horizontal dragging and nudging adjusting radius_x. | `IMPLEMENTED` | `true` | `2b07d` |
| `F-DSN-CANVAS-012-C-006` | Vertical radius handle is positioned at bottom apex of orbital ellipse, constrained to vertical dragging and nudging adjusting radius_y. | `IMPLEMENTED` | `true` | `8c44f` |
| `F-DSN-CANVAS-012-C-007` | Manipulating any ellipse handle pushes an atomic QUndoCommand upon mouse release or keyboard nudge, preserving active handle selection across command recreation. | `IMPLEMENTED` | `true` | `ac038` |
| `F-DSN-CANVAS-012-C-008` | Modifications to ellipse parameters in Inspector immediately update handles and trajectory wireframe curves on EditorPane without requiring GuidePane activation. | `IMPLEMENTED` | `true` | `9836d` |
| `F-DSN-CANVAS-012-C-009` | Inward dragging or keyboard nudging of horizontal and vertical radius handles is clamped to a non-negative minimum threshold preventing radius inversion. | `IMPLEMENTED` | `true` | `537bc` |

### F-DSN-CANVAS-013: Hotspot Walk-To Pin Direct Manipulation (EditorPane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `1b2e3`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Hotspot Manipulation](#ref-hotspot-manipulation)

Interactive direct manipulation on EditorPane (Z=3) for hotspot walk-to target pins, supporting unified multi-selection with polygon vertices and atomic undo dispatch.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-013-C-001` | When a hotspot entity defining a walk-to coordinate is selected, EditorPane renders the walk-to target pin in a distinct color and shape from polygon vertices, connected by a dashed guide line. | `IMPLEMENTED` | `true` | `3e65a` |
| `F-DSN-CANVAS-013-C-002` | A single mouse click selects the walk-to pin exclusively, highlighting the pin. | `IMPLEMENTED` | `true` | `3ab9f` |
| `F-DSN-CANVAS-013-C-003` | Holding Shift while clicking allows unified additive multi-selection of the walk-to pin together with one or more hotspot polygon vertices. | `IMPLEMENTED` | `true` | `6812c` |
| `F-DSN-CANVAS-013-C-004` | Dragging selected handles translates the walk-to pin and any simultaneously selected polygon vertices synchronously in scene space by the mouse drag delta. | `IMPLEMENTED` | `true` | `19b23` |
| `F-DSN-CANVAS-013-C-005` | Dropping the dragged handles commits new coordinates to the model, updating Inspector walk-to fields and pushing a single atomic QUndoCommand. | `IMPLEMENTED` | `true` | `81518` |
| `F-DSN-CANVAS-013-C-006` | Selected walk-to pins can be nudged using keyboard arrow keys by 1 pixel, or 5 pixels with Shift held, dispatching atomic undo commands. | `IMPLEMENTED` | `true` | `31478` |
| `F-DSN-CANVAS-013-C-007` | Modifications to walk-to coordinates in the Inspector immediately update the walk-to pin handle position on EditorPane and guide marker on GuidePane. | `IMPLEMENTED` | `true` | `485e2` |

### F-DSN-CANVAS-014: Player Spawn and Scene Entrance Direct Manipulation (EditorPane)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a29de`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Interactive direct manipulation on EditorPane (Z=3) for player spawn anchor and scene entrance target pins with dedicated individual entrance inspector form.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-014-C-001` | When Player node is selected in hierarchy tree, EditorPane renders solely the player spawn ground anchor crosshair as an interactive manipulation handle. | `IMPLEMENTED` | `true` | `43077` |
| `F-DSN-CANVAS-014-C-002` | Dragging the player spawn anchor or nudging via arrow keys repositions player start coordinates, dispatching atomic QUndoCommand and synchronizing Inspector. | `IMPLEMENTED` | `true` | `6e88b` |
| `F-DSN-CANVAS-014-C-003` | When an individual entrance node is selected in hierarchy tree, Inspector displays a dedicated form editing entrance name, x coordinate, y coordinate, and facing direction. | `IMPLEMENTED` | `true` | `f7f13` |
| `F-DSN-CANVAS-014-C-004` | When an individual entrance node is selected in hierarchy tree, EditorPane renders its target pin marker as an interactive manipulation handle. | `IMPLEMENTED` | `true` | `0be04` |
| `F-DSN-CANVAS-014-C-005` | Dragging an individual entrance pin or nudging via arrow keys repositions entrance coordinates, dispatching atomic QUndoCommand and updating Inspector and GuidePane immediately. | `IMPLEMENTED` | `true` | `504dc` |

### F-DSN-CANVAS-015: Zoom-Invariant Handles, Contextual Hotspot Wireframes & Selection Retention
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `7ee79`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Hotspot Manipulation](#ref-hotspot-manipulation)

Consistent visual sizing for manipulation gizmos across zoom levels, persistent hierarchy selection, and contextual hotspot polygon outlines.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-015-C-001` | Vertex handles, ground anchor crosshairs, and walk-to pins maintain a constant visual screen diameter and hit tolerance regardless of viewport zoom level. | `IMPLEMENTED` | `true` | `c8969` |
| `F-DSN-CANVAS-015-C-002` | When a scenery or drawable hotspot is selected in EditorPane, its polygon boundary edges and translucent fill are rendered clearly, independent of GuidePane visibility. | `IMPLEMENTED` | `true` | `9e8ba` |
| `F-DSN-CANVAS-015-C-003` | Clicking into empty canvas areas does not clear the active hierarchy tree selection; elements remain selected and active in EditorPane until explicitly changed. | `IMPLEMENTED` | `true` | `f95ed` |

---

### F-DSN-CANVAS-016: 3-Pane Viewport Clipping & Parallax Scrollbars
- **Status:** `IMPLEMENTED`
- **Tested:** `true`
- **Hash:** `d7705`
- **Visual Reference:** ![3-Pane Viewport Clipping & Parallax Scrollbar](../../../IdeasGathering/assets/designer_3pane_viewport_clipping.svg)

GamePane clips rendering to the active camera viewport frame (from `game_config.json`, fallback `1280x720`) and scrubs across `world_bounds` via dedicated parallax scrollbars, while GuidePane and EditorPane render unclipped across the full `world_bounds`.

| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-016-C-001` | GamePane clips scene and parallax layer rendering to the active viewport frame resolved from `game_config.json` (`window.width` x `window.height`, fallback `1280x720`). | `IMPLEMENTED` | `true` | `b842b` |
| `F-DSN-CANVAS-016-C-002` | Horizontal/vertical parallax scrollbars appear when `world_bounds` exceeds viewport dimensions and scrub virtual `camera_x`/`camera_y` independently of canvas pan/zoom. | `IMPLEMENTED` | `true` | `86617` |
| `F-DSN-CANVAS-016-C-003` | GuidePane and EditorPane render unclipped across the full `world_bounds` and beyond when zoomed out. | `IMPLEMENTED` | `true` | `50537` |
| `F-DSN-CANVAS-016-C-004` | A toggleable `Pin GamePane` mode (persisted in `QSettings`, defaulting to ON) controls parallax scrollbar behavior: when ON, GamePane remains stationary at its current viewport position while scrollbars shift the scene world and parallax layers underneath; when OFF, scrollbars move the GamePane across the scene. | `IMPLEMENTED` | `true` | `fa242` |
| `F-DSN-CANVAS-016-C-005` | Mouse wheel zoom and mouse-drag panning operate identically regardless of `Pin GamePane` state, allowing free zoom/pan even past GamePane bounds. | `IMPLEMENTED` | `true` | `590cc` |
| `F-DSN-CANVAS-016-C-006` | `ParallaxLayerElement` renders each parallax layer on `GamePane` using the canonical `calculate_parallax_layer_size` helper with `scale_x` and `scale_y` applied from the bottom-left origin `(origin_x, origin_y)` and tiling step `(scaled_w, scaled_h)`, maintaining 1:1 visual parity with `ParallaxSceneryRenderer`. | `IMPLEMENTED` | `true` | `4be8d` |

---

### F-DSN-CANVAS-017: Static Positional Audio Emitter Visualization & Direct Manipulation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a7df0`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Renders passive spatial attenuation guides on GuidePane and a selection-exclusive draggable position handle with concentric attenuation preview rings on EditorPane for static positional audio emitters.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-017-C-001` | When a static positional audio emitter has its GuidePane toggle enabled, GuidePane renders a non-interactive center anchor and concentric min_distance (inner) and max_distance (outer dashed) attenuation circles at emitter.position. | `IMPLEMENTED` | `true` | `affa7` |
| `F-DSN-CANVAS-017-C-002` | When a static positional audio emitter is selected in the hierarchy tree, EditorPane renders a zoom-invariant draggable position handle and concentric min_distance/max_distance preview circles independent of GuidePane visibility, while radius adjustments remain strictly Inspector-driven. | `IMPLEMENTED` | `true` | `c89b9` |
| `F-DSN-CANVAS-017-C-003` | Dragging the static emitter position handle or nudging it with arrow keys (1 pixel, or 5 pixels with Shift held) translates emitter.position in scene space, commits an atomic QUndoCommand, and immediately synchronizes GuidePane and the Inspector. | `IMPLEMENTED` | `true` | `c2ee7` |
| `F-DSN-CANVAS-017-C-004` | Modifying position, min_distance, or max_distance in the Inspector immediately updates the static emitter handle and attenuation circles on EditorPane and GuidePane without requiring tree reselection. | `IMPLEMENTED` | `true` | `459f5` |

---

### F-DSN-CANVAS-018: In-Canvas Live Entity Animation & Movement Preview
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `8ddd9`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture), [Ref: Scenery Drawables Architecture](#ref-scenery-drawables-architecture)

Allows authors to play, pause, and reset live sprite-sheet animations and autonomous movement trajectories directly on `GamePane` (globally or isolated to a single selected entity) to inspect motion, Z-order depth sorting, and wide-scene framing without launching a full game preview subprocess.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-018-C-001` | Transport controls (`Play`, `Pause`, `Reset`, plus a single-entity `Solo Preview` toggle) drive live `Sprite-Sheet Manifest` frame advancement and movement controller trajectory stepping directly on `GamePane`. | `DRAFT` | `false` | `5a77f` |
| `F-DSN-CANVAS-018-C-002` | While live canvas playback is active, all scene-editing interactions on `EditorPane` and mutating canvas gestures are blocked/locked to prevent model edits during simulation; stopping or resetting restores the exact authored rest pose and coordinates without marking the document dirty. | `DRAFT` | `false` | `ee321` |
| `F-DSN-CANVAS-018-C-003` | During live playback, `GamePane` dynamically recalculates ground-pivot Z-order sorting and `Perspective Scaling` per tick with 1:1 parity against `pacframework` rendering order so moving entities weave accurately behind and in front of scenery drawables. | `DRAFT` | `false` | `b5488` |
| `F-DSN-CANVAS-018-C-004` | In wide/parallax scenes (`world_bounds` exceeding the `GamePane` viewport), authors can still scrub parallax scrollbars (and pan/zoom the canvas viewport) while live animation playback is running to inspect moving entities across the full scene extent. *(Open design detail: optional follow-entity camera toggle during solo playback.)* | `DRAFT` | `false` | `c3342` |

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
- Implementation: `src/pacdesigner/canvaspane/` (`movement_gizmos.py`, `ellipse_movement_gizmo.py`).
- Specification: `docs/product/architecture/subsystems/scene_designer_canvas.md`.

### Ref: Guide Visibility Modes
- Implementation: `src/pacdesigner/canvaspane/panes/guide_pane.py` and `src/pacdesigner/canvaspane/panes/editor_pane.py`.
- Architectural context: `docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md`.

