---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: "Scene Designer Canvas Viewport, Visual Tools, and Interactive Guides"
type: specification
status: DRAFT
description: "Interactive canvas viewport, layered scene rendering, coordinate transformation, pan and zoom navigation, and direct manipulation tools."
last_updated: 2026-10-18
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
- **In Scope:** Central QGraphicsView and QGraphicsScene canvas (`SceneCanvasView`), visual drawing manager (`SceneDrawingManager`), coordinate transformation between screen and scene space, canvas zoom/pan interactions, layer display (background, foreground, walkboxes, hotspots, movement guides), vertex manipulation handles (`VertexHandleItem`), and active canvas interaction tools (`SelectTool`, `AddVertexTool`, `HotspotCreationTool`).
- **Out of Scope:** Undo/redo command storage and stack dispatch mechanics (handled by `DSN-COMMAND-UNDO`), standalone property inspection forms (handled by `DSN-INSPECTOR`), scene hierarchy tree display (handled by `DSN-HIERARCHY`), and application window menus/toolbars (handled by `DSN-SHELL`).

### Narrative Story
> **As a** game designer configuring scene geometry,
> **I want to** visually inspect, pan, zoom, and directly manipulate walkbox polygons and interactive hotspot boundaries on the central canvas,
> **So that** I can accurately position walk zones, character spawn pivots, and interaction triggers against background scenery art.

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
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `37b6a`
- **References:** [Ref: Canvas Architecture](#ref-canvas-architecture)

Renders layered graphics items including background scenery, foreground elements, walkbox polygons, hotspot areas, and movement trajectory gizmos.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-001-C-001` | Canvas supports continuous zoom and pan centered on mouse position without vertex handle offset drift. | `DRAFT` | `false` | `90ac5` |
| `F-DSN-CANVAS-001-C-002` | Foreground layer visibility can be toggled or dimmed independently during editing. | `DRAFT` | `false` | `3d3c9` |

---

## References

### Ref: Canvas Architecture
- Architecture reference: `src/pacdesigner/canvas/scene_canvas_view.py` and `src/pacdesigner/canvas/scene_drawing_manager.py`.
