---
id: SPEC-SESSION-006
session_id: SPEC-SESSION-006
title: "Scene Designer Specification Refinement: GamePane Passive Game World Presentation"
type: specification
status: completed
description: "SpecSession refining the behavior, layer sorting, foreground/background lifecycle, asset loading, animated sprites preview, and moving objects in GamePane."
created_at: 2026-10-23
conversation_ids:
  - e54ce1ed-e877-4e9d-8f9f-7bfccd97eac1
tags: [spec_session, designer, canvas, panes, game_pane, foreground, background, drawables, depth_sorting]
---

# SPEC-SESSION-006: Scene Designer GamePane Passive Game World Presentation

## Metadata
- **Session ID:** `SPEC-SESSION-006`
- **Status:** COMPLETED
- **Conversation ID:** `e54ce1ed-e877-4e9d-8f9f-7bfccd97eac1`
- **ADR Reference:** [ADR-012: Scene Designer Canvas 3-Pane Architecture](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
- **Subsystem Architecture Reference:** [Scene Designer Canvas Subsystem](../../../product/architecture/subsystems/scene_designer_canvas.md)
- **Migration Backlog Reference:** [Phase 2: GamePane — Passive Game World Presentation](../../backlogs/canvas_3_pane_migration_backlog.md#phase-2-gamepane--passive-game-world-presentation)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
- **Source Notes & Feedback:**
  - [notes.txt](../../../notes.txt#L9-L10) (Foreground default disabled; easy toggling for user visibility).

---

## I. Context & Goal

Following [SPEC-SESSION-005](../archive/SPEC-SESSION-005-autonomous-3-pane-canvas-architecture.md) and [TASK-204](../../tasks/archive/TASK-204-canvas-3-pane-architecture-core-protocols-and-base-panes.md), the core protocols (`CanvasPane`, `CanvasElement`, `MovementGizmo`), `CanvasSceneModel`, `CanvasPaneManager`, and the base stub `GamePane` were established under `src/pacdesigner/canvaspane/`.

The objective of this specification session is to refine **GamePane** in full detail before implementing Phase 2 of [BKL-CANVAS-3-PANE](../../backlogs/canvas_3_pane_migration_backlog.md).

---

## II. Aligned Architectural Decisions & Rules

### 1. GamePane Layer Order & Rendering Pipeline
- **Back-to-Front Sub-Layer Execution:**
  $$\text{Sub-Layer Pipeline:} \quad \text{BackgroundElement} \longrightarrow \text{Depth-Sorted DrawableElements} \longrightarrow \text{ForegroundElement (if active)}$$
- **Background Layer (`BackgroundElement`):**
  - Always rendered at base $(0, 0)$.
  - Provides scene bounds ($W \times H$).
  - If image asset is missing/unresolvable, renders a neutral hatched placeholder with dimension markers rather than crashing.
- **Drawables Depth Sorting:**
  - `CanvasElement` self-contained drawing: each drawable element holds a `Drawing` strategy (`StaticDrawing`, `AnimatedDrawing`) and paints itself in `draw_game_pane(painter: QPainter)`.
  - Prior to rendering, `CanvasSceneModel` or `GamePane` sorts all visible drawables by **`ground_y` descending** (in inverted Qt canvas space, greater Y means lower on screen, i.e. closer to camera foreground), with stable secondary tie-breaker `z_index` / insertion order.
- **Foreground Layer (`ForegroundElement`):**
  - Positioned at $(0, 0)$ overlaying background and drawables.
  - **Strict Default:** `is_visible_in_game_pane = False` on scene loading.
  - Can be toggled on/off independently via toolbar action and scene hierarchy tree.

### 2. Animated Sprites Presentation
- **Default State:** Renders **Frame 0 (initial idle keyframe)** statically at rest.
- Manifest lookup resolves spritesheet texture and cuts out Frame 0 rectangle.
- Future preview playback can override the active frame index via `CanvasSceneModel` without mutating scene persistent data.

### 3. Moving Objects Representation
- **Positioning:** Rendered strictly at their initial spawn point ($t = 0$ / first waypoint / orbit center).
- **Passive Presentation:** Zero motion in default authoring mode.
- **No Gizmos or Guides:** Motion paths, waypoint pins, orbit ellipses, and collision boxes are strictly forbidden on `GamePane` (they belong to `GuidePane` and `EditorPane`).

### 4. Player Character Representation
- **Visual Presentation:** The player character sprite is rendered on `GamePane` at the active spawn position to enable immediate visual feedback on proportion, framing, and perspective scale.
- **Perspective Scaling:** Dynamic perspective scaling from scene data (`player.perspective_scaling`) is evaluated against the spawn Y coordinate and applied to the player pixmap.
- **Active Spawn Selection:**
  - By default, positions at `player.start_point`.
  - When a specific entrance is selected in the hierarchy tree or inspector, the player preview relocates to that entrance coordinate.
- **Zero Gizmos on GamePane:** The player character on `GamePane` is purely a passive sprite. Interactive spawn point crosshairs and entrance navigation points are hosted on `GuidePane` (neutral markers) and `EditorPane` (interactive manipulation handles).

### 5. Scaling and Perspective Scaling Policy (Universal for All Scene Entities)
- **Universal Scale Application:** Any scene entity rendered on `GamePane` (scenery drawables, animated NPC sprites, objects, and the player character) must respect both:
  1. **Base Scale (`scale`):** Static scaling multiplier defined on the drawing or entity (default: `1.0`).
  2. **Perspective Scaling (`perspective_scaling`):**
     - If defined on the entity (e.g. `MovingEntity.perspective_scaling`) or inherited from scene player configuration (`player.perspective_scaling`), the effective scale is interpolated based on the object's ground Y coordinate:
       $$\text{Scale}(y) = \text{scale}_{\text{near}} + \frac{y - y_{\text{near}}}{y_{\text{far}} - y_{\text{near}}} \times (\text{scale}_{\text{far}} - \text{scale}_{\text{near}})$$
       clamped between $y_{\text{near}}$ and $y_{\text{far}}$.
     - The effective scale multiplier is multiplied by the base scale: $\text{FinalScale} = \text{base\_scale} \times \text{perspective\_factor}$.
- **Consistency with Runtime Engine:** The rendering on `GamePane` must match the exact scale interpolation used by the runtime engine (`pacframework.core.scene`) so that visual framing and relative proportions in the editor are 100% faithful to the in-game experience.

### 6. Explicit Exclusion of Logic, Geometry, and Navigation Outlines
- **Strict Non-Rendering:** Walkbox polygons, hotspot boundary polygons, walk-to target pins, and entrance position markers are **never drawn on `GamePane` in any form**.
- **No-Op Implementation:** `WalkboxElement`, `HotspotElement`, and `NavigationPointElement` implement `draw_game_pane(painter: QPainter) -> None` as an explicit no-op.
- **Architectural Boundary:** All polygon lines, dashed reference wireframes, labels, and gizmo handles reside strictly on:
  - **`GuidePane`:** For non-interactive global reference outlines.
  - **`EditorPane`:** For selection-exclusive vertex handles and manipulation widgets.

### 7. Entity Visual Polish & Framework Shared Logic Parity
- **Framework Calculation Parity (`drawbox`):**
  - Static image objects compute their ground anchor and visual bounding rect using the exact canonical calculations from `pacframework.rendering.drawables.static_image`:
    $$\text{width} = x_{\text{TR}} - x_{\text{BL}}, \quad \text{height} = y_{\text{TR}} - y_{\text{BL}}$$
    $$\text{pos} = \text{Point}(x = x_{\text{BL}} + \text{width} / 2.0, \, y = y_{\text{BL}})$$
  - This calculation logic is shared directly from framework primitives so Designer and Engine never diverge.
- **Drop Shadows (`draw_shadow: true`):**
  - Entity drop shadows are rendered on `GamePane` matching the in-game aesthetic (semi-transparent dark ellipse scaled at `ground_y`).
- **Altitude Offsets (`render_y_offset`):**
  - Aerial entities (e.g. bats) apply their vertical visual altitude offset `render_y_offset` to elevate the sprite pixmap, while keeping `ground_y` unchanged for depth sorting.
- **Conditional Visibility (`visible_if`):**
  - Drawings with conditional visibility expressions (e.g. `!has_gem_ring`) remain visible by default in the authoring canvas to allow designer inspection, with visibility toggling managed via the Scene Hierarchy tree.

### 8. Event Isolation (0% Interactivity)
- `GamePane.on_mouse_press`, `on_mouse_move`, `on_mouse_release` all return `False` unconditionally.
- Zero hit-testing or click-interception occurs in `GamePane`.

---

## III. Target Specification & Architecture Alignment

### 1. Specification Updates in `DSN-CANVAS.md`
- **`F-DSN-CANVAS-001` Refactored:** Dedicated to viewport continuous zoom, mouse-centered panning, and sequential 3-pane execution coordination.
- **`F-DSN-CANVAS-008` Introduced:** `Passive Game World Presentation (GamePane)` encapsulates all constraints for the Z=1 passive layer:
  - `F-DSN-CANVAS-008-C-001`: Back-to-front rendering pipeline (Background $\to$ Depth-Sorted Drawables $\to$ Foreground).
  - `F-DSN-CANVAS-008-C-002`: Foreground layer visibility toggled independently, default off on load.
  - `F-DSN-CANVAS-008-C-003`: Animated sprites render initial idle keyframe (Frame 0) statically at rest.
  - `F-DSN-CANVAS-008-C-004`: Moving objects render at initial spawn coordinates without trajectories or gizmos.
  - `F-DSN-CANVAS-008-C-005`: Player character sprite renders at active spawn position with perspective scaling applied.
  - `F-DSN-CANVAS-008-C-006`: Player position defaults to `player.start_point` or selected entrance without gizmos on GamePane.
  - `F-DSN-CANVAS-008-C-007`: All drawables and character sprites apply base scale and perspective scaling if defined.
  - `F-DSN-CANVAS-008-C-008`: Walkboxes, hotspots, and entrance navigation markers are never drawn on GamePane in any form.
  - `F-DSN-CANVAS-008-C-009`: GamePane mouse event dispatch returns False for all interactions with zero click interception.
  - `F-DSN-CANVAS-008-C-010`: Static drawings compute their ground anchor and visual bounding rect using canonical framework calculations.
  - `F-DSN-CANVAS-008-C-011`: Entity drop shadows are rendered on GamePane as scaled semi-transparent ellipses at ground anchor coordinates.
  - `F-DSN-CANVAS-008-C-012`: Aerial entities apply visual altitude offset to sprite elevation while preserving ground_y for depth sorting.
  - `F-DSN-CANVAS-008-C-013`: Drawings with conditional visibility expressions (visible_if) remain visible by default in the authoring canvas.


### 2. Domain Glossary Updates in `docs/domain/glossary.md`
- **`Canvas Pane`:** Autonomous rendering and interaction layer implementing `CanvasPane` protocol.
- **`GamePane`:** Z=1 bottom passive visual scene layer (0% interactive).
- **`GuidePane`:** Z=2 neutral reference wireframe, boundary, and trajectory guide overlay (100% passive).
- **`EditorPane`:** Z=3 interactive direct manipulation workspace for the single selected entity.
- **`Perspective Scaling`:** Dynamic ground-Y depth scaling interpolation matching human optical perspective.





