---
id: TASK-336
title: Separate Anchor Offset Y and Elevation Semantics Across Framework and Scene Designer
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-336: Separate Anchor Offset Y and Elevation Semantics Across Framework and Scene Designer."
tags: [task, feature_implementation]
---

# TASK-336: Separate Anchor Offset Y and Elevation Semantics Across Framework and Scene Designer

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), [FW-NAVIGATION-MOVEMENT.md](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-PYT-021`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`, `P-CDE-QT6-013`, `P-CDE-QT6-014`, `P-CDE-QT6-015`, `P-CDE-QT6-016`, `P-DES-ARC-005`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `356c77b5-5f99-4c3c-8cf6-2887ee3748cc`
  - **Implementation Conversation ID:** `14716afa-91b6-4658-90c2-07f4f032a83c`
  - **Retrospective Conversation ID:** `14716afa-91b6-4658-90c2-07f4f032a83c`
  - **Design & Thought Log:** [TASK-336-thoughts.md](../../../scratch/TASK-336-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-336-preparation-logs.zip](./TASK-336-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-336-logs.zip](./TASK-336-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-336-retro-logs.zip](./TASK-336-retro-logs.zip) (Optional)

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
Separate vertical anchor-point correction (`anchor_offset_y`) from hover height above the ground (`elevation`) across all `pacframework` drawables (`static_image`, `animated_sprite`, `moving_image`) and the `Player` (`PlayerSceneModel`), replacing the overloaded `ground_offset` and redundant `render_y_offset` schema fields. Unify the ellipse movement controller's stochastic vertical drift into `elevation_drift` (removing `render_y_offset`, `render_y_offset_random`, and deprecated `y_random_max`), expose `anchor_offset_y` and `elevation` in `pacdesigner` inspectors with a unified mouse-draggable elevation handle on `EditorPane` when `elevation != 0`, and migrate `demo_game`, user documentation, and the external `pac-demo-project` (including verifying any pending `TASK-335` `draw_shadow` alignment in `pac-demo-project`).

### 2. Functional & Technical Acceptance Criteria
- [x] **Unified Data Models (`pacframework`):** `DrawingBaseModel` (`static_image`, `animated_sprite`, `moving_image`) and `PlayerSceneModel` each declare `anchor_offset_y: int = 0` and `elevation: int = 0`. Legacy `ground_offset` and declarative `render_y_offset` fields on `DrawingBaseModel`, `AnimatedSpriteDrawingModel`, `MovingImageDrawingModel`, `BaseMovementConfig`, and `EllipseMovementConfig` are completely removed (no shims).
- [x] **Canonical Rendering & Z-Order Math:**
  - For entity-driven drawables (`Player`, `animated_sprite`, `moving_image`): Z-order ground pivot (`get_ground_pivot()`) is `round(entity.y)` (unaffected by `anchor_offset_y` or `elevation`), drop shadow renders at `(entity.x, entity.y)`, and sprite bottom edge renders at `draw_y = entity.y + elevation + dynamic_drift - (anchor_offset_y * current_scale)`. Perspective scaling applies **only** to `anchor_offset_y`, never to `elevation`.
  - For drawbox-driven `static_image`: texture renders strictly inside `drawbox`, and Z-order ground pivot / obstacle Y resolves to `round(drawbox.bottom_left.y + anchor_offset_y - elevation)`.
  - Interactive click/hotspot bounding box (`Entity.get_relative_bounding_box()`) shifts vertically by `elevation + dynamic_drift` (not `anchor_offset_y`), keeping hovering objects clickable in mid-air.
- [x] **Player Per-Scene Wiring:** `SceneTransitionCoordinator` applies `scene_model.player.anchor_offset_y` and `scene_model.player.elevation` to `PlayerCharacterEntity` on every scene load (alongside `draw_shadow`).
- [x] **Ellipse Movement Simplification:** `EllipseMovementConfig` removes `render_y_offset`, `render_y_offset_random`, and deprecated `y_random_max`, declaring `elevation_drift: int = 0` (`ge=0`). `EllipseMovementController` outputs only the dynamic drift delta (`[-elevation_drift, +elevation_drift]`) around `0.0` into runtime `entity.render_y_offset`, which is summed with `entity.elevation` during rendering.
- [x] **Scene Designer Inspectors (`pacdesigner`):**
  - `DrawingVisualSection` exposes `Anchor Offset Y` (`anchor_offset_y`) and `Elevation` (`elevation`) spinboxes using two-tier spinner dispatch (`P-CDE-QT6-013`) and atomic `QUndoCommand` commits (replacing `Ground Offset`).
  - `PlayerInspector` exposes `Anchor Offset Y` (`anchor_offset_y`) and `Elevation` (`elevation`) spinboxes committed via atomic `UpdatePlayerPropertyCommand`.
  - `EllipseMovementSection` removes the `Altitude (Y-Offset)` spinbox and binds its drift spinbox to `elevation_drift`.
- [x] **Scene Designer Canvas & Elevation Handle (`pacdesigner`):**
  - `GamePane` renders all drawables and `Player` with exact 1:1 visual parity using `pacframework.rendering.layout` (`anchor_offset_y` scaled by `current_scale` for entities; `elevation` unscaled).
  - `GuidePane` displays the ground anchor crosshair (`ground_y`) and, when `elevation != 0`, a vertical elevation stem and elevated marker; `anchor_offset_y` is adjusted strictly via the Inspector (no separate baseline or anchor-correction drag mode on canvas; dragging the ground anchor crosshair continues to move the object itself).
  - `EditorPane` renders a vertically constrained, zoom-invariant draggable `elevation` handle (with 1px / Shift+5px vertical arrow-key nudging and atomic undo/redo, preserving handle selection per `P-CDE-QT6-016`) on `DrawableElement` and `PlayerCharacterElement` **only when `elevation != 0`**, matching the existing altitude handle UX from `EllipseMovementGizmo`.
  - `EllipseMovementGizmo` reads the parent drawing's `elevation` for rendering its elevated orbit ring and delegates elevation editing cleanly without owning a duplicate `movement.render_y_offset` field.
- [x] **Specifications, Demo Game, Docs & External Project Sync:**
  - `FW-SCENE-RENDERING`, `FW-NAVIGATION-MOVEMENT`, `DSN-INSPECTOR`, `DSN-CANVAS`, `docs/domain/glossary.md`, affected Use Cases, and `e2e_coverage.yaml` are updated and hash-verified (`DOC-SPC-002`, `DOC-SPC-006`).
  - All `demo_game` scenes (including `room_street` bat, `room_alley`, etc.) are migrated to `anchor_offset_y`, `elevation`, and `elevation_drift`.
  - User documentation under `docs/user/` is updated (`scene-schema-reference.md`, `scenes-and-rendering.md`, `navigation-and-movement.md`, `canvas-and-manipulation.md`, `property-inspectors.md`).
  - External `pac-demo-project` scenes are audited and migrated for both `TASK-336` (`ground_offset`/`render_y_offset`/`render_y_offset_random` -> `anchor_offset_y`/`elevation`/`elevation_drift`) and any unapplied `TASK-335` (`draw_shadow: false` default / per-scene `player.draw_shadow`) changes.
- [x] **Quality Gate:** Full `poetry run python run_qa.py` passes (Ruff, Pyright, Pytest ≥90% coverage, all compliance checks) and independent read-only subagent audit reports zero blocking findings.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-001-C-002` | Constraint (Update) | `PlayerSceneModel` declares `anchor_offset_y: int = 0` and `elevation: int = 0` applied per scene by `SceneTransitionCoordinator`. | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-003-C-001` | Constraint (Update) | Gameplay layer Y-depth sorting uses `get_ground_pivot()` (`entity.y` for entities; `drawbox.bottom_left.y + anchor_offset_y - elevation` for `static_image`). | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-004-C-002` | Constraint (Update) | `DrawingBaseModel` replaces `ground_offset` / `render_y_offset` with `anchor_offset_y: int = 0` and `elevation: int = 0`. | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-006-C-001` | Constraint (Update) | `calculate_entity_sprite_rect` computes `draw_y = y + elevation + dynamic_drift - (anchor_offset_y * scale)` (perspective scaling applies only to `anchor_offset_y`). | [x] | [x] | [x] |
| `F-FW-NAVIGATION-MOVEMENT-004-C-002` | Constraint (Update) | `EllipseMovementConfig` uses `elevation_drift: int = 0` (removing `render_y_offset`, `render_y_offset_random`, `y_random_max`) oscillating around `0` on top of `entity.elevation`. | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-002` | Constraint (Update) | `DrawingVisualSection` exposes `anchor_offset_y` and `elevation` spinboxes with atomic undo (replacing `ground_offset`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-005-C-003` | Constraint (Update) | `EllipseMovementSection` removes `Altitude (Y-Offset)` and exposes `elevation_drift` alongside center and radii. | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-009-C-006` | Constraint (New) | `PlayerInspector` exposes `anchor_offset_y` and `elevation` spinboxes committed via atomic `UpdatePlayerPropertyCommand`. | [x] | [x] | [x] |
| `F-DSN-CANVAS-008-C-012` | Constraint (Update) | `GamePane` applies `anchor_offset_y * current_scale` and unscaled `elevation` while preserving `ground_y` for depth sorting. | [x] | [x] | [x] |
| `F-DSN-CANVAS-011-C-011` | Constraint (New) | `DrawableElement` and `PlayerCharacterElement` render a vertically constrained draggable `elevation` handle on `EditorPane` strictly when `elevation != 0` (with 1px / Shift+5px vertical arrow nudge and atomic undo). | [x] | [x] | [x] |
| `F-DSN-CANVAS-012-C-003` | Constraint (Update) | `EllipseMovementGizmo` renders elevated orbit ring using the drawing's `elevation` (no duplicate movement altitude field). | [x] | [x] | [x] |

- **Data Model Changes:**
  - **Unified Equation:**
    $$\text{draw\_y} + \text{anchor\_offset\_y}_{\text{scaled}} = \text{ground\_y} + \text{elevation} + \text{dynamic\_drift}$$
    - For `Entity`-driven drawables (`Player`, `animated_sprite`, `moving_image`): `ground_y = entity.y` is authoritative → `draw_y = entity.y + elevation + dynamic_drift - (anchor_offset_y * current_scale)`. `get_ground_pivot()` returns `round(self.y)`.
    - For `drawbox`-driven `static_image`: `draw_y = drawbox.bottom_left.y` is authoritative → `ground_y = drawbox.bottom_left.y + anchor_offset_y - elevation`. `StaticSceneryEntity.y` is initialized to `drawbox.bottom_left.y + anchor_offset_y - elevation` (or `get_ground_pivot()` computes `round(self.y)` directly from that canonical ground Y), and `StaticImageDrawable.draw()` continues rendering at `drawbox`.
  - **`DrawingBaseModel` (`src/pacframework/core/scene/drawings.py`):**
    - Remove `ground_offset: int = 0`.
    - Add `anchor_offset_y: int = Field(default=0, description="Vertical distance in pixels from the bottom of the frame/drawbox to the object's ground-contact base line.")`.
    - Add `elevation: int = Field(default=0, description="Height in virtual pixels above the ground plane at which the object hovers.")`.
  - **`PlayerSceneModel` (`src/pacframework/core/scene/models.py`):**
    - Add `anchor_offset_y: int = Field(default=0, ...)` and `elevation: int = Field(default=0, ...)`.
  - **`AnimatedSpriteDrawingModel` & `MovingImageDrawingModel`:**
    - Remove `render_y_offset` field and `effective_render_y_offset` property (superseded by `DrawingBaseModel.elevation`).
  - **`BaseMovementConfig` (`src/pacframework/core/navigation/controllers/base.py`):**
    - Remove `render_y_offset: int = 0`.
  - **`EllipseMovementConfig` (`src/pacframework/core/navigation/controllers/ellipse.py`):**
    - Remove `render_y_offset`, `render_y_offset_random`, `y_random_max`, and `effective_random_max`.
    - Add `elevation_drift: int = Field(default=0, ge=0, description="Maximum stochastic vertical drift band (+/- pixels) around the entity's elevation.")`.
  - **`Entity` / `MovingEntity` / `PlayerCharacterEntity` (`src/pacframework/core/scene/entities.py`):**
    - Replace `self.ground_offset: float` with `self.anchor_offset_y: float = 0.0` and `self.elevation: float = 0.0`.
    - Keep `self.render_y_offset: float = 0.0` strictly as the **runtime-only dynamic drift delta** written by controllers (e.g. `EllipseMovementController`).
    - `Entity.get_ground_pivot()` returns `round(self.y)`.
    - `Entity.get_relative_bounding_box()` uses `base_y = self.elevation + self.render_y_offset`.

- **Interface & API Changes:**
  - `calculate_entity_sprite_rect(*, x, y, frame_width, frame_height, scale, anchor_offset_y=0.0, elevation=0.0, render_y_offset=0.0)` in `src/pacframework/rendering/layout.py`:
    - `draw_y = float(y) + float(elevation) + float(render_y_offset) - (float(anchor_offset_y) * float(scale))`.
  - `MovingImageDrawable.draw()` (`src/pacframework/rendering/drawables/moving_image.py`):
    - Use `calculate_entity_sprite_rect(...)` (or equivalent canonical math: `render_y = entity.y + entity.elevation + entity.render_y_offset - (entity.anchor_offset_y * current_scale)`) so `moving_image` obeys the exact same contract as `animated_sprite` and `Player`.
  - `EntitySpriteRenderer._draw_vector_fallback()`:
    - `cy = entity.y + scaled_radius + entity.elevation + entity.render_y_offset`.
  - `SceneTransitionCoordinator` (`src/pacframework/presentation/coordinators/scene_coordinator.py`):
    - Apply `player.anchor_offset_y = float(scene_model.player.anchor_offset_y)` and `player.elevation = float(scene_model.player.elevation)` on every scene transition.
  - `pacdesigner` State & Commands:
    - `DocumentContext.update_drawing_properties(...)` and `DrawingMutator.update_drawing_properties(...)`: replace `ground_offset` with `anchor_offset_y: int | None = None` and `elevation: int | None = None`.
    - `UpdatePlayerPropertyCommand` (`src/pacdesigner/commands/scene_property_commands.py`): add `old_anchor_offset_y`/`new_anchor_offset_y` and `old_elevation`/`new_elevation`.
    - `UpdateEllipseMovementCommand` (`src/pacdesigner/commands/movement_commands.py`): replace `render_y_offset` / `render_y_offset_random` with `elevation_drift`.

- **Design Decisions & Patterns:**
  - **Shared Elevation Handle Submodule (`CDE-PYT-018` / `CDE-PYT-021`):** Extract a dedicated cohesive helper module `src/pacdesigner/canvaspane/elements/elevation_handle.py` encapsulating the vertical elevation stem, zoom-invariant draggable handle (active strictly when `elevation != 0`), vertical-axis drag constraint, Shift+Arrow/Arrow vertical nudging, and selection preservation (`P-CDE-QT6-016`). Both `DrawableElement` (`412 LOC`) and `PlayerCharacterElement` (`239 LOC`) compose this helper, avoiding code duplication and keeping both modules well under the 500 LOC green-zone ceiling.
  - **Anchor Point Semantics in `EditorPane`:** The ground anchor crosshair (`ground_y`) remains the sole translation handle for moving the object in `(x, y)` space; `anchor_offset_y` is adjusted strictly via the Inspector so no dual edit mode is needed.
  - **Ellipse Gizmo Coordination:** `EllipseMovementGizmo` receives `elevation: float` from the drawing model (replacing `render_y_offset`) to render the elevated orbit ring and drift band. Its altitude handle updates the drawing's `elevation` (via `DocumentContext.update_drawing_properties` / `UpdateDrawingPropertyCommand`) rather than mutating a movement-level offset, eliminating duplicate state.
  - **PySide6 Guidelines (`P-CDE-QT6-013..016`):** All new spinboxes use two-tier dispatch (preview on `valueChanged`, single atomic `QUndoCommand` on `editingFinished` with `_is_previewing` reentrancy guard), `shiboken6.isValid(self)` guards in `refresh()`, and `not widget.isHidden()` (never `.isVisible()`) in headless tests.
  - **External `pac-demo-project` Alignment (`C:\ieu\projects\pac-demo-project`):** WP6 directly migrates the sibling repository at `C:\ieu\projects\pac-demo-project` for both `TASK-336` schema renames (`ground_offset` / `render_y_offset` / `render_y_offset_random` -> `anchor_offset_y` / `elevation` / `elevation_drift`) and any pending `TASK-335` (`draw_shadow` default `False` / per-scene `player.draw_shadow`) updates, and commits the changes directly in `pac-demo-project` with a descriptive commit message.

- **Target Files & Work Packages:**
  - [x] **WP1: Existing Specification Constraint Alignment (Post-Review Spec Sync)**
    - Note: New constraints (`F-DSN-INSPECTOR-009-C-006`, `F-DSN-CANVAS-011-C-011`) and domain glossary terms (`Anchor Offset Y`, `Elevation`) were already authored upfront during `/review-task` (Spec-First). WP1 updates the existing `IMPLEMENTED` constraint descriptions in `FW-SCENE-RENDERING.md`, `FW-NAVIGATION-MOVEMENT.md`, `DSN-INSPECTOR.md`, and `DSN-CANVAS.md` alongside the implementation branch and runs `sync-spec-hashes` (flipping `DEFINED` -> `IMPLEMENTED` / `Tested: true` as WP2–WP5 land).
    - Docs: `docs/product/specs/fw/FW-SCENE-RENDERING.md`, `docs/product/specs/fw/FW-NAVIGATION-MOVEMENT.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`, `docs/product/specs/dsn/DSN-CANVAS.md`
    - Gate: `poetry run python -m tools.ase_compliance sync-spec-hashes` -> `git commit`
  - [x] **WP2: Framework Core Models, Layout Math, Drawables, Entities & Ellipse Controller**
    - Source: `src/pacframework/core/scene/drawings.py`, `src/pacframework/core/scene/models.py`, `src/pacframework/core/scene/entities.py`, `src/pacframework/core/scene/scene_manager.py`, `src/pacframework/presentation/coordinators/scene_coordinator.py`, `src/pacframework/core/navigation/controllers/base.py`, `src/pacframework/core/navigation/controllers/ellipse.py`, `src/pacframework/rendering/layout.py`, `src/pacframework/rendering/entity_sprite_renderer.py`, `src/pacframework/rendering/drawables/static_image.py`, `src/pacframework/rendering/drawables/animated_sprite.py`, `src/pacframework/rendering/drawables/moving_image.py`
    - Tests: `tests/functional/unit/pacframework/rendering/test_layout.py`, `tests/functional/unit/pacframework/core/scene/test_entities_render_y_offset.py`, `tests/functional/unit/pacframework/core/scene/test_scene_manager.py`, `tests/functional/unit/pacframework/core/scene/test_scene_manager_dynamic_hotspots.py`, `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py`, `tests/functional/unit/pacframework/core/navigation/controllers/test_ellipse.py`, `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`, `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`, `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`, `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`
    - Gate: Targeted pytest (`tests/functional/unit/pacframework/...`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Scene Designer State, Undo Commands & Property Inspectors**
    - Source: `src/pacdesigner/state/document_context.py`, `src/pacdesigner/state/drawing_mutator.py`, `src/pacdesigner/commands/scene_property_commands.py`, `src/pacdesigner/commands/movement_commands.py`, `src/pacdesigner/inspector/drawing_inspector.py`, `src/pacdesigner/inspector/drawing_visual_section.py`, `src/pacdesigner/inspector/player/player_inspector.py`, `src/pacdesigner/inspector/movement/ellipse_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`, `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`, `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`, `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py`, `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py`, `tests/functional/unit/pacdesigner/commands/test_movement_commands.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`, `tests/functional/unit/pacdesigner/state/test_scene_io.py`
    - Gate: Targeted pytest (`tests/functional/unit/pacdesigner/inspector/`, `commands/`, `state/`, `hierarchy/`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Scene Designer Canvas Elements, Shared Elevation Handle & Ellipse Gizmo**
    - Source: `src/pacdesigner/canvaspane/elements/elevation_handle.py` [NEW], `src/pacdesigner/canvaspane/elements/drawable_element.py`, `src/pacdesigner/canvaspane/elements/player_element.py`, `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py`, `src/pacdesigner/canvaspane/drawing/animated_drawing.py`, `src/pacdesigner/canvaspane/drawing/static_drawing.py`, `src/pacdesigner/canvaspane/registries/drawing_strategies.py`, `src/pacdesigner/canvaspane/registries/movement_strategies.py`, `src/pacdesigner/canvaspane/registries/registries.py`, `src/pacdesigner/canvaspane/projection/drawable_projection.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_elevation_handle.py` [NEW], `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`, `tests/functional/unit/pacdesigner/canvaspane/test_ellipse_movement_gizmo.py`, `tests/functional/unit/pacdesigner/canvaspane/test_movement_gizmos.py`, `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`, `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`, `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`, `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py`, `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_movement.py`
    - Gate: Targeted pytest (`tests/functional/unit/pacdesigner/canvaspane/`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: `demo_game` Migration, E2E Tests, Use Cases & `e2e_coverage.yaml` Sync**
    - Assets: `demo_game/assets/scenes/**/scene.yaml` (migrate `ground_offset`, `render_y_offset`, `render_y_offset_random` -> `anchor_offset_y`, `elevation`, `elevation_drift`)
    - Tests & Drivers: `tests/functional/e2e/pacdesigner/support/inspector_driver.py`, `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py`, `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py`, `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py`, `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`, `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py`
    - Docs: Affected `docs/product/usecases/{fw,dsn}/UC-*.md` and `docs/product/usecases/e2e_coverage.yaml`
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002 --rule DOC-SPC-006` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: User Documentation Sync & External `pac-demo-project` Migration**
    - Docs: `docs/user/framework/content-author/scene-schema-reference.md`, `docs/user/framework/content-author/scenes-and-rendering.md`, `docs/user/framework/content-author/navigation-and-movement.md`, `docs/user/designer/canvas-and-manipulation.md`, `docs/user/designer/property-inspectors.md`
    - External Project (`C:\ieu\projects\pac-demo-project`): Directly audit and migrate all scenes in `C:\ieu\projects\pac-demo-project` for `TASK-336` (`anchor_offset_y`, `elevation`, `elevation_drift`) AND verify/apply any pending `TASK-335` (`draw_shadow` default `False` / per-scene `player.draw_shadow`) updates, then commit directly in `pac-demo-project` with a descriptive commit message.
    - Gate: `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP7: Compliance, Independent Read-Only Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/scene/drawings.py` | Source | 56 | +6 | Keep |
  | `src/pacframework/core/scene/models.py` | Source | 156 | +8 | Keep |
  | `src/pacframework/core/scene/entities.py` | Source | 392 | +10 | Keep |
  | `src/pacframework/core/scene/scene_manager.py` | Source | 328 | +4 | Keep |
  | `src/pacframework/presentation/coordinators/scene_coordinator.py` | Source | 147 | +6 | Keep |
  | `src/pacframework/core/navigation/controllers/base.py` | Source | 89 | -6 | Keep |
  | `src/pacframework/core/navigation/controllers/ellipse.py` | Source | 165 | -10 | Keep |
  | `src/pacframework/rendering/layout.py` | Source | 124 | +10 | Keep |
  | `src/pacframework/rendering/entity_sprite_renderer.py` | Source | 112 | +6 | Keep |
  | `src/pacframework/rendering/drawables/static_image.py` | Source | 118 | +6 | Keep |
  | `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 180 | -8 | Keep |
  | `src/pacframework/rendering/drawables/moving_image.py` | Source | 196 | -4 | Keep |
  | `src/pacdesigner/state/document_context.py` | Source | 558 | +4 | Advisory zone (>500 LOC); pass-through only, keep mutator logic in `drawing_mutator.py` |
  | `src/pacdesigner/state/drawing_mutator.py` | Source | 95 | +8 | Keep |
  | `src/pacdesigner/commands/scene_property_commands.py` | Source | 305 | +25 | Keep |
  | `src/pacdesigner/commands/movement_commands.py` | Source | 218 | -15 | Keep |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 359 | +6 | Keep |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 396 | +35 | Keep (stays ~431 LOC) |
  | `src/pacdesigner/inspector/player/player_inspector.py` | Source | 315 | +45 | Keep (stays ~360 LOC) |
  | `src/pacdesigner/inspector/movement/ellipse_section.py` | Source | 194 | -25 | Keep |
  | `src/pacdesigner/canvaspane/drawing/animated_drawing.py` | Source | 169 | +10 | Keep |
  | `src/pacdesigner/canvaspane/drawing/static_drawing.py` | Source | 142 | +10 | Keep |
  | `src/pacdesigner/canvaspane/elements/elevation_handle.py` | Source (NEW) | 0 | +140 | New shared helper extracted proactively to keep `DrawableElement` & `PlayerCharacterElement` < 500 LOC |
  | `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 412 | +30 | Keep (delegates elevation handle to `elevation_handle.py`, stays ~442 LOC) |
  | `src/pacdesigner/canvaspane/elements/player_element.py` | Source | 239 | +35 | Keep (delegates elevation handle to `elevation_handle.py`, stays ~274 LOC) |
  | `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py` | Source | 234 | -15 | Keep |
  | `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | Source | 277 | +12 | Keep |
  | `src/pacdesigner/canvaspane/registries/movement_strategies.py` | Source | 57 | +2 | Keep |
  | `src/pacdesigner/canvaspane/registries/registries.py` | Source | 125 | +2 | Keep |
  | `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 77 | +8 | Keep |
  | `tests/functional/unit/pacframework/rendering/test_layout.py` | Test | 177 | +35 | Keep |
  | `tests/functional/unit/pacframework/core/scene/test_entities_render_y_offset.py` | Test | 24 | +30 | Keep |
  | `tests/functional/unit/pacframework/core/navigation/controllers/test_ellipse.py` | Test | 98 | +15 | Keep |
  | `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py` | Test | 35 | -5 | Keep |
  | `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py` | Test | 98 | +25 | Keep |
  | `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py` | Test | 60 | +20 | Keep |
  | `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py` | Test | 167 | +25 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_elevation_handle.py` | Test (NEW) | 0 | +120 | New mirrored unit test |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 276 | +35 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py` | Test | 155 | +35 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/test_ellipse_movement_gizmo.py` | Test | 107 | +10 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 152 | +35 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | Test | 109 | +35 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py` | Test | 73 | -10 | Keep |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | E2E Test | 183 | +25 | Keep |
  | `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py` | E2E Test | 222 | +35 | Keep |
  | `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py` | E2E Test | 58 | +15 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | E2E Test | 351 | +35 | Keep |
- **ADR Reference:** N/A (refines existing `FW-SCENE-RENDERING`, `FW-NAVIGATION-MOVEMENT`, `DSN-INSPECTOR`, and `DSN-CANVAS` specifications directly).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(No deviations required.)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework Core, Scene Models, Layout, Drawables & Ellipse Controller (`pacframework`)**
  - [MODIFY] [drawings.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/drawings.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/models.py)
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/scene_coordinator.py)
  - [MODIFY] [base.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/base.py)
  - [MODIFY] [ellipse.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/ellipse.py)
  - [MODIFY] [layout.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/layout.py)
  - [MODIFY] [entity_sprite_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/entity_sprite_renderer.py)
  - [MODIFY] [static_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/static_image.py)
  - [MODIFY] [animated_sprite.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py)
  - [MODIFY] [moving_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/moving_image.py)
