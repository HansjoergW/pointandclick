---
id: TASK-314
title: Support Multiple Walkboxes and Convex Polygon Navigation
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-314: Support Multiple Walkboxes and Convex Polygon Navigation."
tags: [task, feature_implementation]
---

# TASK-314: Support Multiple Walkboxes and Convex Polygon Navigation

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Spec Session: [SPEC-SESSION-020](../../specs/archive/SPEC-SESSION-020-multiple-walkboxes.md)
  - Domain Rules & Glossary: [domain_rules.md](../../../domain/domain_rules.md) (`DR-001`, `DR-007`), [glossary.md](../../../domain/glossary.md) (`Walkbox`)
  - Specifications:
    - [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-001-C-006`)
    - [FW-NAVIGATION-MOVEMENT.md](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) (`F-FW-NAVIGATION-MOVEMENT-001-C-004`, `F-FW-NAVIGATION-MOVEMENT-002-C-004`)
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-008`, `F-DSN-HIERARCHY-008-C-001..003`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-009-C-017`, `F-DSN-CANVAS-010-C-014`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-002-C-003`)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md) (`DES-ARC-004`, `P-DES-ARC-005`), [code.md](../../guidelines/code.md) (`CDE-PYT-018`, `CDE-PYT-021`, `P-CDE-PYT-007`, `P-CDE-QT6-001..003`), [tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`), [spec.md](../../guidelines/spec.md) (`DOC-SPC-002`, `DOC-SPC-003`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `56da570b-7205-499b-8654-3c6d6eb450d3`
  - **Implementation Conversation ID:** `56da570b-7205-499b-8654-3c6d6eb450d3`
  - **Retrospective Conversation ID:** `56da570b-7205-499b-8654-3c6d6eb450d3`
  - **Design & Thought Log:** [TASK-314-thoughts.md](../../../scratch/TASK-314-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-314-preparation-logs.zip](./TASK-314-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-314-logs.zip](./TASK-314-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-314-retro-logs.zip](./TASK-314-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Extend the scene navigation model, A* pathfinding engine, and Scene Designer (`pacdesigner`) to support composing walkable areas from **multiple named `Walkbox` polygons** (`player.walkboxes: list[WalkboxModel]`, cleanly replacing the legacy single `player.walkbox` field) with automatic overlap/shared-edge connectivity and optional narrative `enabled_if` gating, as specified in [SPEC-SESSION-020](../../specs/archive/SPEC-SESSION-020-multiple-walkboxes.md).

Authoring complex scenes (such as `room_wild_west.yaml` with 48 vertices and ~10 doorway alcoves) as a single non-convex polygon is tedious in the editor and expensive for visibility-graph pathfinding. Supporting multiple named walkboxes enables modular authoring, fast composite navigation across overlapping or edge-touching convex/non-convex polygons, and dynamic runtime walkbox toggling via Ink conditions.

### 2. Functional & Technical Acceptance Criteria
- [x] `PlayerSceneModel` declares `walkboxes: list[WalkboxModel]` (`min_length=1`, no legacy `walkbox` field) where each `WalkboxModel` validates non-empty whitespace-trimmed unique `id: str`, `polygon: PixelPolygon` (`>= 3` integer vertices per `DR-007`), and optional `enabled_if: str | None = None` evaluated via `evaluate_condition` against `GameContext.evaluate_condition_variable`.
- [x] `clamp_point_to_walkboxes` evaluates only active walkboxes (`enabled_if is None` or `True`), connects walkboxes automatically when polygons overlap in interior area or share a positive-length boundary edge (excluding single-vertex point touches), snaps an out-of-bounds `start` to the nearest active walkbox, and clamps out-of-bounds or disconnected-island targets onto the nearest boundary point of the player's reachable connected component.
- [x] `find_path` routes across overlapping or edge-touching convex and non-convex walkboxes in the player's reachable connected component via straight-line-in-union fast path and composite visibility-graph A* (respecting obstacles including portal-straddling obstacles) with line-of-sight smoothing; returns `[start]` when zero walkboxes are active or no unobstructed route exists.
- [x] All 5 `demo_game/assets/data/scenes/*.yaml` scenes are migrated to `player.walkboxes` and pass runtime & schema validation.
- [x] In `pacdesigner` Hierarchy Tree, `Player & Navigation` displays a `Walkboxes` group node (empty `[-]` GamePane, master `COL_GUIDE` toggle) listing bare `<walkbox_id>` child nodes (`COL_GUIDE` toggle only), with atomic `AddWalkboxCommand` (lowest unused `walkbox_<N>`, viewport-centered 4-vertex integer-snapped rectangle, auto-select) and `DeleteWalkboxCommand` (context menu & `Del`, disabled when count == 1, clearing dangling selection and restoring exact index on undo).
- [x] In `pacdesigner` Canvas, `GuidePane` renders every visible walkbox (dashed outline when `enabled_if` is set) plus subtle visual connectivity highlights between pairs of visible connected walkboxes (zero text labels); `EditorPane` hosts interactive vertex handles strictly for the selected `<walkbox_id>` (no handles when `Walkboxes` group node is selected).
- [x] In `pacdesigner` Inspector, selecting `<walkbox_id>` mounts `WalkboxInspector` (selecting `Walkboxes` group mounts empty placeholder) with editable `ID` (rejecting empty/whitespace/duplicate IDs without mutation, preserving tree selection and visibility on rename), optional `Enabled If` (empty trimmed to `None`), vertex count, and `CoordinateListWidget` bound to the selected walkbox via atomic `QUndoCommand`s.
- [x] All 9 `DEFINED` spec constraints across `FW-SCENE-RENDERING`, `FW-NAVIGATION-MOVEMENT`, `DSN-HIERARCHY`, `DSN-CANVAS`, and `DSN-INSPECTOR` are implemented, covered by mirrored unit tests and E2E tests / `e2e_coverage.yaml`, and synced to `IMPLEMENTED` / `Tested: true`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-001-C-006` | Constraint | `PlayerSceneModel.walkboxes: list[WalkboxModel]` (`min_length=1`, unique trimmed `id`, `PixelPolygon`, optional `enabled_if`) | [x] | [x] | [x] |
| `F-FW-NAVIGATION-MOVEMENT-001-C-004` | Constraint | `clamp_point_to_walkboxes` active filtering, overlap/shared-edge connected components, `start` snapping, island clamping | [x] | [x] | [x] |
| `F-FW-NAVIGATION-MOVEMENT-002-C-004` | Constraint | `find_path` multi-walkbox straight-line-in-union fast path, composite visibility-graph A*, portal-straddling obstacles, `[start]` fallback | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-008` | Feature | Multiple Walkboxes group and lifecycle in Hierarchy Tree | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-008-C-001` | Constraint | `Walkboxes` group node (empty GamePane, master `COL_GUIDE`) + bare `<walkbox_id>` child nodes (`COL_GUIDE` only) | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-008-C-002` | Constraint | `Add Walkbox` context menu (`AddWalkboxCommand`, lowest unused `walkbox_<N>`, viewport-centered 4-vertex rect, auto-select) | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-008-C-003` | Constraint | Delete via context menu & `Del` (`DeleteWalkboxCommand`, disabled at count == 1, clears selection, restores exact index on undo) | [x] | [x] | [x] |
| `F-DSN-CANVAS-009-C-017` | Constraint | `GuidePane` renders all visible walkboxes (dashed if `enabled_if`) + subtle connectivity highlights between visible connected pairs | [x] | [x] | [x] |
| `F-DSN-CANVAS-010-C-014` | Constraint | `EditorPane` edits strictly selected `<walkbox_id>` (no handles on group node); other walkboxes remain passive on `GuidePane` | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-002-C-003` | Constraint | `WalkboxInspector` binds to selected `WalkboxModel` (empty placeholder on group), editable `ID` + `Enabled If` + `CoordinateListWidget` | [x] | [x] | [x] |

- **Data Model Changes:**
  - `src/pacframework/core/scene/models.py`:
    - Add `WalkboxModel(BaseModel)`: `id: str` (validator strips whitespace and rejects empty strings), `polygon: PixelPolygon` (`>= 3` vertices), `enabled_if: str | None = None` (validator trims empty strings to `None`).
    - Replace `PlayerSceneModel.walkbox: PixelPolygon` with `PlayerSceneModel.walkboxes: list[WalkboxModel] = Field(min_length=1)` plus `@model_validator(mode="after")` enforcing unique `id` values across `walkboxes`.
- **Interface & API Changes:**
  - **New module `src/pacframework/core/navigation/walkbox_graph.py`** (proactive decomposition to keep `visibility_graph.py` under 800 LOC and provide single-source-of-truth geometry shared with `pacdesigner` per `DES-ARC-004`):
    - `WalkboxConnection(frozen=True)`: represents a geometric connection between two walkbox indices (`index_a: int`, `index_b: int`, `shared_edges: tuple[tuple[Point, Point], ...]`, `overlap_polygon: tuple[Point, ...]`).
    - `find_walkbox_connections(*, walkboxes: Sequence[Polygon]) -> list[WalkboxConnection]`
    - `find_connected_component_indices(*, start: Point, walkboxes: Sequence[Polygon]) -> list[int]`
    - `clamp_point_to_walkboxes(*, point: Point, walkboxes: Sequence[Polygon], reference_start: Point | None = None) -> Point`
    - `is_segment_in_walkbox_union(*, p1: Point, p2: Point, walkboxes: Sequence[Polygon]) -> bool`
    - `collect_composite_walkbox_nodes(*, walkboxes: Sequence[Polygon], margin: float) -> list[Point]`
  - **`src/pacframework/core/navigation/pathfinding.py`:**
    - Update `find_path(*, start: Point, end: Point, walkboxes: Sequence[Polygon] | None = None, obstacles: Sequence[Polygon] | None = None, character_radius: float = 12.0) -> list[Point]` (clean replacement of single `walkbox` parameter; returns `[start]` if `walkboxes is not None and len(walkboxes) == 0` or no unobstructed route exists).
  - **`src/pacframework/core/scene/scene_manager.py` & `entities.py` & `controllers/destination.py` & `cutscene_handlers.py` & `scene_interaction_handler.py` & `scene_section.py` & `scene_debug_renderer.py`:**
    - Replace `get_walkbox()` -> `get_active_walkboxes() -> list[Polygon]` evaluating `wb.enabled_if` via `evaluate_condition` against `GameContext.evaluate_condition_variable`.
    - Pass `walkboxes: Sequence[Polygon]` through `MovingEntity.navigate_to`, `DestinationMovementController.set_target`, `SceneInteractionHandler`, `CutsceneHandlers`, and `SceneDebugRenderer.draw_debug_walkboxes`.
  - **New module `src/pacdesigner/commands/walkbox_commands.py`:**
    - `AddWalkboxCommand(BaseCommand)`, `DeleteWalkboxCommand(BaseCommand)`, `UpdateWalkboxPropertyCommand(BaseCommand)` (all keyword-only constructors).
  - **`src/pacdesigner/commands/vertex_commands.py` & `src/pacdesigner/state/geometry_mutator.py` & `src/pacdesigner/inspector/polygon_adapters.py`:**
    - Scope walkbox vertex commands (`MoveWalkboxVerticesCommand`, `InsertWalkboxVertexCommand`, `DeleteWalkboxVertexCommand`, `ReorderWalkboxVertexCommand`), `GeometryMutator.set_walkbox_vertices`, and `WalkboxPolygonAdapter` by explicit `walkbox_id: str`.
- **Design Decisions & Patterns:**
  - **Single Source of Truth (`DES-ARC-004`):** `pacdesigner` imports `find_walkbox_connections` directly from `pacframework.core.navigation.walkbox_graph` to render `GuidePane` overlap/shared-edge connectivity indicators with exact 1:1 parity with runtime pathfinding.
  - **UI Method Decomposition (`CDE-PYT-021`), Qt Lifecycle (`P-CDE-QT6-001..003`, `P-CDE-PYT-007`) & Lessons Learned (`LL-IMP-021`, `LL-IMP-026`):**
    - `WalkboxElement` decomposes rendering into `_draw_polygon_outline()` (solid vs dashed `Qt.PenStyle.DashLine` via `QPen` constructor for `enabled_if`, avoiding unwhitelisted C++ methods) and `geometry_projection.py` delegates connectivity overlay projection to `_project_walkbox_connectivity_elements()`.
    - `WalkboxInspector` updates `ID` and `Enabled If` `QLineEdit` widgets in-place with `blockSignals(True)` (`P-CDE-QT6-001`); invalid/duplicate ID edits revert cleanly without pushing a command.
    - `SceneProjectionBuilder` preserves `selected_vertex_indices` keyed by `walkbox_id` across ephemeral `WalkboxElement` rebuilds via `VertexSelectableElement` (`LL-IMP-021`); any projection unit tests declare an `autouse=True` fixture resetting projector registries (`LL-IMP-026`).
  - **Clean Architecture Layers:** `pacframework.core.navigation` has zero upward imports; `pacdesigner` consumes `pacframework.core` strictly downward.
- **Declarative Overrides & Behavior Suppression:** None required (walkbox activation is modeled declaratively via `WalkboxModel.enabled_if`).
- **Target Files & Work Packages:**
  - [x] **WP1: Core Schema (`WalkboxModel`), Multi-Walkbox Connectivity & Composite Pathfinding**
    - Source: `src/pacframework/core/scene/models.py`, `src/pacframework/core/navigation/walkbox_graph.py` (NEW), `src/pacframework/core/navigation/pathfinding.py`, `src/pacframework/core/navigation/visibility_graph.py`, `src/pacframework/core/navigation/__init__.py`
    - Tests: `tests/functional/unit/pacframework/core/scene/test_models.py`, `tests/functional/unit/pacframework/core/navigation/test_walkbox_graph.py` (NEW), `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Framework Runtime Integration & Demo Game Scene Migration**
    - Source: `src/pacframework/core/scene/scene_manager.py`, `src/pacframework/core/scene/entities.py`, `src/pacframework/core/navigation/controllers/destination.py`, `src/pacframework/core/registries/cutscene_handlers.py`, `src/pacframework/presentation/interactions/scene_interaction_handler.py`, `src/pacframework/presentation/ui/scene_section.py`, `src/pacframework/presentation/ui/scene_debug_renderer.py`, `demo_game/assets/data/scenes/*.yaml` (5 scenes)
    - Tests: `tests/functional/unit/pacframework/core/scene/test_scene_manager.py`, `tests/functional/unit/pacframework/presentation/ui/test_scene_debug_renderer.py`, `demo_game/tests/` (adapt scene fixtures)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Scene Designer Hierarchy, Undo Commands & State**
    - Source: `src/pacdesigner/commands/walkbox_commands.py` (NEW), `src/pacdesigner/commands/__init__.py`, `src/pacdesigner/commands/vertex_commands.py`, `src/pacdesigner/state/geometry_mutator.py`, `src/pacdesigner/state/scene_io.py`, `src/pacdesigner/hierarchy/tree_builder.py`, `src/pacdesigner/hierarchy/scene_tree_model.py`, `src/pacdesigner/hierarchy/scene_tree_view.py`, `src/pacdesigner/hierarchy/tree_visibility_helper.py`, `src/pacdesigner/cutscene/preview_player.py`, `src/pacdesigner/cutscene/sequencer_model.py`
    - Tests: `tests/functional/unit/pacdesigner/commands/test_walkbox_commands.py` (NEW), `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py`, `tests/functional/unit/pacdesigner/state/test_geometry_mutator.py` (NEW)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Scene Designer Canvas (`GuidePane`/`EditorPane`) & Inspector**
    - Source: `src/pacdesigner/canvaspane/projection/geometry_projection.py`, `src/pacdesigner/canvaspane/elements/walkbox_element.py`, `src/pacdesigner/canvaspane/panes/guide_pane.py`, `src/pacdesigner/canvaspane/panes/editor_pane.py`, `src/pacdesigner/inspector/inspector_panel.py`, `src/pacdesigner/inspector/walkbox_inspector.py`, `src/pacdesigner/inspector/polygon_adapters.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py`, `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: E2E Tests, Use Cases, `e2e_coverage.yaml` & Documentation Sync**
    - Source / Docs: `docs/product/specs/fw/FW-SCENE-RENDERING.md`, `docs/product/specs/fw/FW-NAVIGATION-MOVEMENT.md`, `docs/product/specs/dsn/DSN-HIERARCHY.md`, `docs/product/specs/dsn/DSN-CANVAS.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/product/usecases/dsn/e2e_coverage.yaml`, `docs/product/usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md`, `docs/product/architecture/subsystems/navigation_and_movement.md`, `docs/product/architecture/subsystems/scene_designer_canvas.md`
    - Tests: `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py`, `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py`
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `dsn` -> `git commit`
  - [x] **WP6: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python -m tools.indexing`, `poetry run python run_qa.py`, and independent read-only subagent audit against `SPEC-SESSION-020` & active guidelines -> final atomic commit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/core/scene/models.py` | Source | 147 | +35 | Keep (Normal Zone) |
  | `src/pacframework/core/navigation/walkbox_graph.py` | Source | 0 (NEW) | +240 | New cohesive module (proactive split from `visibility_graph.py`) |
  | `src/pacframework/core/navigation/pathfinding.py` | Source | 138 | +50 | Keep (Normal Zone) |
  | `src/pacframework/core/navigation/visibility_graph.py` | Source | 680 | +20 | Keep in Advisory Zone (delegate multi-walkbox math to `walkbox_graph.py`) |
  | `src/pacframework/core/scene/scene_manager.py` | Source | 371 | +20 | Keep (Normal Zone) |
  | `src/pacframework/core/scene/entities.py` | Source | 462 | +10 | Keep (Normal Zone) |
  | `src/pacframework/core/navigation/controllers/destination.py` | Source | 159 | +10 | Keep (Normal Zone) |
  | `src/pacframework/core/registries/cutscene_handlers.py` | Source | 382 | +10 | Keep (Normal Zone) |
  | `src/pacframework/presentation/interactions/scene_interaction_handler.py` | Source | 103 | +10 | Keep (Normal Zone) |
  | `src/pacframework/presentation/ui/scene_debug_renderer.py` | Source | 115 | +15 | Keep (Normal Zone) |
  | `src/pacframework/presentation/ui/scene_section.py` | Source | 333 | +10 | Keep (Normal Zone) |
  | `src/pacdesigner/commands/walkbox_commands.py` | Source | 0 (NEW) | +180 | New cohesive module (proactive split from `vertex_commands.py`) |
  | `src/pacdesigner/commands/vertex_commands.py` | Source | 333 | +30 | Keep (Normal Zone) |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 365 | +30 | Keep (Normal Zone) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 344 | +25 | Keep (Normal Zone) |
  | `src/pacdesigner/hierarchy/scene_tree_view.py` | Source | 356 | +40 | Keep (Normal Zone) |
  | `src/pacdesigner/canvaspane/projection/geometry_projection.py` | Source | 223 | +65 | Keep (Normal Zone, decomposed helper) |
  | `src/pacdesigner/canvaspane/elements/walkbox_element.py` | Source | 185 | +45 | Keep (Normal Zone, decomposed helper) |
  | `src/pacdesigner/inspector/inspector_panel.py` | Source | 144 | +15 | Keep (Normal Zone) |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 88 | +95 | Keep (Normal Zone) |
  | `src/pacdesigner/inspector/polygon_adapters.py` | Source | 217 | +20 | Keep (Normal Zone) |
  | `src/pacdesigner/state/geometry_mutator.py` | Source | 107 | +15 | Keep (Normal Zone) |
  | `src/pacdesigner/state/scene_io.py` | Source | 219 | +10 | Keep (Normal Zone) |
  | `src/pacdesigner/cutscene/preview_player.py` | Source | 423 | +10 | Keep (Normal Zone) |
  | `src/pacdesigner/cutscene/sequencer_model.py` | Source | 310 | +15 | Keep (Normal Zone) |
  | `tests/functional/unit/pacframework/core/scene/test_models.py` | Test | 93 | +60 | Keep (Normal Zone) |
  | `tests/functional/unit/pacframework/core/scene/test_scene_manager.py` | Test | 90 | +45 | Keep (Normal Zone) |
  | `tests/functional/unit/pacframework/core/navigation/test_walkbox_graph.py` | Test | 0 (NEW) | +220 | New mirrored unit test |
  | `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py` | Test | 197 | +90 | Keep (Normal Zone) |
  | `tests/functional/unit/pacframework/presentation/ui/test_scene_debug_renderer.py` | Test | 41 | +30 | Keep (Normal Zone) |
  | `tests/functional/unit/pacdesigner/commands/test_walkbox_commands.py` | Test | 0 (NEW) | +160 | New mirrored unit test |
  | `tests/functional/unit/pacdesigner/commands/test_vertex_commands.py` | Test | 152 | +35 | Keep (Normal Zone) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 374 | +60 | Keep (Normal Zone) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py` | Test | 203 | +45 | Keep (Normal Zone) |
  | `tests/functional/unit/pacdesigner/state/test_geometry_mutator.py` | Test | 0 (NEW) | +70 | New mirrored unit test |
  | `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py` | Test | 64 | +90 | Keep (Normal Zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py` | Test | 85 | +55 | Keep (Normal Zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py` | Test | 222 | +75 | Keep (Normal Zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` | Test | 72 | +120 | Keep (Normal Zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py` | Test | 127 | +80 | Keep (Normal Zone) |
- **ADR Reference:** None required (extends existing `ADR-012` 3-pane canvas and `DES-ARC-004` shared pure-geometry layout pattern).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Core Navigation & Scene Models (`pacframework.core`)**
  - [MODIFY] `src/pacframework/core/scene/models.py` (`WalkboxModel`, `PlayerSceneModel.walkboxes`)
  - [NEW] `src/pacframework/core/navigation/walkbox_graph.py`
  - [MODIFY] `src/pacframework/core/navigation/pathfinding.py`, `src/pacframework/core/navigation/__init__.py`
  - [MODIFY] `src/pacframework/core/scene/scene_manager.py`, `src/pacframework/core/scene/entities.py`, `src/pacframework/core/navigation/controllers/base.py`, `src/pacframework/core/navigation/controllers/destination.py`, `src/pacframework/core/registries/cutscene.py`, `src/pacframework/core/registries/cutscene_handlers.py`
- [x] **Presentation & Demo Game (`pacframework.presentation`, `demo_game`)**
  - [MODIFY] `src/pacframework/presentation/interactions/scene_interaction_handler.py`, `src/pacframework/presentation/ui/scene_section.py`, `src/pacframework/presentation/ui/scene_debug_renderer.py`
  - [MODIFY] `demo_game/assets/data/scenes/*.yaml` (5 scenes migrated to `player.walkboxes`)
- [x] **Scene Designer (`pacdesigner`)**
  - [NEW] `src/pacdesigner/commands/walkbox_commands.py`
  - [MODIFY] `src/pacdesigner/commands/__init__.py`, `src/pacdesigner/commands/vertex_commands.py`, `src/pacdesigner/state/document_context.py`, `src/pacdesigner/state/geometry_mutator.py`, `src/pacdesigner/state/scene_io.py`, `src/pacdesigner/app/workspace_coordinator.py`
  - [MODIFY] `src/pacdesigner/hierarchy/tree_builder.py`, `src/pacdesigner/hierarchy/tree_visibility_helper.py`, `src/pacdesigner/hierarchy/scene_tree_view.py`
  - [MODIFY] `src/pacdesigner/canvaspane/elements/walkbox_element.py`, `src/pacdesigner/canvaspane/elements/__init__.py`, `src/pacdesigner/canvaspane/projection/geometry_projection.py`, `src/pacdesigner/canvaspane/projection_builder.py`
  - [MODIFY] `src/pacdesigner/inspector/inspector_panel.py`, `src/pacdesigner/inspector/walkbox_inspector.py`, `src/pacdesigner/inspector/polygon_adapters.py`
  - [MODIFY] `src/pacdesigner/cutscene/preview_player.py`, `src/pacdesigner/cutscene/sequencer_model.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/core/navigation/test_walkbox_graph.py`
  - [NEW] `tests/functional/unit/pacdesigner/commands/test_walkbox_commands.py`
  - [NEW] `tests/functional/unit/pacdesigner/state/test_geometry_mutator.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/scene/test_models.py`, `test_scene_manager.py`, `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py`, `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
- [x] **E2E & Integration Tests**
  - [MODIFY] `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py`, `tests/functional/e2e/pacdesigner/support/hierarchy_driver.py`
  - [MODIFY] `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py`, `tests/functional/e2e/pacframework/support/gameplay_driver.py`

### 3. Execution Log / Notes
- **WP1:** Implemented `WalkboxModel` (`id`, `polygon`, `enabled_if`) and `PlayerSceneModel.walkboxes` (`min_length=1`, unique trimmed IDs), new `src/pacframework/core/navigation/walkbox_graph.py`, and multi-walkbox `find_path`. Ruff + Pyright + 18/18 unit tests passed.
- **WP2:** Updated `SceneManager.get_active_walkboxes` (`enabled_if` condition filtering, returning `None` when no scene loaded vs `[]` when all walkboxes disabled), `Entity`/`MovingEntity.navigate_to`/`set_destination`, `DestinationMovementController`, `EntityResolver`, `cutscene_handlers`, `SceneInteractionHandler`, `SceneSection`, and `SceneDebugRenderer.draw_debug_walkboxes`. Migrated all 5 `demo_game` YAML scenes and shared `pacframework` test fixtures; 294/294 targeted tests + Pyright `src/pacframework/` passed.
- **WP3:** Added `src/pacdesigner/commands/walkbox_commands.py` (`AddWalkboxCommand`, `UpdateWalkboxPropertyCommand`, `DeleteWalkboxCommand`), `DocumentContext` walkbox CRUD/rename/visibility migration, `walkbox_id`-scoped `vertex_commands.py` and `GeometryMutator`, `Walkboxes` group node with `<walkbox_id>` children and context menu/`Del` lifecycle in `tree_builder.py`/`tree_visibility_helper.py`/`scene_tree_view.py`, and multi-walkbox `preview_player.py`/`sequencer_model.py`. 32/32 targeted tests passed.
- **WP4:** Updated `WalkboxElement` (per-walkbox `walkbox_id`, dashed conditional outline, new non-interactive `WalkboxConnectivityElement` for `GuidePane` overlap/shared-edge highlights), `geometry_projection.py` (`_project_walkbox_connectivity_elements` reusing `pacframework.core.navigation.walkbox_graph`), `projection_builder.py` (per-walkbox selection & visibility rebuild), `InspectorPanel` (`walkboxes` placeholder vs `walkbox:<id>`), `WalkboxInspector` (editable `ID` + `Enabled If` + `CoordinateListWidget`), and `WalkboxPolygonAdapter`. Ruff + Pyright `src/` (0 errors) + 397/397 `pacdesigner` unit tests passed.
- **WP5:** Migrated `workspace_coordinator.py` walkbox guide persistence and in-place `WalkboxElement` visibility refresh in `projection_builder.py`; migrated all `pacdesigner` E2E fixtures/drivers and added `test_multi_walkbox_lifecycle_connectivity_and_inspector` (Designer E2E) and `test_multi_walkbox_overlap_connectivity_and_conditional_toggling` (Framework E2E); synced all 10 spec items to `IMPLEMENTED` / `Tested: true` and registered hash-verified `e2e_coverage.yaml` entries (`fw`: 0 uncovered, `dsn`: 100% walkbox specs covered).
- **WP6 (Independent Audit & Remediation):** Read-only `research` subagent audited all changed files against `TASK-314` Section I and active guidelines. Resolved all 6 reported findings: narrowed `get_active_walkboxes()` in `test_scene_manager.py` (Pyright), replaced `deque(seeds)` with `deque(); queue.extend(seeds)` (`CDE-PYT-001`), clamped out-of-bounds `start` in `_find_composite_path` (`F-FW-NAVIGATION-MOVEMENT-002-C-004`), routed E2E walkbox context-menu and `Del` key interactions through `HierarchyDriverMixin` (`P-CDE-E2E-001`, `P-CDE-E2E-007`), documented `F-DSN-HIERARCHY-008` in `docs/user/designer/hierarchy-and-entities.md` (`P-DOC-SPC-009`), and synced `docstring_audit_cache.json` (46/46 docstrings passed).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted WP1–WP5 unit & E2E suites passed (`test_models.py`, `test_walkbox_graph.py`, `test_pathfinding.py`, `test_scene_manager.py`, `test_walkbox_commands.py`, `test_geometry_mutator.py`, `test_walkbox_inspector.py`, `test_walkbox_element.py`, `test_e2e_walkbox_manipulation.py`, `test_e2e_fw_navigation_and_movement.py`).
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff Format/Lint, Pyright, ASE Compliance, Docstring Audit Cache, Pytest).

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY (84.37s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.31s)
  [PASS]  Ruff Lint Check (Framework) (0.31s)
  [PASS]  Pyright Type Check (Framework) (42.98s)
  [PASS]  ASE Static Compliance Check (42.15s)
  [PASS]  Pytest Functional (Framework) (52.45s)
  [PASS]  Pytest E2E (Scene Designer) (17.47s)
  [PASS]  Pytest E2E (Framework) (11.76s)
  [PASS]  Pytest Tools (44.06s)
  [PASS]  Pytest Repository Scripts (14.09s)
  [PASS]  Pytest Agent Skills (46.38s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (7.37s)
  [PASS]  Pytest Functional (Demo Game) (17.48s)
  [PASS]  Pytest Compliance (Demo Game) (12.05s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 10 user turns / 176 agent steps
- **Phases (Tools & Turns):** Prep: 104 tools (8 user turns) | Impl: 339 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 16 calls (before first code edit) | Prep Orient: 104 calls
- **Total Tool Invocations:** 443
- **Top Tools:** `edit_file`: 156 (35.2%), `read_file`: 106 (23.9%), `run_command`: 73 (16.5%), `update_focus`: 58 (13.1%), `call_mcp_tool`: 35 (7.9%)
- **Code Churn:** +4269 / -1957 lines (Net: +2312, Total: 6226 across 86 files)
- **Read-to-Write Ratio:** 1.30 | **AST-to-View Ratio:** 0.33 | **Targeted Inspection Ratio:** 0.34

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (16 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (8 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (35 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When replacing a single-entity canvas element with multiple named elements (`WalkboxElement`), update `GuidePane` visibility in-place on existing elements and rebuild only auxiliary overlays (`WalkboxConnectivityElement`) rather than replacing elements during visibility toggle callbacks, preserving element object identity and active edit handles (`LL-IMP-021`).
- Keep `SceneManager.get_active_walkboxes()` distinguishing `None` (no scene loaded / unconstrained) from `[]` (scene loaded with zero enabled walkboxes -> movement blocked) so headless cutscene resolvers and runtime `enabled_if` gating both behave deterministically.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-314-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

