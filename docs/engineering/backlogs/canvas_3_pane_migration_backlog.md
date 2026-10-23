---
id: BKL-CANVAS-3-PANE
title: "Autonomous 3-Pane Canvas Architecture & Subsystem Migration Backlog"
type: general
status: active
description: "Phased engineering backlog to implement the autonomous 3-pane canvas architecture (GamePane, GuidePane, EditorPane) in a new package, incrementally migrating from the legacy canvas subsystem."
created_at: 2026-10-23
tags: [backlog, designer, canvas, panes, migration, adr-012, pacdesigner]
---

# Backlog: Autonomous 3-Pane Canvas Architecture & Subsystem Migration

This backlog coordinates the phased implementation and migration of the Scene Designer Canvas subsystem to the **Autonomous 3-Pane Architecture** defined in [ADR-012](../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md), [DSN-CANVAS](../../product/specs/dsn/DSN-CANVAS.md), and [scene_designer_canvas.md](../../product/architecture/subsystems/scene_designer_canvas.md).

---

## 1. Migration Strategy: Parallel Package (Strangler Fig Pattern)

To avoid regressions and broken test suites during the multi-phase overhaul:
1. **New Package:** All new architecture components are developed under `src/pacdesigner/canvaspane/`.
2. **Preserve Legacy:** The existing `src/pacdesigner/canvas/` remains in place and active until the new subsystem is fully tested and integrated.
3. **Dedicated New Tests:** New unit, functional, and headless painter tests live under `tests/functional/pacdesigner/canvaspane/`.
4. **Opportunistic Reuse:** Coordinate math, vertex snapping, and hit-testing algorithms from `src/pacdesigner/canvas/` are reused and refactored into the new package.
5. **Legacy Test Isolation & Spec-Drift Tolerance:** Existing tests in `tests/functional/unit/pacdesigner/canvas/` remain isolated or marked with `@pytest.mark.skip` if conflicting with newly drafted 3-pane specifications. Spec-drift warnings from `check_spec_drift.py` for legacy canvas modules are tolerated during migration Phases 1–4.
6. **Switchover & Cleanup:** Once Phase 4 passes all acceptance criteria and E2E tests, the main window switches to the new canvas, and `src/pacdesigner/canvas/` plus deprecated legacy tests are cleanly removed.

---

## 2. Core Concepts & Representation Decisions

| Concept | GamePane (Player View) | GuidePane (Reference View) | EditorPane (Active Selection Only) |
| :--- | :--- | :--- | :--- |
| **Interactivity** | **0%** (Mouse events return `False`) | **0%** (Mouse events return `False`) | **100%** (Exclusive handle manipulation) |
| **Visibility Scope** | All game drawables + backgrounds | All visible scene entities | **Strictly the single selected entity** |
| **Walkbox / Hotspot** | Not rendered | Muted dashed polygon outlines | Active polygon with draggable vertex handles |
| **Moving Objects** | Rendered strictly at start/origin | Trajectory line (patrol spline/ellipse) + station markers | Draggable waypoints / ellipse control handles |
| **Animated Sprites** | Frame 0 (or Inspector preview override) | Bounding box / anchor crosshair | Anchor / pivot direct manipulation crosshair |
| **Foreground Layer** | Rendered only if enabled (**Default: OFF**) | Not applicable | Not applicable |

---

## 3. Phased Implementation Epics

### Phase 1: Foundation, Core Protocols & Pane Manager Skeleton
- **Target Package:** `src/pacdesigner/canvaspane/`
- **Goal:** Establish the pure architecture contracts, pane pipeline, and test harness before implementing concrete visuals.
- **Tasks & Work Items:**
  - **Task 1.1: Core Protocols & Interfaces**
    - Define `CanvasPane` protocol (`is_active`, `set_active()`, `draw(painter)`, `on_mouse_...`).
    - Define `CanvasElement` protocol (`draw_game_pane()`, `draw_guide_pane()`, `draw_edit_pane()`, `on_edit_mouse_...`).
    - Define `MovementGizmo` protocol (`draw_trajectory_guide()`, `draw_edit_handles()`, `hit_test()`).
  - **Task 1.2: CanvasSceneModel**
    - State container tracking all registered `CanvasElement` instances, layer order, and active `selected_entity_id`.
    - Provide signals/callbacks for scene invalidation (`scene_changed`, `selection_changed`).
  - **Task 1.3: CanvasPaneManager**
    - Coordinates back-to-front rendering pipeline: `GamePane` (Z=1) $\to$ `GuidePane` (Z=2) $\to$ `EditorPane` (Z=3).
    - Routes input events from top to bottom (`EditorPane` $\to$ `GuidePane` $\to$ `GamePane`), short-circuiting on `True`.
  - **Task 1.4: Base Pane Implementations & Viewport Adapter**
    - Stub implementations: `GamePane`, `GuidePane`, `EditorPane`.
    - Qt adapter / widget wrapper (`CanvasPaneView`) integrating `CanvasPaneManager` with `QPainter`.
  - **Task 1.5: Headless Test Suite & Fixtures**
    - Mock painter fixtures and unit tests validating Z-order dispatch and event absorption.

