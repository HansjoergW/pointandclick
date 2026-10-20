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
- **In Scope:** Central QGraphicsView and QGraphicsScene canvas (`SceneCanvasView`), visual drawing manager (`SceneDrawingManager`), coordinate transformation between screen and scene space, canvas zoom/pan interactions, layer display (background, foreground, walkboxes, hotspots, scenery drawables, movement guides), vertex manipulation handles (`VertexHandleItem`), active canvas interaction tools (`SelectTool`, `AddVertexTool`, `HotspotCreationTool`), and multi-mode guide visibility.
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

### F-DSN-CANVAS-001: Interactive Scene Viewport and Layer Rendering
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `f6640`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Renders layered graphics items across five dedicated canvas planes including background scenery, depth-sorted objects, disabled-by-default foreground, passive guides, and the active edit plane.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-001-C-001` | Canvas supports continuous zoom and pan centered on mouse position without vertex handle offset drift. | `IMPLEMENTED` | `true` | `90ac5` |
| `F-DSN-CANVAS-001-C-002` | Canvas strictly separates rendering into five stacking planes: Background (Z=0), Object plane sorted by anchor Y (Z=100-999), Foreground layer (Z=1000), Passive Guide Lines (Z=2000), and Edit Plane (Z=3000). | `DEFINED` | `false` | `a529d` |
| `F-DSN-CANVAS-001-C-003` | Foreground layer visibility is toggled independently and is disabled by default upon loading any scene. | `DEFINED` | `false` | `04d4c` |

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

---

## References

### Ref: Canvas Architecture
- Implementation: `src/pacdesigner/canvas/scene_canvas_view.py` and `src/pacdesigner/canvas/scene_drawing_manager.py`.
- Architectural context: `docs/product/architecture/subsystems/scene_designer.md`.

### Ref: Walkbox Manipulation
- Implementation: `src/pacdesigner/canvas/items/walkbox_item.py` and `src/pacdesigner/canvas/items/vertex_handle_item.py`.

### Ref: Hotspot Manipulation
- Implementation: `src/pacdesigner/canvas/items/hotspot_item.py` and `src/pacdesigner/canvas/tools/hotspot_creation_tool.py`.

### Ref: Scenery Drawables Architecture
- Implementation: `src/pacdesigner/canvas/items/drawable_item.py`.

### Ref: Gizmo Registry Architecture
- Implementation: `src/pacdesigner/canvas/items/gizmos/registry.py`, `patrol_gizmo.py`, `ellipse_gizmo.py`, and `default_spawn_gizmo.py`.

### Ref: Guide Visibility Modes
- Planning reference: `docs/engineering/tasks/planned/TASK-198-designer-canvas-guide-visibility-and-selection-editing-modes.md` and `notes.txt`.