- [x] **Component: Scene Designer State, Undo Commands & Property Inspectors (`pacdesigner`)**
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
  - [MODIFY] [drawing_mutator.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/drawing_mutator.py)
  - [MODIFY] [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py)
  - [MODIFY] [scene_property_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/scene_property_commands.py)
  - [MODIFY] [movement_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/movement_commands.py)
  - [MODIFY] [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py)
  - [MODIFY] [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py)
  - [MODIFY] [player_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/player_inspector.py)
  - [MODIFY] [ellipse_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/ellipse_section.py)
- [x] **Component: Scene Designer Canvas, Shared Elevation Handle & Ellipse Gizmo (`pacdesigner`)**
  - [NEW] [elevation_handle.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/elevation_handle.py)
  - [MODIFY] [drawable_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py)
  - [MODIFY] [player_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/player_element.py)
  - [MODIFY] [ellipse_movement_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/ellipse_movement_gizmo.py)
  - [MODIFY] [protocols.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/protocols.py)
  - [MODIFY] [animated_drawing.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/animated_drawing.py)
  - [MODIFY] [static_drawing.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/static_drawing.py)
  - [MODIFY] [drawable_projection.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/drawable_projection.py)
  - [MODIFY] [drawing_strategies.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/drawing_strategies.py)
  - [MODIFY] [movement_strategies.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/movement_strategies.py)
  - [MODIFY] [registries.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/registries.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_elevation_handle.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_elevation_handle.py)
  - [MODIFY] Framework unit tests (`test_layout.py`, `test_entities_render_y_offset.py`, `test_drawings.py`, `test_drawings_perspective_scaling.py`, `test_scene_manager.py`, `test_scene_manager_dynamic_hotspots.py`, `test_base.py`, `test_ellipse.py`, `test_static_image.py`, `test_animated_sprite.py`, `test_moving_image.py`, `test_player.py`, `test_scene_coordinator.py`, `test_scene_section.py`)
  - [MODIFY] Designer unit tests (`test_drawing_inspector.py`, `test_drawing_visual_section.py`, `test_player_inspector.py`, `test_ellipse_section.py`, `test_registry.py`, `test_movement_commands.py`, `test_scene_tree_model.py`, `test_scene_io.py`, `test_animated_drawing.py`, `test_static_drawing.py`, `test_drawable_element.py`, `test_player_element.py`, `test_ellipse_movement_gizmo.py`, `test_movement_gizmos.py`, `test_projection_builder.py`, `test_drawable_projection.py`, `test_registries.py`, `test_editor_pane_movement.py`)
