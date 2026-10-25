---
id: SPEC-SESSION-007
session_id: SPEC-SESSION-007
title: "Scene Designer Specification Refinement: GuidePane Neutral Reference Guides and Visual Trajectories"
type: specification
status: completed
description: "SpecSession detailing and refining GuidePane (Z=2) behavior, reference wireframes (walkboxes, hotspots, ground pivots, trajectories), tree visibility checkboxes, and guide visibility modes."
created_at: 2026-10-25
conversation_ids:
  - 63cec6f2-dc78-43f2-a9df-16b4aeb7dd3a
tags: [spec_session, designer, canvas, panes, guide_pane, walkbox, hotspot, gizmos, trajectories, visibility, tree_checkboxes]
---

# SPEC-SESSION-007: Scene Designer GuidePane Neutral Reference Guides & Trajectories

## Metadata
- **Session ID:** `SPEC-SESSION-007`
- **Status:** COMPLETED
- **Conversation ID:** `63cec6f2-dc78-43f2-a9df-16b4aeb7dd3a`
- **ADR Reference:** [ADR-012: Scene Designer Canvas 3-Pane Architecture](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
- **Subsystem Architecture Reference:** [Scene Designer Canvas Subsystem](../../../product/architecture/subsystems/scene_designer_canvas.md)
- **Migration Backlog Reference:** [Phase 3: GuidePane — Neutral Reference Wireframes & Trajectories](../../backlogs/canvas_3_pane_migration_backlog.md#phase-3-guidepane--neutral-reference-wireframes--trajectories)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-007`, new `F-DSN-CANVAS-009`)
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-003`)
- **Source Notes & Feedback:**
  - [notes.txt](../../../notes.txt#L8-L15) (Scene Tree checkboxes/toggles for GamePane and GuidePane; drawing movement visibility in inspector/guides).

---

## I. Context & Goal

Following [SPEC-SESSION-005](../archive/SPEC-SESSION-005-autonomous-3-pane-canvas-architecture.md), [SPEC-SESSION-006](../archive/SPEC-SESSION-006-designer-canvas-gamepane-refinement.md), and the implementation of GamePane ([TASK-205](../../tasks/archive/TASK-205-gamepane-passive-game-world-presentation-and-depth-sorting.md), [TASK-206](../../tasks/archive/TASK-206-gamepane-presentation-and-entity-projection-bugfix.md)), the passive game world layer (Z=1) is completed.

The goal of this specification session is to define **Phase 3: GuidePane (Z=2)** in comprehensive detail:
1. **Neutral Reference Wireframes & Guides:**
   - Walkbox boundary polygons (muted styling, non-interactive).
   - Hotspot outlines, interaction trigger areas, and walk-to target pins.
   - Drawing ground pivots ("Nullpunkt" crosshair) and stationary collision obstacle footprints.
   - Movement trajectories (patrol paths with numbered waypoint markers, orbital ellipse rings with center and altitude stems).
   - Player start and scene entrance markers.
2. **0% Interactivity Guarantee:**
   - Pure visual overlay; all mouse events return `False` and never intercept clicks.
3. **Multi-Level Visibility Control:**
   - Global toolbar / menu toggle ("Show Guides") activating/deactivating `GuidePane`.
   - Granular hierarchy tree visibility controls: independent checkboxes/toggles for GamePane vs GuidePane per entity / layer as noted in `notes.txt`.
4. **Drawing Movement Visibility in Inspector & Guides:**
   - Clean alignment with entity inspector forms and movement gizmos.

---

## II. Aligned Architectural Decisions & Rules

### 1. Visibility Scoping: Global "Show Guide Lines" Toggle Only
- **Decision:** As agreed, this specification focuses strictly on the global **"Show Guide Lines"** toggle button (Toolbar / Menu).
- When the global toggle is **active (ON)**:
  - `GuidePane.is_active` is `True`.
  - Neutral reference lines, walkbox outlines, hotspot boundaries, obstacle footprints, trajectory guides, ground pivots, and navigation pins are rendered for all scene elements.
- When the global toggle is **inactive (OFF)**:
  - `GuidePane.is_active` is `False`.
  - `GuidePane.draw()` immediately returns without rendering anything.
- **Tree Integration Deferral:**
  - Granular per-entity visibility toggle buttons/checkboxes in the Scene Tree Hierarchy are explicitly deferred to a subsequent specification session and task. They are out of scope for this spec.

### 2. GuidePane Interactivity Contract (0% Interactivity)
- `GuidePane` is a strictly passive rendering plane ($Z = 2$).
- All mouse event handlers (`on_mouse_press`, `on_mouse_move`, `on_mouse_release`) unconditionally return `False`.
- `GuidePane` never intercepts mouse clicks, never alters tree selection, and never competes with `EditorPane` or viewport navigation.

### 3. Independence from EditorPane
- Toggling `GuidePane` OFF does **not** hide or disable interactive manipulation handles for the currently selected entity on `EditorPane` ($Z = 3$).
- The selected entity's active handles (e.g. walkbox vertices, hotspot points, patrol waypoints) remain fully visible and draggable on `EditorPane` even when global reference guides are switched off.

### 4. Element-by-Element Guide Visual Rules
- **Text Labels:** Strictly **omitted** across all GuidePane elements to maintain a clean, uncluttered visual overlay (interactive/hover details belong to future hover/inspectors).
- **Background & Foreground:** Zero guide lines rendered.
- **Walkboxes & Hotspots:**
  - Distinct color-coded polygons:
    - **Walkboxes:** Muted green/cyan dashed polygon outlines with translucent fill.
    - **Exits (Scene Transitions):** Distinct color (e.g. muted magenta/purple) polygon outline.
    - **Regular Hotspots (Interactable objects):** Muted orange/amber dashed polygon outline.
- **Player Preview:** Ground anchor point crosshair $(x, y)$.
- **Drawings (Scenery & Characters):**
  - **Static Stationary (`blocks_movement = False`):** Ground anchor point crosshair $(x, \text{ground\_y})$ only.
  - **Static Stationary with Obstacle (`blocks_movement = True`):** Ground anchor point crosshair + hatched obstacle collision footprint.
  - **Animated Stationary:** Ground anchor point crosshair + neutral bounding frame rectangle (clearly demarcating animation dimensions at rest).
  - **Drawings with Movement:**
    - Always render ground anchor point crosshair at spawn/initial origin.
    - **Patrol Movement:** Path line connecting non-interactive waypoint station markers.
    - **Ellipse Movement:** Ground orbital ring guide ellipse.
- **Navigation Markers:** Scene entrance direction pins and player start position crosshair.

---

## III. Discussion & Review Log
- **2026-10-25 (Decision 1):** User clarified that in this initial step, only the global "Show Guide Lines" toggle button is utilized. When active, reference lines are drawn for all elements. Granular per-item tree toggle checkboxes are deferred to a later spec.
- **2026-10-25 (Decision 2):** Element-by-element visual guide breakdown confirmed:
  - No text labels on GuidePane.
  - Background/Foreground: no guide lines.
  - Distinct polygon colors for walkboxes, exit hotspots, and regular interaction hotspots.
  - Player: ground anchor point crosshair.
  - Static stationary drawings: ground anchor point (+ hatched obstacle footprint if `blocks_movement = True`).
  - Animated stationary drawings: ground anchor point + neutral bounding frame rectangle matching scaled idle frame.
  - Moving drawings: ground anchor point + non-interactive trajectory (patrol line with waypoints or orbital ellipse ring).
  - Entrance / spawn pins included.
- **2026-10-25 (Decision 3 - Grilling Session Alignment):**
  - **Walk-To Position:** Hotspot `walk_to` points render a small neutral pin connected by a thin dashed line to the hotspot polygon.
  - **Animated Bounding Frame Alignment:** The bounding frame matches the exact scaled idle frame footprint with its baseline aligned to `ground_y`.
  - **Patrol Waypoints:** Waypoints are represented on GuidePane as small neutral circular ghost rings without text numbers (numbers appear only on EditorPane when selected).
  - **Architecture Projection:** Walkbox, Hotspot, and Navigation elements implement `CanvasElement` and are projected into `CanvasSceneModel` via `ProjectionBuilder`.