---

### Phase 2: GamePane — Passive Game World Presentation
- **Goal:** Render a 100% passive, accurate game-world preview matching in-game visuals.
- **Tasks & Work Items:**
  - **Task 2.1: Background & Foreground Management**
    - Load and render scene background bitmap with aspect ratio and scene dimensions.
    - Implement foreground layer overlay with default-off state and toggle mechanism.
  - **Task 2.2: Static Drawables & Depth Sorting**
    - Implement `StaticDrawing` element rendering at origin/anchor.
    - Implement Y-coordinate depth sorting for all drawables.
  - **Task 2.3: Animated Drawables & Frame Selection**
    - Load sprite manifests and render animated keyframes.
    - Default frame display (Frame 0 / initial idle).
    - Support preview frame override from `CanvasSceneModel` / Inspector.
  - **Task 2.4: Moving Objects Representation**
    - Render moving drawables (patrol, ellipse) strictly at initial position ($t=0$).
    - Zero event absorption (all clicks pass through).

---

### Phase 3: GuidePane — Neutral Reference Wireframes & Trajectories
- **Goal:** Display global structural wireframes, spatial boundaries, and motion trajectories for all scene entities without mouse interference.
- **Tasks & Work Items:**
  - **Task 3.1: Walkbox & Hotspot Geometry Guides**
    - Render muted, dashed wireframe outlines for all walkbox polygons.
    - Render hotspot interaction triggers, boundary polygons, and character walk-to points.
  - **Task 3.2: Spatial Anchors & Orientation Guides**
    - Render origin crosshairs and baseline foot-points for drawables and characters.
    - Render directional facing arrows where applicable.
  - **Task 3.3: Trajectory Guides (Movement Strategies)**
    - Implement `PatrolMovement` guide rendering: dashed path lines, numbered waypoint ghost markers.
    - Implement `EllipseMovement` guide rendering: elliptical orbital path, axis center, apex points.
  - **Task 3.4: Global Guide Visibility Control**
    - Connect global toolbar toggle "Show Guides" to `GuidePane.set_active()`.
    - Ensure disabling guides hides reference lines cleanly without altering game visuals.

---

### Phase 4: EditorPane — Selection-Exclusive Direct Manipulation
- **Goal:** Deterministic, click-stealing-free interactive manipulation handles strictly for the single selected entity.
- **Tasks & Work Items:**
  - **Task 4.1: Selection Binding & Focus Isolation**
    - Bind `EditorPane` directly to `CanvasSceneModel.selected_entity_id`.
    - If no entity is selected, render nothing and drop all mouse events to viewport pan.
  - **Task 4.2: Walkbox Direct Manipulation**
    - Render solid, high-contrast draggable vertex handles for the active walkbox.
    - Implement vertex hit-testing, dragging, edge insertion, and vertex deletion.
    - Dispatch changes via `CommandHistory` for full Undo/Redo support.
  - **Task 4.3: Hotspot Direct Manipulation**
    - Render vertex handles for polygon hotspots and walk-to point handle.
    - Implement drag gestures with snapping to walkbox edges.
  - **Task 4.4: Trajectory & Gizmo Direct Manipulation**
    - Interactive waypoint addition/removal and dragging for `PatrolMovement`.
    - Interactive radius/axis handle dragging for `EllipseMovement`.
  - **Task 4.5: Pivot & Anchor Manipulation**
    - Interactive anchor crosshair dragging for sprite placement and alignment.

---

### Phase 5: Integration, Switchover & Deprecation
- **Goal:** Wire the new 3-pane canvas into the main designer window, run quality gates, and deprecate old code.
- **Tasks & Work Items:**
  - **Task 5.1: SceneEditorView Integration**
    - Replace `SceneGraphicsScene` with `CanvasPaneView` in `SceneEditorView`.
    - Wire Scene Hierarchy tree selection signals directly to `CanvasSceneModel`.
    - Wire Inspector property updates to `CanvasSceneModel`.
  - **Task 5.2: End-to-End & Regression Verification**
    - Execute Designer E2E test suite (`tests/functional/e2e/pacdesigner/`).
    - Verify complete absence of mouse-click collisions and guide-visibility coupling.
  - **Task 5.3: Legacy Cleanup & Deprecation**
    - Remove legacy `src/pacdesigner/canvas/`.
    - Update architecture documents and module maps.