- [x] **Integration & E2E Tests**
  - [MODIFY] `test_scene_transition_flow.py`, `inspector_driver.py`, `test_e2e_inspector_drawables_and_components.py`, `test_e2e_canvas_pins_and_gizmos.py`, `test_e2e_fw_navigation_and_movement.py`, `test_e2e_fw_scene_rendering.py`

### 3. Execution Log / Notes
- **WP1:** Created feature branch `feat/task-336-anchor-offset-and-elevation`, activated `TASK-336`, aligned existing constraint descriptions across `FW-SCENE-RENDERING.md`, `FW-NAVIGATION-MOVEMENT.md`, `DSN-INSPECTOR.md`, and `DSN-CANVAS.md`, and synchronized 10 spec hashes via `sync-spec-hashes`.
- **WP2:** Implemented `anchor_offset_y` and `elevation` across `DrawingBaseModel`, `PlayerSceneModel`, `Entity`/`MovingEntity`/`PlayerCharacterEntity`, `SceneManager`, `SceneTransitionCoordinator`, `calculate_entity_sprite_rect`, `EntitySpriteRenderer`, `StaticImageDrawable`, `AnimatedSpriteDrawable`, `MovingImageDrawable`, and simplified `EllipseMovementConfig`/`EllipseMovementController` to `elevation_drift`. Verified 90 targeted `pacframework` unit tests pass, Ruff clean, Pyright `src/pacframework/` 0 errors.
- **WP3:** Updated `DocumentContext`, `DrawingMutator`, `UpdateDrawingVerticalOffsetsCommand`, `UpdatePlayerPropertyCommand`, `ModifyEllipseGeometryCommand`, `DrawingVisualSection`, `DrawingInspector`, `PlayerInspector`, and `EllipseMovementSection` with two-tier spinner dispatch (`P-CDE-QT6-013`) and atomic undo/redo. Flipped `F-DSN-INSPECTOR-009-C-006` to `IMPLEMENTED`/`true`. Verified all WP3 designer unit tests and Ruff pass.
- **WP4:** Created shared `ElevationHandle` helper (`elevation_handle.py`) with mirrored unit tests (`test_elevation_handle.py`), wired into `DrawableElement` and `PlayerCharacterElement` with `ELEVATION_HANDLE_INDEX` selection preservation (`P-CDE-QT6-016`), updated `Drawing` protocol, `AnimatedDrawing`, `StaticDrawing`, `drawing_strategies.py`, `movement_strategies.py`, `registries.py`, `drawable_projection.py`, and `EllipseMovementGizmo` (delegating elevation edits to `UpdateDrawingVerticalOffsetsCommand`). Flipped `F-DSN-CANVAS-011-C-011` to `IMPLEMENTED`/`true`. Verified 147 canvaspane unit tests pass, Ruff clean, Pyright `src/` 0 errors.
- **WP5:** Migrated all `demo_game` scenes (`room_alley`, `room_street`, `room_wide_street`, `room_wild_west`) to `anchor_offset_y`, `elevation`, and `elevation_drift`; updated designer/framework E2E tests, `inspector_driver.py`, 5 `@pytest.mark.constraint` marker hashes, and both `e2e_coverage.yaml` manifests; synced `docstring_audit_cache.json` (1207 symbols). Verified 7 designer E2E tests pass and `DOC-SPC-002`/`DOC-SPC-006` report 0 errors.
- **WP6:** Updated user documentation (`scene-schema-reference.md`, `scenes-and-rendering.md`, `navigation-and-movement.md`, `property-inspectors.md`, `canvas-and-manipulation.md`, `art-bible-and-assets.md`) and migrated & committed external `pac-demo-project` (`deadwood_street/scene.yaml` and `doc/00_concept/references/wild_west/scene.yaml`; verified `TASK-335` `draw_shadow: false` default already satisfied).
- **WP7 (Independent Audit):** Read-only `research` subagent (`7aa278c6-96d9-42ad-a581-b7a0804ef046`) audited all changed files against Section I (`WHAT`), Spec Traceability Matrix, specs, and user docs — Verdict: **PASS** (0 blocking findings).
- **WP7 (QA Gate):** Full `poetry run python run_qa.py` executed in active desktop OpenGL session — **15/15 checks PASS** (110.18s elapsed). All unit, functional, E2E (Scene Designer & Framework), compliance, tools, scripts, skills, Ruff, Pyright, and Demo Game checks passed with ≥90% coverage.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Static Preflight (`run_qa.py --preflight`):** 8/8 PASS (Ruff Format/Lint, Pyright, ASE Static Compliance, Docstring Audit Cache).
- [x] **Full Monolithic QA Gate (`poetry run python run_qa.py`):** 15/15 PASS (110.18s elapsed).

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (110.18s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.64s)
  [PASS]  Ruff Lint Check (Framework) (0.68s)
  [PASS]  Pyright Type Check (Framework) (52.06s)
  [PASS]  ASE Static Compliance Check (55.05s)
  [PASS]  Pytest Functional (Framework) (72.11s)
  [PASS]  Pytest E2E (Scene Designer) (20.22s)
  [PASS]  Pytest E2E (Framework) (14.28s)
  [PASS]  Pytest Tools (57.73s)
  [PASS]  Pytest Repository Scripts (19.99s)
  [PASS]  Pytest Agent Skills (58.01s)
  [PASS]  Ruff Format Check (Demo Game) (0.31s)
  [PASS]  Ruff Lint Check (Demo Game) (0.36s)
  [PASS]  Pyright Type Check (Demo Game) (8.07s)
  [PASS]  Pytest Functional (Demo Game) (21.64s)
  [PASS]  Pytest Compliance (Demo Game) (16.61s)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 101 agent steps
- **Phases (Tools & Turns):** Prep: 12 tools (1 user turns) | Impl: 315 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 32 calls (before first code edit) | Prep Orient: 12 calls
- **Total Tool Invocations:** 327
- **Top Tools:** `read_file`: 120 (36.7%), `edit_file`: 120 (36.7%), `run_command`: 39 (11.9%), `update_focus`: 35 (10.7%), `update_steps`: 8 (2.4%)
- **Code Churn:** +3554 / -2578 lines (Net: +976, Total: 6132 across 90 files)
- **Read-to-Write Ratio:** 1.10 | **AST-to-View Ratio:** 0.02 | **Targeted Inspection Ratio:** 0.03

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `drawing_visual_section.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py`
  - `drawable_element.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py`
  - `player_inspector.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/player_inspector.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'drawing_visual_section.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'drawable_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'player_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (32 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (13 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-336-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

