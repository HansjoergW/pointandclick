---
id: ARC-ADR-012-SCENE-DESIGNER-CANVAS-3-PANE-ARCHITECTURE
title: "ADR-012: Scene Designer Canvas 3-Pane Architecture with Strategy-Driven CanvasElements"
type: architecture
status: approved
description: Architectural Decision Record establishing the autonomous 3-pane canvas layer model (GamePane, GuidePane, EditorPane) and strategy-composed CanvasElements, eliminating monolithic QGraphicsItem coupling and global Z-index conflicts.
date: 2026-10-23
tags: [adr, architecture, designer, canvas, graphics_scene, layers, gizmos, protocols, pacdesigner]
---

# ADR-012: Scene Designer Canvas 3-Pane Architecture with Strategy-Driven CanvasElements

## Context & Problem Statement

In `pacdesigner`, editing scene geometry (walkboxes, hotspots, drawing anchors, and trajectories) previously suffered from event-interception and visibility coupling:
1. **Ad-hoc Mouse Event Collisions:** Drawings (e.g. background lanterns or characters) could steal mouse clicks, while clicking on walkbox polygons or vertices failed or was ignored.
2. **Coupled Visibility and Editability:** Walkbox vertex manipulation only worked when global "Guide Lines" were toggled on. Turning guides off disabled vertex dragging even for selected items.
3. **Global Z-Index Stacking Fragility:** Hardcoded global Z values (`Z=0` to `Z=3000`) caused items across disparate classes to compete for rendering order and hit-testing priority.
4. **Monolithic Canvas Items:** Scene entities mixed passive artwork rendering, neutral geometry lines, and draggable vertex handles inside monolithic `QGraphicsItem` subclasses.

---

## Decision Drivers

- **Zero Event-Handling Conflicts:** Passive background artwork and neutral reference guides must never intercept or steal mouse events from interactive editing handles.
- **Independence of Guides and Editing:** Toggling global reference guides on or off must not break or disable interactive manipulation of the currently selected entity.
- **Strict Single-Entity Edit Focus:** Direct manipulation handles must appear exclusively for the single entity currently selected via the Scene Hierarchy tree.
- **Autonomous Layer Isolation:** Eliminate cross-cutting global Z-index values in favor of a clean, sequential back-to-front rendering pipeline.
- **Extensibility for Movement Patterns:** Support extensible trajectories (patrol, ellipse, new procedural paths) via clean composition without mutating base drawable elements.

---

## Decision Outcome

We adopt the **3-Pane Layer Architecture** coordinated by a `CanvasPaneManager`, sharing an underlying **`CanvasSceneModel`** populated with strategy-composed **`CanvasElement`** implementations.

```
Top (Z = 3):     [EditorPane]        -> Hit-Testing & Interactive Gizmos (ONLY selected entity)
Mid (Z = 2):     [GuidePane]         -> Neutral Reference Lines / Guides (All visible entities)
Bottom (Z = 1):  [GamePane]          -> Passive Game World (Background, Drawables, Foreground)
```

### 1. The Autonomous 3-Pane Triad
Every pane implements the `CanvasPane` protocol (`is_active`, `set_active()`, `draw(painter)`, `on_mouse_...`):
1. **`GamePane` (Passive Game World):**
   - Renders background art, depth-sorted drawables, and foreground overlay.
   - Foreground is **disabled by default** on scene load.
   - **0% Interactive:** All mouse handlers immediately return `False`.
2. **`GuidePane` (Neutral Reference Guides):**
   - Renders neutral, muted reference wireframes (walkboxes, hotspot outlines, obstacle footprints, trajectory lines).
   - Toggled globally via the toolbar "Show Guides" button.
   - **100% Passive Overlay:** All mouse handlers immediately return `False`.
3. **`EditorPane` (Selection-Exclusive Interactive Workspace):**
   - Renders draggable vertex handles, pivot crosshairs, and waypoint handles **exclusively for the single entity selected in the tree**.
   - Fully active regardless of whether `GuidePane` is active.
   - **Exclusive Mouse Event Processing:** Intercepts clicks and drags on active handles; drops unhandled clicks to viewport pan.

### 2. Strategy-Composed `CanvasElement`
All entities implement `CanvasElement`:
- Flags: `is_visible_in_game_pane`, `is_visible_in_guide_pane`, `is_editable`.
- Methods: `draw_game_pane(painter)`, `draw_guide_pane(painter)`, `draw_edit_pane(painter)`, `on_edit_mouse_...`.
- **`DrawableElement` Composition:**
  - Composes `drawing: Drawing` (`StaticDrawing`, `AnimatedDrawing`) for visual representation.
  - Composes `movement: MovementGizmo` (`StationaryMovement`, `PatrolMovement`, `EllipseMovement`) for spatial behavior and trajectory guides.

---

## Consequences

### Positive
- **Guaranteed Click Determinism:** Passive artwork and reference guides can never steal clicks or interfere with vertex dragging.
- **Open-Closed Extensibility:** New movement trajectory patterns integrate via `MovementGizmoRegistry` without modifying `DrawableElement` or canvas panes.
- **Independent Toggles:** Designers can hide visual clutter (turn off guides) while continuing to edit the selected entity's vertices.
- **High Testability:** Panes and elements can be unit-tested in isolation using mock painters without complex Qt window setups.

### Negative / Trade-offs
- Requires refactoring existing `QGraphicsItem` subclasses (`WalkboxItem`, `HotspotItem`, `DrawableItem`) to implement the `CanvasElement` / `CanvasPane` contract.
- Tree-only selection requires users to pick items in the tree rather than clicking directly on canvas artwork (a deliberate UX decision to ensure reliability in crowded scenes).
