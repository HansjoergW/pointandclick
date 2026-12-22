---
id: TASK-312
title: Implement Parallax Layer Scaling and Scene World Bounds Inspector
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-312: Implement Parallax Layer Scaling and Scene World Bounds Inspector."
tags: [task, feature_implementation]
---

# TASK-312: Implement Parallax Layer Scaling and Scene World Bounds Inspector

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Spec Session: [SPEC-SESSION-018](../../specs/archive/SPEC-SESSION-018-parallax-layer-scaling-and-world-bounds.md)
  - Specifications:
    - [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-002-C-005`, `F-FW-SCENE-RENDERING-006-C-004`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-016-C-006`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-012-C-003`, `F-DSN-INSPECTOR-012-C-004`, `F-DSN-INSPECTOR-012-C-005`)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md) (`DES-ARC-004`, `P-DES-ARC-005`), [code.md](../../guidelines/code.md) (`CDE-PYT-018`, `CDE-PYT-021`, `P-CDE-QT6-013`, `P-CDE-QT6-014`, `P-CDE-QT6-015`), [tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`), [spec.md](../../guidelines/spec.md) (`DOC-SPC-002`, `DOC-SPC-003`, `P-DOC-SPC-008`, `P-DOC-SPC-009`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `11bca7dc-dc2f-4963-b6e7-e419d148fba5`
  - **Implementation Conversation ID:** `970853ec-60fe-484f-907c-57b64229493c`
  - **Retrospective Conversation ID:** `970853ec-60fe-484f-907c-57b64229493c`
  - **Design & Thought Log:** [TASK-312-thoughts.md](../../../scratch/TASK-312-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-312-preparation-logs.zip](./TASK-312-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-312-logs.zip](./TASK-312-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-312-retro-logs.zip](./TASK-312-retro-logs.zip) (Optional)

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
Implement independent horizontal and vertical parallax layer scaling (`scale_x`, `scale_y`) with a non-persisted `Keep Aspect Ratio` lock in `pacdesigner` and canonical 1:1 runtime/editor rendering parity (including `repeat_y` tiling parity in `ParallaxSceneryRenderer`), and expose scene `world_bounds` authoring cleanly via a dedicated `SceneEnvironmentInspector` mounted when selecting the `Environment` node in the Hierarchy Tree.

### 2. Functional & Technical Acceptance Criteria
- [x] `SceneryLayerModel` declares `scale_x: float = 1.0` and `scale_y: float = 1.0` (`gt=0.0`); existing YAML/JSON scenes omitting these fields load cleanly with `1.0` defaults, and `pac schema export` includes both fields.
- [x] Pure layout helper `calculate_parallax_layer_size(*, texture_width: float, texture_height: float, target_height: float, scale_x: float = 1.0, scale_y: float = 1.0) -> tuple[float, float]` exists in `pacframework.rendering.layout`, computes `base_scale = target_height / texture_height`, `scaled_w = texture_width * base_scale * scale_x`, `scaled_h = target_height * scale_y`, and safely falls back to `(texture_width * scale_x, texture_height * scale_y)` when `texture_height <= 0` or `target_height <= 0`.
- [x] `ParallaxSceneryRenderer` uses `calculate_parallax_layer_size` (removing the ad-hoc `scroll_factor == 1.0 & offset == 0` full-world stretch branch) and tiles along both `repeat_x` and `repeat_y` stepping by `(scaled_w, scaled_h)` from bottom-left `(offset_x, offset_y)`.
- [x] `ParallaxLayerElement` uses `calculate_parallax_layer_size` with `scale_x`/`scale_y` from bottom-left `(origin_x, origin_y)` and tiling step `(scaled_w, scaled_h)`, achieving 1:1 visual parity with `ParallaxSceneryRenderer`.
- [x] Selecting the `Environment` node (`item_id == "environment"`) in the Hierarchy Tree mounts `SceneEnvironmentInspector` for `world_bounds`; `Background` and `Foreground` inspectors (`EnvironmentInspector`) no longer duplicate `world_bounds` controls.
- [x] `SceneEnvironmentInspector` provides a `Use Custom World Bounds` checkbox + `World Width` and `World Height` integer spinboxes (`>= 1`):
  - When `world_bounds` is `None`, spinboxes are disabled and display `DocumentContext.viewport_dimensions` (from `game_config.json`, fallback `1280x720`).
  - Checking `Use Custom World Bounds` initializes `scene.scenery.world_bounds` to `viewport_dimensions` via an atomic `QUndoCommand` and enables the spinboxes.
  - Unchecking resets `scene.scenery.world_bounds = None` via an atomic `QUndoCommand` and disables the spinboxes.
  - Every toggle or spinbox edit immediately refreshes canvas parallax scrollbars, `GamePane` clipping, and `ParallaxLayerElement` sizing, with full undo/redo support.
- [x] `LayerInspector` exposes `Scale X` and `Scale Y` double spinboxes (`0.01..100.0`, default `1.0`) using two-tier spinner dispatch (`P-CDE-QT6-013`, with `_is_previewing` guard in `refresh()`) and a non-persisted `Keep Aspect Ratio` checkbox (checked by default when `abs(scale_x - scale_y) < 1e-6`, unchecked otherwise).
- [x] When `Keep Aspect Ratio` is checked, editing `Scale X` proportionally updates `Scale Y` (and vice versa) preserving the active `scale_x / scale_y` ratio (clamped to `[0.01, 100.0]`) and commits both axes in a single atomic `QUndoCommand`.
- [x] All 6 `DEFINED` spec constraints are updated to `IMPLEMENTED` / `Tested: true` with `@pytest.mark.spec(...)` coverage, and user documentation (`docs/user/framework/`, `docs/user/designer/`) is updated to reflect `scale_x`/`scale_y`, `Keep Aspect Ratio`, and `Environment -> World Bounds`.
- [x] All test layers are updated and passing: mirrored unit tests (`tests/functional/unit/`), Designer & Framework E2E tests (`test_e2e_fw_scene_rendering.py`, `test_e2e_canvas_viewport_and_guides.py`, `test_e2e_inspector_geometry_and_scene.py`), updated Use Case descriptions (`UC-FW-004`, `UC-DSN-012`, `UC-DSN-013`), and hash-verified `e2e_coverage.yaml` entries (`docs/product/usecases/fw/e2e_coverage.yaml`, `docs/product/usecases/dsn/e2e_coverage.yaml`) resulting in **0 uncovered constraints** for all 6 `SPEC-SESSION-018` constraints under `poetry run python -m tools.ase_compliance e2e-coverage`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-002-C-005` | Constraint | (`a9412`) `SceneryLayerModel` `scale_x`/`scale_y` multipliers + `repeat_x`/`repeat_y` tiling parity in `ParallaxSceneryRenderer` | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-006-C-004` | Constraint | (`58291`) Canonical `calculate_parallax_layer_size` helper in `pacframework.rendering.layout` (`DES-ARC-004`) | [x] | [x] | [x] |
| `F-DSN-CANVAS-016-C-006` | Constraint | (`4be8d`) `ParallaxLayerElement` renders via `calculate_parallax_layer_size` with `scale_x`/`scale_y` and `(scaled_w, scaled_h)` tiling | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-012-C-003` | Constraint | (`b7fb4`) Selecting `Environment` mounts `SceneEnvironmentInspector`; remove `world_bounds` from `Background`/`Foreground` inspectors | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-012-C-004` | Constraint | (`1b02c`) `Use Custom World Bounds` toggle + viewport defaults (`game_config.json`, fallback `1280x720`) + atomic undo + canvas sync | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-012-C-005` | Constraint | (`17a2f`) `LayerInspector` `Scale X`/`Scale Y` two-tier spinboxes + non-persisted `Keep Aspect Ratio` lock preserving ratio in 1 atomic undo | [x] | [x] | [x] |

- **Data Model Changes:**
  - `src/pacframework/core/scene/models.py` (`SceneryLayerModel`):
    - Add `scale_x: float = Field(default=1.0, gt=0.0, description="Horizontal scale multiplier applied on top of world-height-fitted layer width.")`
    - Add `scale_y: float = Field(default=1.0, gt=0.0, description="Vertical scale multiplier applied on top of world-height-fitted layer height.")`
- **Interface & API Changes:**
  - `src/pacframework/rendering/layout.py`:
    - Add `calculate_parallax_layer_size(*, texture_width: float, texture_height: float, target_height: float, scale_x: float = 1.0, scale_y: float = 1.0) -> tuple[float, float]`.
    - Export from `src/pacframework/rendering/__init__.py` if other layout helpers are exported there (verify before editing).
  - `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`:
    - Replace `_compute_layer_draw_size` with `calculate_parallax_layer_size`.
    - Remove legacy `scroll_factor == 1.0 & offset == 0` full-world stretch branch.
    - Implement `repeat_y` vertical tiling alongside `repeat_x` horizontal tiling using `(scaled_w, scaled_h)` step from `(offset_x, offset_y)`.
  - `src/pacdesigner/canvaspane/elements/parallax_layer_element.py` & `src/pacdesigner/canvaspane/projection_builder.py`:
    - Add `scale_x: float = 1.0, scale_y: float = 1.0` keyword-only params to `ParallaxLayerElement.__init__`; pass `layer.scale_x`, `layer.scale_y` from `SceneProjectionBuilder`.
    - Replace `ParallaxLayerElement._compute_scaled_size` with `calculate_parallax_layer_size` (`DES-ARC-004`).
  - `src/pacdesigner/app/main_window.py`:
    - Connect `self._context.environment_changed.connect(self._sync_game_pane_viewport)` alongside `project_root_changed` so toggling or editing `world_bounds` immediately refreshes canvas parallax scrollbars and `GamePane` clipping (`F-DSN-INSPECTOR-012-C-004`).
  - `src/pacdesigner/commands/layer_commands.py`:
    - Add `UpdateLayerPropertiesCommand(*, context: DocumentContext, layer_id: str, updates: dict[str, Any], text: str = "Update Layer Properties")` (or extend `UpdateLayerPropertyCommand` / provide atomic multi-field update so `scale_x` + `scale_y` commit atomically in one `QUndoCommand` and satisfy `P-DES-ARC-005` live UI caller check).
  - `src/pacdesigner/commands/scene_property_commands.py`:
    - Extend `UpdateWorldBoundsCommand(*, context: DocumentContext, width: int | None, height: int | None, text: str = "Update World Bounds")` so passing `width=None, height=None` sets `scene.scenery.world_bounds = None` and restores previous `WorldBoundsModel | None` on `undo()`.
  - `src/pacdesigner/inspector/environment/scene_environment_inspector.py` *(NEW)* & `src/pacdesigner/inspector/environment/__init__.py`:
    - Create `SceneEnvironmentInspector(QWidget)` with `Use Custom World Bounds` `QCheckBox`, `World Width` / `World Height` `QSpinBox` (`1..32768`, step `10`), `shiboken6.isValid(self)` guard in `refresh()` (`P-CDE-QT6-014`), two-tier spinner dispatch (`P-CDE-QT6-013`), and viewport default resolution via `self._context.viewport_dimensions`.
  - `src/pacdesigner/inspector/environment/environment_inspector.py`:
    - Remove `World Bounds` header, spinboxes, and `_on_world_bounds_changed` so `EnvironmentInspector` strictly edits `Background` / `Foreground` image assets.
  - `src/pacdesigner/inspector/inspector_panel.py`:
    - Route `item_id == "environment"` to `SceneEnvironmentInspector(context=self._context)`.
  - `src/pacdesigner/inspector/layer_inspector.py`:
    - Add `Scale X` (`QDoubleSpinBox`, `0.01..100.0`, 2 decimals, step `0.05`), `Scale Y` (`QDoubleSpinBox`, `0.01..100.0`, 2 decimals, step `0.05`), and `Keep Aspect Ratio` (`QCheckBox`, non-persisted).
    - Initialize `Keep Aspect Ratio` checked when `abs(layer.scale_x - layer.scale_y) < 1e-6`, else unchecked; track `_aspect_ratio: float = layer.scale_x / layer.scale_y` (updated whenever the checkbox is toggled ON or refreshed while unchecked).
    - Implement two-tier spinner dispatch (`P-CDE-QT6-013`) with `_is_previewing` guard in `refresh()`, live preview of paired axis when locked (clamped to `[0.01, 100.0]`), and single atomic `QUndoCommand` commit on `editingFinished` (and verify `shiboken6.isValid(self)` in `refresh()` per `P-CDE-QT6-014`).
    - Decompose helper methods cleanly (`_setup_scale_controls()`, `_on_scale_preview()`, `_commit_scale()`, `_sync_scale_controls()`) to respect `CDE-PYT-021`.
- **Design Decisions & Patterns:**
  - **Pure Layout Parity (`DES-ARC-004`):** Single canonical `calculate_parallax_layer_size` function in `pacframework.rendering.layout` consumed by both `ParallaxSceneryRenderer` and `ParallaxLayerElement`.
  - **PySide6 Lifecycle & Testing Guardrails:** Enforce `P-CDE-QT6-013` (two-tier spinner dispatch + `_is_previewing` guard), `P-CDE-QT6-014` (`shiboken6.isValid(self)` in `refresh()`), `P-CDE-QT6-015` (`not widget.isHidden()` instead of `.isVisible()` in headless Qt tests), and `P-DES-ARC-005` (every concrete `BaseCommand` subclass has a live UI caller).
  - **No `QDoubleSpinBox` / Qt C++ Whitelist Issues:** Standard `setRange`, `setSingleStep`, `setDecimals`, `setValue`, `setEnabled`, `setChecked`, `blockSignals` are already whitelisted in `pyproject.toml`.
- **Declarative Overrides & Behavior Suppression:**
  - None (standard scene rendering and inspector flows only).
- **Target Files & Work Packages:**
  - [x] **WP1: Framework Core Model, Canonical Layout Helper & `ParallaxSceneryRenderer` Parity**
    - Actions:
      - Add `scale_x: float = 1.0` and `scale_y: float = 1.0` (`gt=0.0`) to `SceneryLayerModel`.
      - Add `calculate_parallax_layer_size` in `pacframework.rendering.layout` (with safe fallback when `texture_height <= 0` or `target_height <= 0`).
      - Switch `ParallaxSceneryRenderer` to `calculate_parallax_layer_size`, remove the legacy `scroll_factor == 1.0 & offset == 0` full-world stretch branch, and implement `repeat_y` vertical tiling alongside `repeat_x`.
      - Add unit tests (with `@pytest.mark.spec(...)`) and update any existing test in `test_parallax_scenery_renderer.py` that asserted the removed full-world stretch branch.
    - Source:
      - `src/pacframework/core/scene/models.py`
      - `src/pacframework/rendering/layout.py`
      - `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`
    - Tests (Unit):
      - `tests/functional/unit/pacframework/core/scene/test_models.py`
      - `tests/functional/unit/pacframework/rendering/test_layout.py`
      - `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`
    - Gate: `poetry run pytest tests/functional/unit/pacframework/core/scene/test_models.py tests/functional/unit/pacframework/rendering/test_layout.py tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Designer Canvas Projection, Scrollbar Sync & Undo Commands**
    - Actions:
      - Extend `ParallaxLayerElement` (`scale_x`, `scale_y`) to use `calculate_parallax_layer_size` (`DES-ARC-004`) and pass `layer.scale_x`/`layer.scale_y` from `SceneProjectionBuilder`.
      - Connect `self._context.environment_changed.connect(self._sync_game_pane_viewport)` in `MainWindow` so `world_bounds` edits/toggles immediately refresh parallax scrollbars and `GamePane` clipping.
      - Add atomic multi-field `UpdateLayerPropertiesCommand` in `layer_commands.py` and extend `UpdateWorldBoundsCommand` in `scene_property_commands.py` to support `width=None, height=None` (resetting `world_bounds = None` with full undo/redo).
    - Source:
      - `src/pacdesigner/canvaspane/elements/parallax_layer_element.py`
      - `src/pacdesigner/canvaspane/projection_builder.py`
      - `src/pacdesigner/app/main_window.py`
      - `src/pacdesigner/commands/layer_commands.py`
      - `src/pacdesigner/commands/scene_property_commands.py`
    - Tests (Unit):
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py`
      - `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
      - `tests/functional/unit/pacdesigner/app/test_main_window.py`
      - `tests/functional/unit/pacdesigner/commands/test_layer_commands.py`
      - `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py`
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py tests/functional/unit/pacdesigner/app/test_main_window.py tests/functional/unit/pacdesigner/commands/test_layer_commands.py tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Designer Inspectors (`SceneEnvironmentInspector`, `EnvironmentInspector`, `LayerInspector`, `InspectorPanel`) & Specs/User-Docs Sync**
    - Actions:
      - Implement `SceneEnvironmentInspector` (`Use Custom World Bounds` toggle + `World Width`/`World Height` spinboxes using `DocumentContext.viewport_dimensions`, two-tier dispatch `P-CDE-QT6-013`, `shiboken6.isValid(self)` `P-CDE-QT6-014`) and route `item_id == "environment"` in `InspectorPanel`.
      - Remove duplicated `world_bounds` controls from `EnvironmentInspector`; migrate `world_bounds` assertions from `test_environment_inspector.py` into `test_scene_environment_inspector.py` and assert `EnvironmentInspector` no longer exposes `world_bounds`.
      - Add `Scale X`/`Scale Y` two-tier spinboxes (`0.01..100.0`, `_is_previewing` guard) + non-persisted `Keep Aspect Ratio` checkbox (ratio-preserving, paired-axis clamped to `[0.01, 100.0]`, single atomic `UpdateLayerPropertiesCommand`) in `LayerInspector` using decomposed helpers (`CDE-PYT-021`).
      - Flip all 6 `SPEC-SESSION-018` constraints in `FW-SCENE-RENDERING.md`, `DSN-CANVAS.md`, and `DSN-INSPECTOR.md` to `IMPLEMENTED` / `Tested: true`, and update `docs/user/framework/` and `docs/user/designer/`.
    - Source:
      - `src/pacdesigner/inspector/environment/scene_environment_inspector.py` *(NEW)*
      - `src/pacdesigner/inspector/environment/__init__.py`
      - `src/pacdesigner/inspector/environment/environment_inspector.py`
      - `src/pacdesigner/inspector/inspector_panel.py`
      - `src/pacdesigner/inspector/layer_inspector.py`
    - Tests (Unit):
      - `tests/functional/unit/pacdesigner/inspector/environment/test_scene_environment_inspector.py` *(NEW)*
      - `tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py`
      - `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
      - `tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py`
    - Docs & Specs:
      - `docs/product/specs/fw/FW-SCENE-RENDERING.md`, `docs/product/specs/dsn/DSN-CANVAS.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`
      - `docs/user/framework/`, `docs/user/designer/`
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/inspector/environment/test_scene_environment_inspector.py tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: E2E Tests, Use Case Descriptions & E2E Coverage Completeness (`e2e_coverage.yaml`)**
    - Actions:
      - Update Use Case Action-State DSL scenarios in `UC-FW-004`, `UC-DSN-012`, and `UC-DSN-013` to cover `scale_x`/`scale_y` rendering + `repeat_y` parity, `Environment` `SceneEnvironmentInspector` (`Use Custom World Bounds` toggle, viewport defaults, scrollbar sync, undo/redo), and `LayerInspector` `Scale X`/`Scale Y` + `Keep Aspect Ratio` lock.
      - Extend/update E2E tests in `test_e2e_fw_scene_rendering.py`, `test_e2e_canvas_viewport_and_guides.py`, and `test_e2e_inspector_geometry_and_scene.py` (updating any existing `world_bounds` E2E step that previously selected `background` to select `environment`) following `implement-e2e-test` (`DesignerAppDriver` / `GameplayAppDriver`, step announcements, `@pytest.mark.usecase` + `@pytest.mark.spec` markers).
      - Register all 6 constraints with verified 5-char hashes in `docs/product/usecases/fw/e2e_coverage.yaml` (`F-FW-SCENE-RENDERING-002-C-005` covered by `UC-FW-004`; `F-FW-SCENE-RENDERING-006-C-004` skipped as pure unit-tested layout math matching `006-C-001..003`) and `docs/product/usecases/dsn/e2e_coverage.yaml` (`F-DSN-CANVAS-016-C-006` -> `UC-DSN-013`; `F-DSN-INSPECTOR-012-C-003..005` -> `UC-DSN-012`).
    - Tests (E2E):
      - `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`
      - `tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py`
      - `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py`
    - Use Cases & Completeness SSOT:
      - `docs/product/usecases/fw/UC-FW-004-scene-rendering-parallax-and-sprites.md`
      - `docs/product/usecases/fw/e2e_coverage.yaml`
      - `docs/product/usecases/dsn/UC-DSN-012-inspector-geometry-environment-player-and-parallax.md`
      - `docs/product/usecases/dsn/UC-DSN-013-canvas-viewport-panes-guides-and-parallax.md`
      - `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Gate: `poetry run pytest tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `poetry run python -m tools.ase_compliance e2e-coverage --context dsn --only-uncovered` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Full `poetry run python run_qa.py` + independent read-only subagent audit against `SPEC-SESSION-018` constraints, invariants, and guidelines -> final atomic commit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/scene/models.py` | Source | 129 | +6 | Keep (Green Zone) |
  | `src/pacframework/rendering/layout.py` | Source | 112 | +30 | Keep (Green Zone) |
  | `src/pacframework/presentation/rendering/parallax_scenery_renderer.py` | Source | 229 | +25 | Keep (Green Zone) |
  | `src/pacdesigner/canvaspane/elements/parallax_layer_element.py` | Source | 175 | +10 | Keep (Green Zone) |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 408 | +5 | Keep (Green Zone) |
  | `src/pacdesigner/app/main_window.py` | Source | 626 | +1 | Keep (Advisory Zone, 1-line signal connection only) |
  | `src/pacdesigner/commands/layer_commands.py` | Source | 148 | +45 | Keep (Green Zone) |
  | `src/pacdesigner/commands/scene_property_commands.py` | Source | 267 | +15 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/scene_environment_inspector.py` | Source (NEW) | 0 | +130 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/__init__.py` | Source | 7 | +2 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/environment_inspector.py` | Source | 145 | -35 | Keep (Green Zone, shrinks) |
  | `src/pacdesigner/inspector/inspector_panel.py` | Source | 141 | +4 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/layer_inspector.py` | Source | 176 | +95 | Keep (Green Zone, ~271 LOC) |
  | `tests/functional/unit/pacframework/core/scene/test_models.py` | Test (Unit) | 69 | +25 | Keep (Green Zone) |
  | `tests/functional/unit/pacframework/rendering/test_layout.py` | Test (Unit) | 156 | +40 | Keep (Green Zone) |
  | `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py` | Test (Unit) | 225 | +65 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py` | Test (Unit) | 187 | +45 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test (Unit) | 479 | +20 | Keep (Cohesive, ~499 LOC; watch 500 advisory) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test (Unit) | 404 | +20 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/commands/test_layer_commands.py` | Test (Unit) | 65 | +35 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` | Test (Unit) | 124 | +30 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/environment/test_scene_environment_inspector.py` | Test (Unit, NEW) | 0 | +120 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py` | Test (Unit) | 39 | +15 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` | Test (Unit) | 153 | +15 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py` | Test (Unit) | 34 | +110 | Keep (Green Zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | Test (E2E) | 137 | +40 | Keep (Green Zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py` | Test (E2E) | 144 | +35 | Keep (Green Zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` | Test (E2E) | 156 | +65 | Keep (Green Zone) |
- **ADR Reference:** None required (extends existing `SceneryLayerModel`, `DES-ARC-004` layout module, and 3-pane inspector architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Framework Core Model, Layout & Parallax Renderer**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/models.py) — added `scale_x` and `scale_y` (`default=1.0`, `gt=0.0`) to `SceneryLayerModel`.
  - [MODIFY] [layout.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/layout.py) — added canonical `calculate_parallax_layer_size`.
  - [MODIFY] [parallax_scenery_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/rendering/parallax_scenery_renderer.py) — switched to `calculate_parallax_layer_size`, removed legacy full-world stretch branch, added `repeat_y` vertical tiling via `_compute_tile_positions`.
- [x] **WP2: Designer Canvas Projection, Scrollbar Sync & Undo Commands**
  - [MODIFY] [parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/parallax_layer_element.py) — added `scale_x`/`scale_y` and switched to canonical `calculate_parallax_layer_size`.
  - [MODIFY] [projection_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py) — forwarded `layer.scale_x`/`layer.scale_y` to `ParallaxLayerElement`.
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py) — connected `environment_changed` to `_sync_game_pane_viewport`.
  - [MODIFY] [layer_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/layer_commands.py) — extended `UpdateLayerPropertyCommand` with `updates: Mapping[str, Any] | None = None` for atomic multi-field undo/redo (satisfies `P-DES-ARC-005`).
  - [MODIFY] [scene_property_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/scene_property_commands.py) — extended `UpdateWorldBoundsCommand` to accept `width=None, height=None` to reset `world_bounds` to `None`.
- [x] **WP3: Designer Inspectors, Specs & User Documentation**
  - [NEW] [scene_environment_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/scene_environment_inspector.py) — dedicated `Environment` node inspector for `world_bounds` with `Use Custom World Bounds` toggle, viewport defaults, two-tier spinner dispatch, and atomic undo.
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/__init__.py) — exported `SceneEnvironmentInspector`.
  - [MODIFY] [environment_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/environment_inspector.py) — removed duplicated `world_bounds` controls.
  - [MODIFY] [inspector_panel.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py) — routed `item_id == "environment"` to `SceneEnvironmentInspector`.
  - [MODIFY] [layer_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/layer_inspector.py) — added `Scale X`/`Scale Y` two-tier spinboxes and non-persisted `Keep Aspect Ratio` lock committing atomically.
  - [MODIFY] [FW-SCENE-RENDERING.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-SCENE-RENDERING.md), [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md), [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md) — updated all 6 constraints to `IMPLEMENTED` / `Tested: true`.
  - [MODIFY] [scenes-and-rendering.md](file:///c:/ieu/projects/pointAndClick/docs/user/framework/content-author/scenes-and-rendering.md), [property-inspectors.md](file:///c:/ieu/projects/pointAndClick/docs/user/designer/property-inspectors.md) — documented `scale_x`/`scale_y`, `Keep Aspect Ratio`, and `SceneEnvironmentInspector`.

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [MODIFY] [test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_models.py)
  - [MODIFY] [test_layout.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/test_layout.py)
  - [MODIFY] [test_parallax_scenery_renderer.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py)
- [x] **WP2 Unit Tests**
  - [MODIFY] [test_parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py)
  - [MODIFY] [test_projection_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py)
  - [MODIFY] [test_main_window.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_main_window.py)
  - [MODIFY] [test_layer_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_layer_commands.py)
  - [MODIFY] [test_scene_property_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py)
- [x] **WP3 Unit Tests**
  - [NEW] [test_scene_environment_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/environment/test_scene_environment_inspector.py)
  - [MODIFY] [test_environment_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py)
  - [MODIFY] [test_inspector_panel.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py)
  - [MODIFY] [test_layer_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py)
- [x] **WP4 E2E Tests, Use Cases & E2E Coverage SSOT**
  - [MODIFY] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)
  - [MODIFY] [test_e2e_fw_scene_rendering.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py)
  - [MODIFY] [test_e2e_canvas_viewport_and_guides.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py)
  - [MODIFY] [test_e2e_inspector_geometry_and_scene.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py)
  - [MODIFY] [UC-FW-004-scene-rendering-parallax-and-sprites.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/UC-FW-004-scene-rendering-parallax-and-sprites.md), [fw/e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml)
  - [MODIFY] [UC-DSN-012-inspector-geometry-environment-player-and-parallax.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-012-inspector-geometry-environment-player-and-parallax.md), [UC-DSN-013-canvas-viewport-panes-guides-and-parallax.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-013-canvas-viewport-panes-guides-and-parallax.md), [dsn/e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml)

### 3. Execution Log / Notes
- **WP1:** Implemented `SceneryLayerModel.scale_x`/`scale_y`, `calculate_parallax_layer_size`, and `ParallaxSceneryRenderer` `repeat_y` + scaling parity. Targeted pytest (`22 passed`) and `run_qa.py --preflight` (after syncing docstring cache) passed.
- **WP2:** Wired `scale_x`/`scale_y` through `SceneProjectionBuilder` and `ParallaxLayerElement` (`calculate_parallax_layer_size`), connected `environment_changed` -> `_sync_game_pane_viewport` in `MainWindow`, extended `UpdateLayerPropertyCommand` for atomic multi-field `updates`, and extended `UpdateWorldBoundsCommand` for `None` reset. Targeted pytest (`44 passed`) and `--preflight` passed.
- **WP3:** Implemented `SceneEnvironmentInspector`, removed `world_bounds` from `EnvironmentInspector`, routed `environment` in `InspectorPanel`, added `Scale X`/`Scale Y` + `Keep Aspect Ratio` lock to `LayerInspector`, synced all 6 spec constraints to `IMPLEMENTED`/`true`, and updated user docs. Targeted pytest (`14 passed`) and `--preflight` passed.
- **WP4:** Updated `InspectorDriverMixin`, `GameplayAppDriver`, `SceneTreeView` (enabled selecting `"environment"` node alongside `"entrances"` — caught by real E2E click!), E2E tests (`test_e2e_fw_scene_rendering.py`, `test_e2e_canvas_viewport_and_guides.py`, `test_e2e_inspector_geometry_and_scene.py`), Use Cases (`UC-FW-004`, `UC-DSN-012`, `UC-DSN-013`), and hash-verified `e2e_coverage.yaml` entries (0 uncovered constraints for all 6 `SPEC-SESSION-018` constraints).
- **WP5 (Independent Read-Only Audit):** Fresh `research` subagent (`556fd2fb-0bab-447b-a95f-99211beb316a`) audited all 6 `SPEC-SESSION-018` constraints, `DES-ARC-004`, `P-DES-ARC-005`, `P-CDE-QT6-013`, `P-CDE-QT6-014`, keyword-only args, and all changed files: **Verdict: PASS** (0 defects, 86/86 targeted tests passed, 0 uncovered E2E constraints, `DOC-SPC-002` returned `[]`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests:** Targeted suites + full suite via `poetry run python run_qa.py` -> ALL PASS
- [x] **Static Code Analysis (Linting/Formatting/Types/Compliance):** `poetry run python run_qa.py` -> ALL PASS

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
  SUMMARY (85.40s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.26s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (42.83s)
  [PASS]  ASE Static Compliance Check (42.89s)
  [PASS]  Pytest Functional (Framework) (54.67s)
  [PASS]  Pytest E2E (Scene Designer) (15.98s)
  [PASS]  Pytest E2E (Framework) (11.97s)
  [PASS]  Pytest Tools (52.75s)
  [PASS]  Pytest Repository Scripts (16.64s)
  [PASS]  Pytest Agent Skills (47.67s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (7.02s)
  [PASS]  Pytest Functional (Demo Game) (16.68s)
  [PASS]  Pytest Compliance (Demo Game) (13.20s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 5 user turns / 87 agent steps
- **Phases (Tools & Turns):** Prep: 17 tools (3 user turns) | Impl: 167 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 16 calls (before first code edit) | Prep Orient: 17 calls
- **Total Tool Invocations:** 184
- **Top Tools:** `read_file`: 61 (33.2%), `edit_file`: 60 (32.6%), `run_command`: 30 (16.3%), `call_mcp_tool`: 20 (10.9%), `update_steps`: 7 (3.8%)
- **Code Churn:** +773 / -302 lines (Net: +471, Total: 1075 across 42 files)
- **Read-to-Write Ratio:** 2.80 | **AST-to-View Ratio:** 0.33 | **Targeted Inspection Ratio:** 0.34

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (16 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (7 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Command-First WP Splitting vs. `P-DES-ARC-005`:** Introducing a brand-new `BaseCommand` subclass in an earlier WP than its live UI caller fails `P-DES-ARC-005` during the intermediate WP's `--preflight`. Extending an existing live-wired command (`UpdateLayerPropertyCommand(..., updates=...)`) or pairing new commands with their UI caller in the same WP keeps every per-WP preflight green.
- **Hierarchy Category Selectability (`SceneTreeView.NON_CHECKABLE_CATEGORIES`):** When making an existing organizational tree node (such as `"environment"`) inspectable in `InspectorPanel`, always check `SceneTreeView._on_selection_changed` whitelisting in addition to `InspectorPanel` routing; real E2E tree-click tests immediately surface tree-view selection guards that direct `DocumentContext.set_selection()` unit tests bypass.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-312-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

