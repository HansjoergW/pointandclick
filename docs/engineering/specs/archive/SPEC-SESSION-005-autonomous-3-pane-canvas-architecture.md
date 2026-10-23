---
id: SPEC-SESSION-005
session_id: SPEC-SESSION-005
title: "Scene Designer Specification Refinement: Autonomous 3-Pane Canvas Architecture and Strategy-Composed Elements"
type: specification
status: completed
description: "SpecSession capturing architectural decisions for the autonomous 3-pane canvas layer model (GamePane, GuidePane, EditorPane), CanvasSceneModel, CanvasElement protocol, and strategy-driven movement gizmos."
created_at: 2026-10-23
conversation_ids:
  - 6d1f246f-2c0d-40ad-b400-ddaaa33ea779
tags: [spec_session, designer, canvas, panes, architecture, adr, canvas_element, movement_gizmo]
---

# SPEC-SESSION-005: Scene Designer Autonomous 3-Pane Canvas Architecture

## Metadata
- **Session ID:** `SPEC-SESSION-005`
- **Status:** COMPLETED
- **Conversation ID:** `6d1f246f-2c0d-40ad-b400-ddaaa33ea779`
- **ADR Reference:** [ADR-012: Scene Designer Canvas 3-Pane Architecture](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
- **Subsystem Architecture Reference:** [Scene Designer Canvas Subsystem](../../../product/architecture/subsystems/scene_designer_canvas.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md)
- **Source Notes & Feedback:**
  - [notes.txt](../../../notes.txt#L9-L18) (Foreground default off, 3 distinct modes, guide visibility decoupling, click ambiguity, editability).

---

## I. Context & Architectural Decisions

Following usability testing and analysis of the canvas viewport in `pacdesigner` (and notes from previous iterations), direct object manipulation and visualization suffered from conflicting responsibilities:
1. **Click-Stealing & Selection Ambiguity:** Clicking on canvas artwork (e.g. lanterns) hijacked selection or intercepted mouse clicks, while clicking on walkbox polygons or vertices failed or was ignored.
2. **Coupled Visibility & Editability:** Walkbox editing handles were previously tied to the global "Show Guides" toggle.
3. **Global Z-Index Fragility:** Hardcoded global Z values created brittle rendering and event ordering across disparate classes.

### Frozen Core Decisions

1. **Autonomous 3-Pane Model (`GamePane` $\to$ `GuidePane` $\to$ `EditorPane`):**
   - Each pane implements the `CanvasPane` protocol (`is_active`, `set_active()`, `draw(painter)`, `on_mouse_...`).
   - Coordinated by `CanvasPaneManager` rendered sequentially back to front.
   - **`GamePane`:** Passive game world (background, drawables, foreground). Foreground is **disabled by default**. 0% interactive (mouse events immediately return `False`).
   - **`GuidePane`:** Neutral reference geometry (walkbox outlines, hotspot bounds, trajectory lines, obstacle footprints). Controlled by toolbar "Show Guides" toggle. 100% passive overlay (mouse events immediately return `False`).
   - **`EditorPane`:** Interactive workspace. Hosts draggable vertex handles and trajectory gizmos **strictly for the single entity currently selected in the tree**.
   - Handles on `EditorPane` remain fully functional whether `GuidePane` is active or not.

2. **Strict Tree-Only Selection:**
   - Selection is driven strictly via the Scene Hierarchy tree view (`F-DSN-HIERARCHY-001-C-003`, `F-DSN-CANVAS-007-C-004`).
   - Clicking on empty or artwork canvas areas never steals or alters selection.

3. **Unified Projection Model: `CanvasSceneModel` & `CanvasElement`:**
   - All three panes share a single `CanvasSceneModel`.
   - All visual and geometry entities implement `CanvasElement`:
     - Flags: `is_visible_in_game_pane`, `is_visible_in_guide_pane`, `is_editable`.
     - Methods: `draw_game_pane(painter)`, `draw_guide_pane(painter)`, `draw_edit_pane(painter)`, `on_edit_mouse_...`.

4. **Composition over Inheritance for Drawables:**
   - `DrawableElement` composes two independent strategy protocols:
     - `drawing: Drawing` (`StaticDrawing`, `AnimatedDrawing`) for visual representation.
     - `movement: MovementGizmo` (`StationaryMovement`, `PatrolMovement`, `EllipseMovement`) for spatial behavior and trajectory guides.
   - New movement patterns integrate via `MovementGizmoRegistry` without modifying `DrawableElement` or canvas panes.

---

## II. Specification Alignment & Action Items

### 1. Specification Updates (`docs/product/specs/dsn/DSN-CANVAS.md`)
- Update `F-DSN-CANVAS-001-C-002` to reference the 3-pane architecture (`GamePane`, `GuidePane`, `EditorPane`) instead of the legacy 5-stacking global Z-indices.
- Ensure references point to [ADR-012](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md) and [scene_designer_canvas.md](../../../product/architecture/subsystems/scene_designer_canvas.md).

### 2. Implementation Roadmap
1. Define the core protocols (`CanvasPane`, `CanvasElement`, `Drawing`, `MovementGizmo`) in `src/pacdesigner/canvas/protocols.py`.
2. Implement `CanvasSceneModel` in `src/pacdesigner/canvas/scene_model.py`.
3. Implement `GamePane`, `GuidePane`, `EditorPane` in `src/pacdesigner/canvas/panes/`.
4. Implement `CanvasPaneManager` coordinating rendering and mouse dispatch in `src/pacdesigner/canvas/pane_manager.py`.
5. Implement concrete `CanvasElement` types (`BackgroundElement`, `ForegroundElement`, `WalkboxElement`, `HotspotElement`, `NavigationPointElement`, `DrawableElement`).
6. Wire `SceneCanvasView` to delegate painting and mouse handling to `CanvasPaneManager`.
