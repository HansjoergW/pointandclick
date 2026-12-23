---
id: SPEC-SESSION-020
title: "Multiple Walkboxes & Convex/Composite Polygon Navigation"
type: general
status: completed
created: 2026-12-23
conversation_id: 56da570b-7205-499b-8654-3c6d6eb450d3
target_specs:
  - SPEC-FW-NAVIGATION-MOVEMENT
  - SPEC-FW-SCENE-RENDERING
  - SPEC-DSN-CANVAS
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
---

# SPEC-SESSION-020: Multiple Walkboxes & Convex/Composite Polygon Navigation

## 1. Session Goal
Specify end-to-end support for **multiple named `Walkbox` polygons** per scene across `pacframework` (schema, navigation, A* pathfinding) and `pacdesigner` (hierarchy tree, canvas guides/editing, inspector, undo/redo) to resolve all design decisions prior to freezing [TASK-314](../../tasks/planned/TASK-314-support-multiple-walkboxes-and-convex-polygon-navigation.md).

## 2. Baseline Context (Framework & Designer Capabilities)
- **Scene Model (`src/pacframework/core/scene/models.py`):**
  - `PlayerSceneModel` currently defines a single `walkbox: PixelPolygon` field.
- **Navigation & Pathfinding (`src/pacframework/core/navigation/pathfinding.py`):**
  - `find_path(*, start, end, walkbox: Polygon | None = None, obstacles=None, character_radius=12.0)` operates on a single `Polygon` walkbox with visibility-graph A* and obstacle clamping.
- **Scene Designer (`src/pacdesigner/`):**
  - **Hierarchy (`DSN-HIERARCHY`):** `Player & Navigation` currently hosts a single `📐 Walkbox` leaf node.
  - **Canvas (`DSN-CANVAS`):** `GuidePane` renders one walkbox polygon; `EditorPane` edits its vertices via `WalkboxElement`.
  - **Inspector (`DSN-INSPECTOR`):** `WalkboxInspector` edits a single polygon via `WalkboxPolygonAdapter` and `CoordinateListWidget`.

## 3. Captured Requirements & Decisions
- **Schema Placement & Clean Replacement (`FW-SCENE-RENDERING`):**
  - Replace `PlayerSceneModel.walkbox: PixelPolygon` cleanly with `PlayerSceneModel.walkboxes: list[WalkboxModel]` (`min_length=1`, no legacy `walkbox` shim; existing `demo_game` scenes will be migrated during implementation).
  - `WalkboxModel` defines:
    - `id: str` (non-empty, unique within `player.walkboxes`)
    - `polygon: PixelPolygon` (`>= 3` integer virtual-pixel vertices per `DR-007`)
    - `enabled_if: str | None = None` (Ink condition evaluated via `evaluate_condition`, matching `visible_if` semantics).
  - Per-walkbox traversal/animation metadata (ladders, stairs, speed modifiers) is explicitly deferred to a future specification.
- **Domain Rules (`docs/domain/domain_rules.md`):**
  - Updated `DR-001` (Walkbox Constancy) to define valid movement over the union of the active scene's enabled `Walkbox` polygons, and `DR-007` to reference `walkboxes`.
- **Automatic Geometric Connectivity & Pathfinding (`FW-NAVIGATION-MOVEMENT`):**
  - Both convex and non-convex polygons remain valid (convex encouraged for authoring modularity and speed, not schema-restricted).
  - Two active walkboxes connect automatically when their polygons overlap in interior area or share a positive-length boundary edge (single-vertex point touches do not bridge).
  - `clamp_point_to_walkboxes` clamps targets outside all active walkboxes or inside a disconnected island onto the nearest boundary point of the player's reachable connected component.
  - `find_path` routes across the player's connected component via straight-line-in-union fast path and composite visibility-graph A* (walkbox vertices + polygon boundary intersection/portal vertices + obstacle footprints) with line-of-sight smoothing. If zero walkboxes are active at runtime, movement is blocked and `find_path` returns `[start]`.
