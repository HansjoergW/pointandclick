---
id: TASK-276
title: Enforce Discrete PixelPoint and Integer Coordinates for Scene Authoring
type: task
status: planned
task_type: REFACTORING
description: "Task TASK-276: Enforce Discrete PixelPoint and Integer Coordinates for Scene Authoring."
tags: [task, refactoring]
---

# TASK-276: Enforce Discrete PixelPoint and Integer Coordinates for Scene Authoring

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Domain Rule: [domain_rules.md](../../../domain/domain_rules.md) (`DR-007`: Discrete Authoring Pixel Grid vs. Continuous Runtime Simulation)
  - Domain Glossary: [glossary.md](../../../domain/glossary.md) (`Point`, `PixelPoint`, `PixelPolygon`, `PixelBoundingBox`)
  - Specification: [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-006-C-001`)
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `c78688d8-2a3a-412c-adeb-1c8a40bcf349`
  - **Implementation Conversation ID:** `c78688d8-2a3a-412c-adeb-1c8a40bcf349`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-276-thoughts.md](../../../scratch/TASK-276-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-276-preparation-logs.zip](./TASK-276-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-276-logs.zip](./TASK-276-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-276-retro-logs.zip](./TASK-276-retro-logs.zip) (Optional)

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
Separate discrete authoring pixel coordinates from continuous runtime simulation coordinates per `DR-007` (Variant B1): introduce integer-backed `PixelPoint`, `PixelPolygon`, and `PixelBoundingBox` Value Objects alongside integer scalar pixel fields across declarative scene/controller/drawable Pydantic models, while keeping `Point(x: float, y: float)` strictly for continuous runtime math (kinematics, interpolation, pathfinding, camera scrolling). Align Scene Designer (`pacdesigner`) inspectors to use `QSpinBox` for all discrete pixel fields, snap canvas gizmo drags to whole pixels, and remove float-stripping serialization workarounds in `SceneIO`.

### 2. Functional & Technical Acceptance Criteria
- [x] `PixelPoint(x: int, y: int)`, `PixelPolygon`, and `PixelBoundingBox` exist in `pacframework.core.navigation.geometry` with standard Pydantic v2 integer validation (coercing whole-number floats like `65.0` → `65`, rejecting fractional floats like `12.5` and `bool` with `ValidationError`), list/tuple coercion (`[x, y]`), and explicit conversion helpers (`to_point() -> Point`, `PixelPoint.from_point(point=...) -> PixelPoint`). *(Proactively extracted to `pacframework.core.navigation.pixel_geometry` and re-exported from `pacframework.core.navigation` per `CDE-PYT-018`.)*
- [x] All declarative scene, interaction, controller (`BaseMovementConfig`, `Destination`, `Ellipse`, `Patrol`, `Stationary`), audio emitter (`AudioEmitterModel`), cutscene (`CutsceneStepWalkTo`), and drawable Pydantic models enforce `int` / `PixelPoint` / `PixelPolygon` / `PixelBoundingBox` for every discrete virtual-pixel property listed in `DR-007`, while keeping continuous/dimensionless/time-based properties (`scale`, `scale_near`, `scale_far`, `scroll_factor_x`, `scroll_factor_y`, `speed`, `volume`, `fade_in_sec`, `fade_out_sec`, `fps`, `zoom`, `duration`) as `float`.
- [x] Runtime entities, movement controllers, pathfinding, and camera systems continue operating on continuous `float` / `Point` coordinates with lossless conversion from declarative `PixelPoint` definitions.
- [x] All Scene Designer Inspector widgets (`pacdesigner.inspector`) expose `QSpinBox` for every discrete pixel field (preserving two-tier dispatch `valueChanged` preview + `editingFinished` atomic `QUndoCommand` per `LL-IMP-009` and Shiboken lifecycle guards per `LL-IMP-019`) and keep `QDoubleSpinBox` exclusively for continuous float fields (`scale*`, `scroll_factor*`, `speed`, `volume`, `fade*`, `fps`).
- [x] All Scene Designer canvas drag and direct-manipulation handlers (`pacdesigner.canvaspane`) snap mouse-projected coordinates via `round()` to integer `PixelPoint` / `int` values so canvas edits never emit fractional pixel coordinates.
- [x] `SceneIO` serializes integer pixel coordinates cleanly without float-to-int coercion hacks, and all `demo_game/assets/data/scenes/*.yaml` files validate cleanly with integer values for discrete pixel fields.
- [x] `DSN-INSPECTOR.md` (`F-DSN-INSPECTOR-006-C-001`) status/hash and corresponding pytest `@pytest.mark.spec` markers are synchronized (`DOC-SPC-002` passes with zero drift), and `poetry run python run_qa.py` passes with >=90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Behavior-Preservation Invariants
- Runtime gameplay physics, A* pathfinding, visibility-graph routing, smooth sub-pixel entity movement (`Entity.x`, `Entity.y`, `speed`), perspective scale interpolation, and camera scrolling remain 100% floating-point and visually/behaviorally identical for existing integer-authored scenes.
- All existing YAML scene files in `demo_game/assets/data/scenes/` load and render identically (whole-number YAML floats like `65.0` are normalized to `65` in `demo_game` assets in WP4).
- All Scene Designer undo/redo commands remain atomic (`QUndoStack`), with live visual preview during spinner interaction (`LL-IMP-009`) and `Ctrl+Z` focus-safe commit (`TASK-272`).

- **Data Model Changes:**
  - **New Value Objects (`src/pacframework/core/navigation/geometry.py`):**
    - `PixelPoint(BaseModel)`: `x: int = 0`, `y: int = 0`; rejects fractional floats (e.g. `12.5` raises `ValidationError`), coerces `[x, y]` / `(x, y)` integer sequences; provides `to_tuple() -> tuple[int, int]`, `to_point() -> Point`, `from_point(*, point: Point) -> PixelPoint` (using `round()`), `__add__`, `__sub__`.
    - `PixelPolygon(BaseModel)`: `vertices: list[PixelPoint]`; coerces list of `[x, y]` pairs; provides `to_polygon() -> Polygon` and `to_tuples() -> list[tuple[int, int]]` / `to_float_tuples() -> list[tuple[float, float]]`.
    - `PixelBoundingBox(BaseModel)`: `bottom_left: PixelPoint`, `top_right: PixelPoint`; provides `width: int`, `height: int`, `to_bounding_box() -> BoundingBox`, `to_obstacle_polygon(...)`.
    - `Point(BaseModel)`, `Dimension(BaseModel)`, `Polygon(BaseModel)`, `BoundingBox(BaseModel)` remain `float`-backed for runtime geometry, pathfinding, and rendering math.
  - **Declarative Scene & Component Model Field Updates:**
    | Module | Model | Field(s) | Old Type | New Type | Unchanged `float` Fields |
    | :--- | :--- | :--- | :--- | :--- | :--- |
    | `core/scene/models.py` | `PlayerSceneModel` | `start_point`, `walkbox` | `Point \| None`, `Polygon` | `PixelPoint \| None`, `PixelPolygon` | — |
    | `core/scene/models.py` | `SceneryLayerModel` | `offset_x`, `offset_y` | `float` | `int` | `scroll_factor_x`, `scroll_factor_y` |
    | `core/interactions/models.py` | `EntranceModel` | `position` | `Point` | `PixelPoint` | — |
    | `core/interactions/models.py` | `HotspotModel` / `EmbeddedHotspotModel` | `polygon`, `walk_to` | `Polygon \| None`, `Point \| None` | `PixelPolygon \| None`, `PixelPoint \| None` | — |
    | `core/scene/drawings.py` | `DrawingBaseModel` | `drawbox`, `obstacle_depth_y`, `obstacle_width` | `BoundingBox \| None`, `float`, `float \| None` | `PixelBoundingBox \| None`, `int`, `int \| None` | (`ground_offset` already `int`) |
    | `core/scene/drawings.py` | `PerspectiveScalingModel` | `y_near`, `y_far` | `float` | `int` | `scale_near`, `scale_far` |
    | `core/navigation/controllers/base.py` | `BaseMovementConfig` | `render_y_offset` | `float` | `int` | — |
    | `core/navigation/controllers/destination.py` | `DestinationMovementConfig` | `target` | `Point \| None` | `PixelPoint \| None` | — |
    | `core/navigation/controllers/ellipse.py` | `EllipseMovementConfig` | `center`, `radius_x`, `radius_y`, `render_y_offset`, `render_y_offset_random`, `y_random_max` | `Point`, `float` | `PixelPoint`, `int` | — |
    | `core/navigation/controllers/patrol.py` | `PatrolMovementConfig` | `waypoints` | `list[Point]` | `list[PixelPoint]` | — |
    | `core/navigation/controllers/stationary.py` | `StationaryMovementConfig` | `position` | `Point` | `PixelPoint` | `fps` |
    | `core/audio/models.py` | `AudioEmitterModel` | `position`, `min_distance`, `max_distance` | `Point \| None`, `float` | `PixelPoint \| None`, `int` | `volume` (`AudioEmitterStateModel` stays runtime `Point`/`float`) |
    | `core/narrative/cutscenes/models.py` | `CutsceneStepWalkTo` | `position`, `offset` | `Point \| None` | `PixelPoint \| None` | (`CameraZoom.zoom`/`duration` stay `float`) |
    | `rendering/drawables/moving_image.py` | `MovingImageDrawingModel` | `width`, `height`, `render_y_offset` | `float` | `int` | `scale`, `speed` |
    | `rendering/drawables/animated_sprite.py` | `AnimatedSpriteDrawingModel` | `render_y_offset` | `float` | `int` | `scale`, `speed` |
    | `rendering/drawables/static_image.py` | `StaticImageDrawingModel` | `drawbox` | `BoundingBox \| None` | `PixelBoundingBox \| None` | — |

- **Interface & API Changes:**
  - `CoordinateListAdapterProtocol` (`pacdesigner/inspector/coordinate_list_widget.py` & `polygon_adapters.py`): coordinate tuples and getters/setters change from `tuple[float, float]` / `list[tuple[float, float]]` to `tuple[int, int]` / `list[tuple[int, int]]`.
  - `pacdesigner/commands/` (`vertex_commands.py`, `drawing_commands.py`, `drawing_perspective_commands.py`, `hotspot_commands.py`, `layer_commands.py`, `movement_commands.py`, `scene_property_commands.py`): pixel coordinate and scalar pixel property parameters change from `Point` / `Polygon` / `BoundingBox` / `float` to `PixelPoint` / `PixelPolygon` / `PixelBoundingBox` / `int`.
  - `DocumentContext` & `DrawingMutator` (`pacdesigner/state/`): update drawbox and coordinate mutation signatures to `PixelPoint` / `PixelBoundingBox` / `int`.
  - `StaticImageRenderer.draw_texture` (`pacframework/rendering/static_image_renderer.py`): accepts `PixelBoundingBox | BoundingBox` (or `PixelBoundingBox` if solely used for static scene drawboxes; verify callers via `ast_get_callers` during WP1).

- **Design Decisions & Patterns:**
  - **Strict Boundary Conversion:** Authoring models store `PixelPoint` / `PixelPolygon` / `PixelBoundingBox` (`int`). Runtime consumers (`SceneManager`, `Entity`, `Pathfinding`, movement controllers) convert via `.to_point()` / `.to_polygon()` / `float(...)` at runtime initialization; canvas gizmos convert dragged `QPointF` / `Point` via `PixelPoint.from_point(...)` / `round(...)` at commit and drag preview.
  - **Pydantic Integer Validation Policy:** `PixelPoint` and integer pixel fields use standard Pydantic v2 `int` semantics: whole-number floats (e.g. `65.0`) coerce cleanly to `int` (`65`), while fractional floats (e.g. `12.5`) and `bool` values raise `ValidationError` (no silent truncation). In `PixelPoint.validate_before`, list/tuple coercion (`[x, y]`) preserves raw values so Pydantic enforces integer validation without calling `int()` truncation.
  - **Qt Inspector Compliance (`CDE-QT6`, `LL-IMP-009`, `LL-IMP-019`):**
    - Replace `QDoubleSpinBox` with `QSpinBox` for all discrete pixel fields across 12 inspector widgets.
    - Keep `QDoubleSpinBox` for `scale`, `scale_near`, `scale_far`, `scroll_factor_x`, `scroll_factor_y`, `speed`, `volume`, `fade_in_sec`, `fade_out_sec`, `fps`.
    - Preserve two-tier dispatch (`valueChanged` preview + `editingFinished` atomic `QUndoCommand`), keyword-only slot signatures (`CDE-QT6-008`), and `shiboken6.isValid(...)` guards (`LL-IMP-019`).
  - **YAML Serialization Cleanup:** Simplify `SceneIO._transform_coordinates_to_flow` (`src/pacdesigner/state/scene_io.py`) by removing float-to-int `.is_integer()` workarounds where integer `PixelPoint` fields are already `int`.

- **Declarative Overrides & Behavior Suppression:** None.

- **Target Files & Work Packages:**
  - [x] **WP1: Core Geometry Value Objects & Declarative Scene/Controller/Drawable Models (`pacframework`)**
    - Source:
      - `src/pacframework/core/navigation/geometry.py` (`PixelPoint`, `PixelPolygon`, `PixelBoundingBox`)
      - `src/pacframework/core/scene/models.py`
      - `src/pacframework/core/scene/drawings.py`
      - `src/pacframework/core/interactions/models.py`
      - `src/pacframework/core/navigation/controllers/base.py`, `destination.py`, `ellipse.py`, `patrol.py`, `stationary.py`
      - `src/pacframework/core/audio/models.py`
      - `src/pacframework/core/narrative/cutscenes/models.py`
      - `src/pacframework/rendering/drawables/moving_image.py`, `animated_sprite.py`, `static_image.py`
      - Runtime consumers needing `.to_point()` / `.to_polygon()` adaptation (`src/pacframework/core/scene/scene_manager.py`, `src/pacframework/rendering/static_image_renderer.py`, `src/pacframework/core/navigation/pathfinding.py` — verify all callers via `ast_get_callers`).
    - Tests:
      - `tests/functional/unit/pacframework/core/navigation/test_geometry.py` (new tests for `PixelPoint`, `PixelPolygon`, `PixelBoundingBox`, strict float rejection, `.to_point()` / `.from_point()`)
      - Affected unit tests under `tests/functional/unit/pacframework/` (`test_drawings.py`, `test_scene_manager_dynamic_hotspots.py`, `test_moving_image.py`, `test_static_image.py`, `test_static_image_renderer.py`, `test_scene_section.py`, controller tests).
    - Gate: Targeted pytest on `tests/functional/unit/pacframework/` + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP2: Scene Designer State, YAML IO, Undo Commands & Canvas Pixel Snapping (`pacdesigner`)**
    - Source:
      - `src/pacdesigner/state/scene_io.py`, `document_context.py`, `drawing_mutator.py`
      - `src/pacdesigner/commands/vertex_commands.py`, `drawing_commands.py`, `drawing_perspective_commands.py`, `hotspot_commands.py`, `layer_commands.py`, `movement_commands.py`, `scene_property_commands.py`
      - `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py`, `movement_gizmos.py`, `projection_builder.py`
      - `src/pacdesigner/canvaspane/elements/navigation_element.py`, `walkbox_element.py`, `hotspot_element.py`, `drawable_element.py`
      - `src/pacdesigner/canvaspane/drawing/static_drawing.py`, `animated_drawing.py`
      - `src/pacdesigner/canvaspane/registries/drawing_strategies.py`
      - `src/pacdesigner/hierarchy/add_drawing_dialog.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/state/test_scene_io.py`
      - `tests/functional/unit/pacdesigner/commands/` (`test_vertex_commands.py`, `test_drawing_commands.py`, `test_hotspot_commands.py`, `test_movement_commands.py`, `test_layer_commands.py`, `test_scene_property_commands.py`)
      - `tests/functional/unit/pacdesigner/canvaspane/` (verify integer pixel snapping on drags and `PixelPoint`/`PixelBoundingBox` projection).
    - Gate: Targeted pytest on `tests/functional/unit/pacdesigner/state/`, `commands/`, `canvaspane/` + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP3: Scene Designer Inspector Widgets (`QDoubleSpinBox` → `QSpinBox`) & Spec Sync**
    - Source:
      - `src/pacdesigner/inspector/coordinate_list_widget.py`, `polygon_adapters.py`
      - `src/pacdesigner/inspector/drawing_visual_section.py`, `drawing_inspector.py`, `drawing_perspective_section.py`
      - `src/pacdesigner/inspector/hotspot_inspector.py`, `hotspot/embedded_hotspot_section.py`
      - `src/pacdesigner/inspector/layer_inspector.py`
      - `src/pacdesigner/inspector/movement/ellipse_section.py`, `patrol_section.py`
      - `src/pacdesigner/inspector/player/player_inspector.py`, `entrances_inspector.py`, `entrance_detail_inspector.py`
    - Docs/Spec:
      - `docs/product/specs/dsn/DSN-INSPECTOR.md`: mark `F-DSN-INSPECTOR-006-C-001` as `IMPLEMENTED` / `tested: true` and synchronize its constraint hash.
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` (update `QDoubleSpinBox` assertions to `QSpinBox` and sync `@pytest.mark.spec("F-DSN-INSPECTOR-006-C-001", hash="1b1d8")`)
      - `[NEW]` `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py` (verify `QSpinBox` walk-to coordinates and atomic undo)
      - `[NEW]` `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py` (verify `QSpinBox` center, radii, altitude, and drift)
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`, `test_drawing_inspector.py`, `test_drawing_perspective_section.py`, `test_layer_inspector.py`, `hotspot/test_embedded_hotspot_section.py`, `movement/test_patrol_adapter.py`, `movement/test_patrol_section.py`, `movement/test_registry.py`, `player/test_player_inspector.py`, `player/test_entrances_inspector.py`, `player/test_entrance_detail_inspector.py`
      - `tests/functional/e2e/pacdesigner/` (verify E2E scenarios with `QSpinBox`).
    - Gate: Targeted pytest on `tests/functional/unit/pacdesigner/inspector/` & `tests/functional/e2e/pacdesigner/` + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP4: Demo Game Scene Data Normalization, Index Sync & Full QA Gate**
    - Assets:
      - `demo_game/assets/data/scenes/room_street.yaml` (normalize whole-number floats on discrete pixel fields: `y_near: 65`, `y_far: 110`, `render_y_offset_random: 20`; keep `speed`, `scale*`, `volume`, `fade_in_sec`, `zoom`, `duration` as floats)
      - Verify `room_alley.yaml`, `room_wide_street.yaml`, and all other demo scenes load cleanly via `SceneIO.load_scene()`.
    - Verification:
      - `poetry run python -m tools.indexing`
      - `poetry run python run_qa.py` (Full monolithic QA gate including Ruff, Pyright, Compliance `DOC-SPC-002`, Unit/Integration/E2E tests, and >=90% coverage)
      - Independent read-only subagent audit against `DR-007` and `DSN-INSPECTOR.md`.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/navigation/geometry.py` | Source | 361 | +110 | Keep (~471 LOC, <500; if >500 split `pixel_geometry.py`) |
  | `src/pacframework/core/scene/drawings.py` | Source | 43 | +5 | Keep |
  | `src/pacframework/core/scene/models.py` | Source | 129 | +5 | Keep |
  | `src/pacframework/core/interactions/models.py` | Source | 83 | +5 | Keep |
  | `src/pacframework/core/audio/models.py` | Source | 102 | +5 | Keep |
  | `src/pacframework/core/narrative/cutscenes/models.py` | Source | 128 | +5 | Keep |
  | `src/pacframework/core/navigation/controllers/base.py` | Source | 117 | +5 | Keep |
  | `src/pacframework/core/navigation/controllers/destination.py` | Source | 158 | +5 | Keep |
  | `src/pacframework/core/navigation/controllers/ellipse.py` | Source | 201 | +5 | Keep |
  | `src/pacframework/core/navigation/controllers/patrol.py` | Source | 146 | +5 | Keep |
  | `src/pacframework/core/navigation/controllers/stationary.py` | Source | 80 | +5 | Keep |
  | `src/pacframework/rendering/drawables/moving_image.py` | Source | 182 | +5 | Keep |
  | `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 193 | +5 | Keep |
  | `src/pacdesigner/inspector/coordinate_list_widget.py` | Source | 384 | 0 | Keep |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 321 | 0 | Keep |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 377 | 0 | Keep |
  | `src/pacdesigner/inspector/drawing_perspective_section.py` | Source | 179 | 0 | Keep |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 165 | 0 | Keep |
  | `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` | Source | 110 | 0 | Keep |
  | `src/pacdesigner/inspector/layer_inspector.py` | Source | 167 | 0 | Keep |
  | `src/pacdesigner/inspector/polygon_adapters.py` | Source | 217 | 0 | Keep |
  | `src/pacdesigner/inspector/movement/ellipse_section.py` | Source | 209 | 0 | Keep |
  | `src/pacdesigner/inspector/player/player_inspector.py` | Source | 177 | 0 | Keep |
  | `src/pacdesigner/inspector/player/entrances_inspector.py` | Source | 162 | 0 | Keep |
  | `src/pacdesigner/inspector/player/entrance_detail_inspector.py` | Source | 107 | 0 | Keep |
  | `src/pacdesigner/state/scene_io.py` | Source | 227 | -6 | Keep |
  | `src/pacdesigner/commands/vertex_commands.py` | Source | 383 | 0 | Keep |
  | `src/pacdesigner/commands/drawing_commands.py` | Source | 312 | 0 | Keep |
  | `src/pacdesigner/commands/drawing_perspective_commands.py` | Source | 75 | 0 | Keep |
  | `src/pacdesigner/commands/hotspot_commands.py` | Source | 232 | 0 | Keep |
  | `src/pacdesigner/commands/layer_commands.py` | Source | 148 | 0 | Keep |
  | `src/pacdesigner/commands/movement_commands.py` | Source | 302 | 0 | Keep |
  | `src/pacdesigner/commands/scene_property_commands.py` | Source | 267 | 0 | Keep |
  | `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py` | Source | 269 | +5 | Keep |
  | `src/pacdesigner/canvaspane/movement_gizmos.py` | Source | 271 | +5 | Keep |
  | `src/pacdesigner/canvaspane/elements/navigation_element.py` | Source | 267 | +5 | Keep |
  | `src/pacdesigner/canvaspane/elements/walkbox_element.py` | Source | 185 | +5 | Keep |
  | `src/pacdesigner/canvaspane/elements/hotspot_element.py` | Source | 352 | +5 | Keep |
  | `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 422 | +5 | Keep |
  | `tests/functional/unit/pacframework/core/navigation/test_geometry.py` | Test | 69 | +90 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` | Test | 312 | +10 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 142 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | Test | 140 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_perspective_section.py` | Test | 78 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py` | Test (NEW) | 0 | +65 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py` | Test (NEW) | 0 | +65 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py` | Test | 34 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | Test | 31 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/player/test_entrances_inspector.py` | Test | 55 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py` | Test | 78 | +5 | Keep |
  | `tests/functional/unit/pacdesigner/state/test_scene_io.py` | Test | 93 | +15 | Keep |

- **ADR Reference:** None (governed directly by Domain Rule `DR-007` in `docs/domain/domain_rules.md` and Domain Glossary `docs/domain/glossary.md`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
- **Deviation (Proactive Decomposition per `CDE-PYT-018`):** Created `src/pacframework/core/navigation/pixel_geometry.py` for `PixelPoint`, `PixelPolygon`, and `PixelBoundingBox` (re-exported from `pacframework.core.navigation`) rather than appending to `geometry.py`, keeping both modules well below the 500 LOC advisory threshold.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework Core Navigation & Declarative Models (`pacframework`)**
  - [NEW] [pixel_geometry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/pixel_geometry.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/__init__.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/models.py), [drawings.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/drawings.py), [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/interactions/models.py), [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/audio/models.py), [emitter.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/audio/emitter.py), [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/cutscenes/models.py), [cutscene_handlers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/registries/cutscene_handlers.py)
  - [MODIFY] `src/pacframework/core/navigation/controllers/{base,destination,ellipse,patrol,stationary}.py`
  - [MODIFY] `src/pacframework/rendering/drawables/{moving_image,animated_sprite,static_image}.py`
  - [MODIFY] [scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/scene_coordinator.py), [scene_debug_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/scene_debug_renderer.py), [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/scene_section.py)
- [x] **Component: Scene Designer State, Commands, Canvas & Hierarchy (`pacdesigner`)**
  - [MODIFY] `src/pacdesigner/state/{scene_io,document_context,drawing_mutator,geometry_mutator}.py`
  - [MODIFY] `src/pacdesigner/commands/{vertex,drawing,hotspot,movement,scene_property}_commands.py`
  - [MODIFY] `src/pacdesigner/canvaspane/{ellipse_movement_gizmo,movement_gizmos}.py`, `elements/{drawable,hotspot,navigation,player,walkbox}_element.py`, `drawing/{static,animated}_drawing.py`, `registries/drawing_strategies.py`
  - [MODIFY] `src/pacdesigner/hierarchy/{add_drawing_dialog,scene_tree_view}.py`
- [x] **Component: Scene Designer Inspectors (`pacdesigner.inspector`)**
  - [MODIFY] `src/pacdesigner/inspector/{coordinate_list_widget,polygon_adapters,drawing_inspector,drawing_visual_section,drawing_perspective_section,hotspot_inspector,layer_inspector}.py`
  - [MODIFY] `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`
  - [MODIFY] `src/pacdesigner/inspector/movement/{ellipse_section,patrol_adapter,stationary_section}.py`
  - [MODIFY] `src/pacdesigner/inspector/player/{player_inspector,entrances_inspector,entrance_detail_inspector}.py`
- [x] **Component: Demo Game Assets & Specs**
  - [MODIFY] [room_street.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_street.yaml), [room_wide_street.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_wide_street.yaml)
  - [MODIFY] [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md), [docstring_audit_cache.json](file:///c:/ieu/projects/pointAndClick/docs/engineering/compliance/docstring_audit_cache.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_pixel_geometry.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/navigation/test_pixel_geometry.py)
  - [NEW] [test_hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py)
  - [NEW] [test_ellipse_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py)
  - [MODIFY] Updated affected unit test suites across `tests/functional/unit/pacframework/` and `tests/functional/unit/pacdesigner/` to `PixelPoint`/`PixelPolygon`/`PixelBoundingBox`/`int` and `QSpinBox`.
- [x] **Integration & E2E Tests**
  - [MODIFY] [test_cutscene_orchestration_flow.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/core/narrative/test_cutscene_orchestration_flow.py)
  - [MODIFY] [test_e2e_movement_editing.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py)

### 3. Execution Log / Notes
- **WP1 completed (`e0414066`):** Created `src/pacframework/core/navigation/pixel_geometry.py` (`PixelPoint`, `PixelPolygon`, `PixelBoundingBox`) proactively to keep `geometry.py` under 500 LOC (`CDE-PYT-018`). Updated all declarative scene, interaction, controller, audio emitter, cutscene, and drawable models to `PixelPoint`/`PixelPolygon`/`PixelBoundingBox`/`int` per `DR-007` while keeping `speed`, `scale*`, `scroll_factor*`, audio, and runtime simulation as `float`/`Point`. Pyright `src/pacframework` = 0 errors; Ruff = clean; 516/516 `pacframework` unit tests passing (2 `SceneIO` tests in `test_preview_bootstrap.py` depend on WP2).
- **WP2 completed (`1f0dca66`):** Updated `pacdesigner` state (`scene_io.py`, `document_context.py`, `drawing_mutator.py`, `geometry_mutator.py`), all undo commands (`vertex_commands.py`, `drawing_commands.py`, `hotspot_commands.py`, `movement_commands.py`, `scene_property_commands.py`), canvas elements/gizmos (`drawable_element.py`, `hotspot_element.py`, `walkbox_element.py`, `navigation_element.py`, `player_element.py`, `ellipse_movement_gizmo.py`, `movement_gizmos.py`, `drawing_strategies.py`, `static_drawing.py`, `animated_drawing.py`), and hierarchy dialogs (`add_drawing_dialog.py`, `scene_tree_view.py`) to `PixelPoint`/`PixelPolygon`/`PixelBoundingBox`/`int` with `round()` pixel snapping on drags and nudges. Pyright = 0 errors; Ruff = clean; 184/184 WP2 + preview bootstrap tests passing.
- **WP3 completed (`1ceb4df8`):** Switched all discrete virtual-pixel inspector spinboxes across `src/pacdesigner/inspector/` (`CoordinateListWidget`, `DrawingVisualSection`, `DrawingInspector`, `DrawingPerspectiveSection`, `HotspotInspector`, `EmbeddedHotspotSection`, `LayerInspector`, `EllipseMovementSection`, `PatrolWaypointsAdapter`, `StationaryMovementSection`, `PlayerInspector`, `EntrancesInspector`, `EntranceDetailInspector`) from `QDoubleSpinBox` to `QSpinBox` and `PixelPoint`/`int` while preserving `QDoubleSpinBox` for continuous fields (`scale`, `scale_near`, `scale_far`, `scroll_factor_x/y`, `speed`, `fps`, audio). Added new mirrored unit tests (`test_hotspot_inspector.py`, `movement/test_ellipse_section.py`), updated all affected inspector/app/preview/E2E/integration tests, and synced `DSN-INSPECTOR.md` (`F-DSN-INSPECTOR-006-C-001` → `IMPLEMENTED` / `true`, hash `1b1d8`). Verified: 322/322 `pacdesigner` unit+E2E+integration tests passing; `run_qa.py --preflight` 7/7 checks passing (0 Pyright errors across `src/` and `tests/`).
- **WP4 completed:** Normalized whole-number float pixel fields in `demo_game/assets/data/scenes/room_street.yaml` (`y_near`, `y_far`, `render_y_offset_random`) and `room_wide_street.yaml` (`min_distance`, `max_distance` per audit note). Verified all 4 demo scenes load cleanly via `SceneIO.load_scene()`, ran `poetry run python -m tools.indexing`, synced `docstring_audit_cache.json` (13/13 docstrings passed), and passed full `poetry run python run_qa.py` (14/14 checks).
- **Independent Read-Only Subagent Audit (`Refactoring Invariant Auditor`, `e2354558-a949-4c96-a55d-688cb7d4be0d`):** Verdict **PASS WITH NOTES** — confirmed 100% alignment with `DR-007`, `DSN-INSPECTOR.md` (`F-DSN-INSPECTOR-006-C-001`), runtime `float`/`Point` preservation, `QSpinBox`/`QDoubleSpinBox` split, canvas `round()` snapping, and zero weakened test assertions. Audit note on whole-number floats in `room_wide_street.yaml` (`min_distance`/`max_distance`) resolved before final QA run.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit, Integration, E2E & Compliance Tests:** `poetry run python run_qa.py` — 14/14 suites PASS
- [x] **Static Code Analysis (Linting/Formatting/Typing):** Ruff Format, Ruff Lint, Pyright, ASE Static Compliance — PASS

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Existing test suite passes without relaxed assertions (behavior preserved)
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (58.80s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.29s)
  [PASS]  Ruff Lint Check (Framework) (0.30s)
  [PASS]  Pyright Type Check (Framework) (32.83s)
  [PASS]  ASE Static Compliance Check (25.97s)
  [PASS]  Pytest Functional (Framework) (52.06s)
  [PASS]  Pytest E2E (Scene Designer) (4.62s)
  [PASS]  Pytest Tools (27.35s)
  [PASS]  Pytest Repository Scripts (13.56s)
  [PASS]  Pytest Agent Skills (40.06s)
  [PASS]  Ruff Format Check (Demo Game) (0.24s)
  [PASS]  Ruff Lint Check (Demo Game) (0.26s)
  [PASS]  Pyright Type Check (Demo Game) (6.95s)
  [PASS]  Pytest Functional (Demo Game) (15.96s)
  [PASS]  Pytest Compliance (Demo Game) (11.79s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 133 agent steps
- **Phases (Tools & Turns):** Prep: 33 tools (3 user turns) | Impl: 562 tools (5 user turns)
- **Orientation Overhead:** Impl Orient: 59 calls (before first code edit) | Prep Orient: 33 calls
- **Total Tool Invocations:** 595
- **Top Tools:** `edit_file`: 319 (53.6%), `read_file`: 187 (31.4%), `run_command`: 38 (6.4%), `call_mcp_tool`: 23 (3.9%), `update_focus`: 14 (2.4%)
- **Code Churn:** +4061 / -3757 lines (Net: +304, Total: 7818 across 132 files)
- **Read-to-Write Ratio:** 2.50 | **AST-to-View Ratio:** 0.12 | **Targeted Inspection Ratio:** 0.13

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-276-enforce-discrete-pixelpoint-and-integer-coordinates-for-scene-authoring.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-276-enforce-discrete-pixelpoint-and-integer-coordinates-for-scene-authoring.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'TASK-276-enforce-discrete-pixelpoint-and-integer-coordinates-for-scene-authoring.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (59 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (13 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (187 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- When introducing new public value objects or modifying public method signatures (e.g., `PixelPoint`, `PixelPolygon`, `PixelBoundingBox`), run `poetry run python scripts/audit_docstrings.py --update` before invoking the final monolithic `run_qa.py` gate to avoid a redundant 60s full-QA re-run on `test_docstring_cache_integrity`.
- Batch small read-then-edit cycles (≤4 files per batch) during large multi-file refactorings to stay within the exploration gate budget and keep incremental Pyright/Pytest feedback tight.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-276-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

