---
id: SPEC-SESSION-012
session_id: SPEC-SESSION-012
title: "Scene Designer Specification Refinement: Canvas EditorPane Direct Manipulation & Legacy Canvas Deprecation"
type: specification
status: completed
description: "SpecSession detailing and refining EditorPane (Z=3) interactive direct manipulation handles, vertex hit-testing, dragging, geometry editing, command dispatch with undo/redo, and legacy canvas deprecation."
created_at: 2026-11-04
conversation_ids:
  - 51d59c53-1bef-4a05-8507-5e78e7f5491b
tags: [spec_session, designer, canvas, panes, editor_pane, walkbox, hotspot, gizmos, direct_manipulation, undo_redo, deprecation]
---

# SPEC-SESSION-012: Scene Designer Canvas EditorPane Direct Manipulation & Legacy Canvas Deprecation

## Metadata
- **Session ID:** `SPEC-SESSION-012`
- **Status:** COMPLETED
- **Conversation ID:** `51d59c53-1bef-4a05-8507-5e78e7f5491b`
- **ADR Reference:** [ADR-012: Scene Designer Canvas 3-Pane Architecture](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
- **Subsystem Architecture Reference:** [Scene Designer Canvas Subsystem](../../../product/architecture/subsystems/scene_designer_canvas.md)
- **Migration Backlog Reference:** [Phase 4: EditorPane & Phase 5: Switchover](../../backlogs/canvas_3_pane_migration_backlog.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-007`, new `F-DSN-CANVAS-010`)
  - [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)

---

## I. Context & Goal

Following [SPEC-SESSION-005](../archive/SPEC-SESSION-005-autonomous-3-pane-canvas-architecture.md), [SPEC-SESSION-006](../archive/SPEC-SESSION-006-designer-canvas-gamepane-refinement.md) (GamePane), and [SPEC-SESSION-007](../archive/SPEC-SESSION-007-designer-canvas-guidepane-refinement.md) (GuidePane), the passive game world layer ($Z=1$) and the neutral reference guides layer ($Z=2$) have been fully specified and implemented.

The current goal of this specification session is to specify **EditorPane ($Z=3$)** and the subsequent switchover/deprecation of the legacy canvas package (`src/pacdesigner/canvas/`):
1. **Selection-Exclusive Interactive Workspace ($Z=3$):**
   - Active only for the single entity currently selected via the Scene Hierarchy tree (or none if unselected).
   - Solid, high-contrast, draggable manipulation handles (vertices, walk-to target pins, pivots/ground anchors, waypoint gizmos).
2. **Deterministic Hit-Testing & Event Routing:**
   - 100% mouse event capture on handles with clear priority over viewport navigation.
   - Fallthrough of non-handle clicks to viewport panning/zooming without accidental entity deselection.
3. **Geometry & Trajectory Direct Manipulation:**
   - Walkbox polygon editing: vertex moving, edge splitting (insert vertex), vertex deletion.
   - Hotspot polygon editing & walk-to target pin repositioning with alignment/snapping.
   - Scenery Drawing & Character placement: origin/ground pivot manipulation.
   - Trajectory manipulation: patrol waypoints and orbital ellipse controls.
4. **Command Pattern & Atomic Undo/Redo:**
   - Integration with Qt `QUndoStack` / `CommandHistory` for all direct canvas drag and edit gestures.
5. **Full Legacy Switchover & Removal:**
   - Replacing `SceneGraphicsScene` with `CanvasPaneView` in `SceneEditorView`.
   - Complete removal of deprecated `src/pacdesigner/canvas/` package and its obsolete tests.

---

## II. Working Log & Aligned Decisions

### 1. Toolbar Cleanup & Scene Tree Creation Context
- **Remove "Add Vertex" from Toolbar:** Vertex insertion and deletion are now cleanly centralized inside the Inspector's `CoordinateListWidget`. The toolbar button is removed to eliminate tool mode state pollution and UI clutter.
- **Remove "Create Hotspot" from Toolbar:** Replaced with a contextual right-click menu action on the "Scenery Hotspots" category node in the Scene Hierarchy tree. Activating this action creates a new default hotspot and immediately selects it for editing.
- **Updated Specifications:** `DSN-SHELL.md` (`F-DSN-SHELL-003-C-005`), `DSN-HIERARCHY.md` (`F-DSN-HIERARCHY-001-C-010`, `F-DSN-HIERARCHY-001-C-011`).

### 2. Geometry & Vertex Editing on EditorPane (Walkboxes & Hotspots)
- **High-Contrast Polygon & Handles:** When a walkbox or hotspot entity is selected in the hierarchy tree, its polygon outline and all vertices are rendered on `EditorPane` ($Z=3$) with high-contrast, visually prominent vertex handles.
- **Selection & Multi-Selection:**
  - Clicking a handle selects it exclusively.
  - Holding `Shift` while clicking handles adds or removes them additively from the selection.
- **Drag & Drop Manipulation:**
  - Dragging any selected handle translates all currently selected vertices synchronously in scene space by the mouse delta.
  - Drop location commits coordinates to the underlying model, immediately updates the Inspector and active panes (`GuidePane`, `GamePane`), and pushes a single atomic `QUndoCommand` recording `(old_vertices, new_vertices)`. Intermediate drag motion frames are not recorded in the undo stack.
- **Keyboard Nudging:**
  - Selected vertex handles can be nudged with arrow keys by **1 pixel** in scene resolution per keystroke.
  - Holding `Shift + Arrow Key` nudges selected vertices by **5 pixels** per keystroke.
  - Each nudge immediately updates all panes and the Inspector, with atomic undo per step.
- **Point Addition & Deletion:**
  - Addition and deletion of vertices are managed strictly in the Inspector (`CoordinateListWidget`).
  - Canvas updates immediately reflect any point added, edited, or deleted in the Inspector without requiring tree reselection.
### 3. Drawables & Patrol Waypoint Manipulation on EditorPane
- **Scaling Exclusively via Inspector:** Direct on-canvas bounding box scaling handles are deliberately omitted to preserve uncluttered pixel-art viewing. Scaling is configured exclusively via numeric properties in the Inspector (e.g. scale factor, bounds).
- **Stationary Drawables:**
  - When selected, `EditorPane` renders solely its **ground anchor crosshair ("Nullpunkt")** as an interactive manipulation handle.
  - Dragging the anchor crosshair repositioning the entity.
  - Arrow keys (1 px) and `Shift + Arrow keys` (5 px) nudge the anchor position with atomic undo per stroke.
- **Drawables with Patrol Movement:**
  - When selected, `EditorPane` renders the trajectory path line and distinct **interactive waypoint handles**.
  - Single-click selects a waypoint handle; `Shift + Click` allows multi-selection.
  - Dragging selected waypoints moves all selected waypoints synchronously by the mouse delta.
  - Nudging with arrow keys (1 px) and `Shift + Arrow keys` (5 px) works identically to polygon vertices.
  - Adding and deleting waypoints is managed strictly through the Inspector waypoint list widget.
  - Drop commits an atomic `QUndoCommand` and synchronizes all active canvas panes.
- **Updated Specifications:** `DSN-CANVAS.md` (`F-DSN-CANVAS-011`, constraints `C-001` through `C-010`).

### 4. Ellipse Trajectory Manipulation on EditorPane
- **Ground Anchor Point (Center on Ground):**
  - Represents the ground baseline position $(x, y)$.
  - Movable in 2D space (drag & drop or arrow keys / Shift+arrow keys).
  - Translates the entire flight ellipse system (altitude offset and orbital ring) synchronously.
- **Vertical Altitude Offset Handle (Flight Center):**
  - Rendered along the vertical stem line above the ground anchor **strictly when `y_offset != 0`** to prevent handle overlap/ambiguity.
  - Constrained strictly to vertical (1D) dragging and nudging; horizontal adjustment is locked.
  - Adjusts altitude (`y_offset`) without altering the ground baseline $(x, y)$.
- **Semi-Axis Radius Handles (Width & Height):**
  - **Horizontal Radius Handle ($R_x$):** Positioned at the right apex of the ellipse $(x + R_x, \text{flight\_y})$. Constrained to horizontal dragging/nudging (left/right).
  - **Vertical Radius Handle ($R_y$):** Positioned at the bottom/front apex of the ellipse $(x, \text{flight\_y} - R_y)$. Constrained to vertical dragging/nudging (up/down).
  - Symmetrical scaling of orbital radii around the flight center.
- **Undo Boundary & Synchronization:**
  - Mouse release (drop) or arrow keystrokes push atomic `QUndoCommand`s.
  - Immediate bidirectional synchronization with Inspector fields and `GuidePane` reference geometry.
- **Updated Specifications:** `DSN-CANVAS.md` (`F-DSN-CANVAS-012`, constraints `C-001` through `C-008`).

### 5. Hotspot Walk-To Pin Direct Manipulation on EditorPane
- **Distinct Visual Styling:**
  - Rendered with distinct color and shape (e.g. amber/gold target pin vs. teal polygon vertices).
  - Connected to the hotspot polygon with a thin dashed reference line.
- **Unified Multi-Selection Model:**
  - Clicking the walk-to pin selects it exclusively.
  - `Shift+Click` allows additive multi-selection of the walk-to pin together with one, multiple, or all polygon vertices.
  - Selecting all vertices plus the walk-to pin enables moving the entire hotspot entity (shape + walk-to target) synchronously across the room.
- **Drag & Keyboard Nudging:**
  - Dragging translates all selected handles by the mouse delta.
  - Arrow keys (1 px) and `Shift+Arrow keys` (5 px) nudge all selected handles.
  - Dropping or nudging pushes an atomic `QUndoCommand`.
  - Immediate synchronization with Inspector `walk_to_x`, `walk_to_y` and `GuidePane`.
- **Updated Specifications:** `DSN-CANVAS.md` (`F-DSN-CANVAS-013`, constraints `C-001` through `C-007`).

### 6. Player Spawn & Scene Entrances Manipulation and Inspector Forms
- **Player Spawn Anchor:**
  - When the Player node is selected in the hierarchy tree, `EditorPane` renders solely the **player spawn ground anchor crosshair** as an interactive manipulation handle.
  - Can be repositioned via Drag & Drop or arrow keys (1 px / 5 px with Shift).
  - Pushes an atomic `QUndoCommand` and synchronizes Inspector `start_x`, `start_y` and `GamePane` player sprite location.
- **Dedicated Individual Entrance Inspector:**
  - Selecting an individual entrance child node in the Scene Hierarchy tree mounts a dedicated **individual entrance inspector form** (editing `name/identifier`, `x`, `y`, and `direction` dropdown).
- **Entrance Target Pin Manipulation on EditorPane:**
  - When an individual entrance node is selected, `EditorPane` renders its target entrance pin as an interactive manipulation handle.
  - Dragging the pin or nudging via arrow keys updates coordinates, pushing an atomic `QUndoCommand`.
  - Immediate synchronization with Inspector fields and `GuidePane`.
- **Updated Specifications:** `DSN-CANVAS.md` (`F-DSN-CANVAS-014`, constraints `C-001` through `C-005`), `DSN-INSPECTOR.md` (`F-DSN-INSPECTOR-009`, constraint `C-003`).