- **Scene Designer (`DSN-HIERARCHY`, `DSN-CANVAS`, `DSN-INSPECTOR`):**
  - **Hierarchy (`F-DSN-HIERARCHY-008`):** `Player & Navigation` displays a `Walkboxes` group node (empty `[-]` GamePane toggle, master `COL_GUIDE` toggle) with bare `<walkbox_id>` child nodes (`COL_GUIDE` toggle only). Context menu `Add Walkbox` (`AddWalkboxCommand`) creates a viewport-centered 4-vertex rectangle with unique `walkbox_N` ID and selects it; context menu / `Del` (`DeleteWalkboxCommand`) deletes a walkbox (disabled when only 1 walkbox remains).
  - **Canvas (`F-DSN-CANVAS-009-C-017`, `F-DSN-CANVAS-010-C-014`):** `GuidePane` renders all visible walkboxes (dashed outline when `enabled_if` is set) plus a subtle visual connectivity indicator for overlapping interiors / shared positive-length edges (no text labels). `EditorPane` edits strictly the selected `<walkbox_id>` while other walkboxes remain passively visible on `GuidePane` for alignment.
  - **Inspector (`F-DSN-INSPECTOR-002-C-003`):** `WalkboxInspector` binds to the selected `WalkboxModel`, exposing editable `ID` (unique, non-empty), optional `Enabled If` condition, vertex count, and `CoordinateListWidget`, all dispatched via atomic `QUndoCommand`s.

## 4. Architecture & Documentation Impact Checklist (For Implementation Task)
When planning and implementing [TASK-314](../../tasks/planned/TASK-314-support-multiple-walkboxes-and-convex-polygon-navigation.md), verify and update:
- `docs/product/specs/fw/surface_ownership.yaml` — register `WalkboxModel` and `clamp_point_to_walkboxes` (and any new public navigation helpers) so anti-drift compliance (`P-DOC-SPC-009`) stays green.
- `docs/product/architecture/subsystems/navigation_and_movement.md` — document multi-walkbox connectivity graph, clamping, and composite visibility-graph A*.
- `docs/product/architecture/subsystems/scene_designer_canvas.md` — document multi-walkbox projection, connectivity highlight rendering on `GuidePane`, and per-walkbox selection on `EditorPane`.
- `docs/user/framework/` & `docs/user/designer/` — update scene YAML examples (`player.walkboxes`), `enabled_if` conditional walkboxes, and Designer multi-walkbox workflow.
- `demo_game/assets/data/scenes/*.yaml` — migrate all existing demo scenes from `player.walkbox` to `player.walkboxes` (and optionally decompose `room_wild_west.yaml` into modular convex walkboxes as reference).

## 5. Progress Log
- **2026-12-23:** Initialized `SPEC-SESSION-020` on branch `docs/spec-session-020-multiple-walkboxes` in `docs/engineering/specs/active/`.
- **2026-12-23:** Aligned all 4 design axes with user (clean `player.walkboxes: list[WalkboxModel]` replacement, automatic overlap/shared-edge connectivity allowing general polygons, `enabled_if` included / traversal metadata deferred, full Designer hierarchy/canvas/inspector UX with connectivity highlights).
- **2026-12-23:** Updated [domain_rules.md](../../../domain/domain_rules.md) (`DR-001`, `DR-007`) and authored `DEFINED` constraints in [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-001-C-006`), [FW-NAVIGATION-MOVEMENT.md](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) (`F-FW-NAVIGATION-MOVEMENT-001-C-004`, `F-FW-NAVIGATION-MOVEMENT-002-C-004`), [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-008`), [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-009-C-017`, `F-DSN-CANVAS-010-C-014`), and [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-002-C-003`) with synchronized SHA-256 hashes.
- **2026-12-23:** Completed `/review-spec`: updated `Walkbox` definition in [glossary.md](../../../domain/glossary.md), tightened `WalkboxModel` whitespace-trimmed unique ID & `GameContext.evaluate_condition_variable` evaluation (`F-FW-SCENE-RENDERING-001-C-006`), `start` snapping when outside active walkboxes (`F-FW-NAVIGATION-MOVEMENT-001-C-004`), portal-straddling obstacle & no-route fallback (`F-FW-NAVIGATION-MOVEMENT-002-C-004`), `Walkboxes` group node selection & dangling-selection/index-restoration on delete/undo (`F-DSN-HIERARCHY-008-C-001..003`, `F-DSN-CANVAS-010-C-014`, `F-DSN-INSPECTOR-002-C-003`), and visible-pair connectivity highlights (`F-DSN-CANVAS-009-C-017`) with re-synchronized SHA-256 hashes.
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-020`, then freeze [TASK-314](../../tasks/planned/TASK-314-support-multiple-walkboxes-and-convex-polygon-navigation.md).
