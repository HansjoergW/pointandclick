---
id: TASK-216
title: Support Global Scene Perspective Scaling with Entity Overrides
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Allow defining a global default perspective_scaling in scene.scenery that Player and moving/animated Drawings inherit by default, with explicit Custom Override and Disabled modes, GuidePane horizon lines, and Designer override notices."
tags: [task, feature_implementation, scene, perspective_scaling, environment, drawings, player]
---

# TASK-216: Support Global Scene Perspective Scaling with Entity Overrides

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specifications:
    - [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-003-C-004`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-008-C-015`, `F-DSN-CANVAS-009-C-016`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-009-C-004`, `F-DSN-INSPECTOR-011-C-003`, `F-DSN-INSPECTOR-012-C-006`)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md) (`DES-ARC-004`, `P-DES-ARC-005`), [code.md](../../guidelines/code.md) (`CDE-PYT-018`, `CDE-PYT-021`, `P-CDE-PYT-007`, `P-CDE-QT6-013`, `P-CDE-QT6-014`, `P-CDE-QT6-015`), [tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`), [spec.md](../../guidelines/spec.md) (`DOC-SPC-002`, `DOC-SPC-003`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `198411dd-10c2-42e0-b319-f63923db5f2e`
  - **Review Conversation ID:** `198411dd-10c2-42e0-b319-f63923db5f2e`
  - **Implementation Conversation ID:** `198411dd-10c2-42e0-b319-f63923db5f2e`
  - **Retrospective Conversation ID:** `198411dd-10c2-42e0-b319-f63923db5f2e`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Define a single room-level `perspective_scaling` (`y_near`, `scale_near`, `y_far`, `scale_far`) on `scene.scenery` so `Player` and moving/animated `Drawings` (`animated_sprite`, `moving_image`) automatically inherit the room's optical depth horizon by default based on their ground projection (`self.y`), while allowing any entity (including `Player`) to define a **Custom Override** or explicitly **Disable** perspective scaling. In `pacdesigner`, expose global perspective scaling in `SceneEnvironmentInspector`, render dashed `y_near`/`y_far` reference lines on `GuidePane`, provide a 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) with non-blocking informational notices in `PlayerInspector` and `DrawingPerspectiveSection`, and keep `GamePane` in 1:1 parity with `pacframework`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Scene & Entity Models (`pacframework.core.scene`):** `SceneryModel` supports optional `perspective_scaling: PerspectiveScalingModel | None = None`; `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` each declare `is_inheriting_perspective: bool = True`. Exported JSON schemas (`pac schema export`) reflect the new fields.
- [x] **Canonical Resolution Hierarchy (`resolve_perspective_scaling`):** All `MovingEntity`-backed entities (`PlayerCharacterEntity`, `AnimatedSpriteDrawable`, `MovingImageDrawable`) resolve effective scaling uniformly using absolute `[scale_near .. scale_far]` semantics:
  1. Explicit entity `perspective_scaling != None` → **Custom Override** (overrides scene global).
  2. `perspective_scaling is None` and `is_inheriting_perspective is True` → **Inherit** `scene.scenery.perspective_scaling` (or fall back to `entity.scale` if scene global is unset).
  3. `perspective_scaling is None` and `is_inheriting_perspective is False` → **Disabled** (always use `entity.scale`).
- [x] **Scene Environment Inspector (`SceneEnvironmentInspector`):** Exposes a checkable Scene Global Perspective Scaling section (`y_near`, `scale_near`, `y_far`, `scale_far`) using two-tier spinner dispatch (`P-CDE-QT6-013`) and committing changes via atomic `UpdateScenePerspectiveScalingCommand` (`QUndoCommand`).
- [x] **Entity & Player 3-Mode Inspectors (`PlayerInspector`, `DrawingPerspectiveSection`):** Expose a 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) with atomic undo/redo, displaying inherited scene values in `Inherit` mode and a non-blocking informational notice when overriding or disabling a configured scene global perspective scaling.
- [x] **Canvas Parity & `GuidePane` Horizon Lines (`pacdesigner.canvaspane`):** `GamePane` renders `PlayerCharacterElement` and `DrawableElement` using `resolve_perspective_scaling` (refreshing live on `environment_changed`), and `GuidePane` renders two non-interactive horizontal dashed reference lines across scene width at `y_near` and `y_far` (zero text labels, per `F-DSN-CANVAS-009-C-003`) whenever `scene.scenery.perspective_scaling` is set.
- [x] **Documentation & E2E Coverage Synchronization:** Specs (`FW-SCENE-RENDERING`, `DSN-CANVAS`, `DSN-INSPECTOR`), Use Cases + `e2e_coverage.yaml`, architecture subsystem docs, and user documentation (`docs/user/framework/`, `docs/user/designer/`) are updated and pass all compliance checks.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-003-C-004` | Constraint | `SceneryModel.perspective_scaling`, `is_inheriting_perspective`, and canonical `resolve_perspective_scaling` hierarchy | [x] | [x] | [x] |
| `F-DSN-CANVAS-008-C-015` | Constraint | `GamePane` `PlayerCharacterElement` and `DrawableElement` live parity via `resolve_perspective_scaling` | [x] | [x] | [x] |
| `F-DSN-CANVAS-009-C-016` | Constraint | `GuidePane` non-interactive dashed `y_near`/`y_far` horizon reference lines across scene width | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-009-C-004` | Constraint | `PlayerInspector` 3-mode perspective selector, inherited readout, and override/disabled info notice | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-011-C-003` | Constraint | `DrawingPerspectiveSection` 3-mode perspective selector, inherited readout, and override/disabled info notice | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-012-C-006` | Constraint | `SceneEnvironmentInspector` Scene Global Perspective Scaling section with atomic `UpdateScenePerspectiveScalingCommand` | [x] | [x] | [x] |

#### Layer Allocation & Clean Architecture Check
- **`core` (`src/pacframework/core/scene/`):** `SceneryModel`, `PlayerSceneModel`, `PerspectiveScalingModel`, and pure `resolve_perspective_scaling(...)` helper. Zero upward imports.
- **`rendering` (`src/pacframework/rendering/drawables/`):** `AnimatedSpriteDrawingModel` / `AnimatedSpriteDrawable` and `MovingImageDrawingModel` / `MovingImageDrawable` depend only on `core`.
- **`presentation` (`src/pacframework/presentation/coordinators/`):** `SceneTransitionCoordinator` calls `resolve_perspective_scaling(...)` for `self.player`.
- **`pacdesigner` (`commands`, `inspector`, `canvaspane`):** Consumes `pacframework.core.scene.drawings.resolve_perspective_scaling` directly (`DES-ARC-004`). New `PerspectiveHorizonElement` lives under `src/pacdesigner/canvaspane/elements/` implementing `CanvasElement`.

#### Frozen Interfaces & Signatures
- **`src/pacframework/core/scene/drawings.py`:**
  ```python
  def resolve_perspective_scaling(
      *,
      entity_scaling: PerspectiveScalingModel | None,
      is_inheriting_scene_scaling: bool,
      scene_scaling: PerspectiveScalingModel | None,
  ) -> PerspectiveScalingModel | None: ...
  ```
- **`src/pacdesigner/commands/scene_property_commands.py`:**
  - `UpdateScenePerspectiveScalingCommand(*, context: DocumentContext, perspective_scaling: PerspectiveScalingModel | None, text: str = "Update Scene Perspective Scaling")`
  - `UpdatePlayerPropertyCommand`: add optional keyword-only `is_inheriting_perspective: bool | None = None` (sentinel-safe so `None` preserves existing value, while explicit `True`/`False` updates `player.is_inheriting_perspective`).
- **`src/pacdesigner/commands/drawing_perspective_commands.py`:**
  - `UpdateDrawingPerspectiveScalingCommand`: add optional keyword-only `is_inheriting_perspective: bool | None = None` alongside `perspective_scaling: PerspectiveScalingModel | None` (with explicit `update_scaling: bool = True` or passing both values atomically from `DrawingPerspectiveSection`).
- **`src/pacdesigner/canvaspane/elements/perspective_horizon_element.py`:**
  - `PerspectiveHorizonElement(CanvasElement)`: renders two horizontal dashed lines at `scene_height - y_near` and `scene_height - y_far` spanning `[0.0, scene_width]` strictly in `draw_guide_pane(painter=..., scene_model=...)`. No text labels, no hit-testing, no `GamePane`/`EditorPane` output.

#### Work Packages (Sequential Execution Plan)
- **WP1 — Framework Core Models, Resolution Helper & Runtime Wiring:**
  - Implement `resolve_perspective_scaling` in `drawings.py`; add `SceneryModel.perspective_scaling`, `PlayerSceneModel.is_inheriting_perspective`, `AnimatedSpriteDrawingModel.is_inheriting_perspective`, `MovingImageDrawingModel.is_inheriting_perspective`.
  - Wire `resolve_perspective_scaling` in `SceneTransitionCoordinator`, `AnimatedSpriteDrawable._ensure_entity()`, and `MovingImageDrawable._ensure_entity()`.
  - Add/update mirrored unit tests (`test_drawings_perspective_scaling.py`, `test_entities_perspective_scaling.py`, `test_scene_coordinator.py`).
- **WP2 — Scene Designer Undo Commands & Property Inspectors:**
  - Implement `UpdateScenePerspectiveScalingCommand` and extend `UpdatePlayerPropertyCommand` & `UpdateDrawingPerspectiveScalingCommand`.
  - Extend `SceneEnvironmentInspector` with Scene Global Perspective Scaling controls (two-tier spinner dispatch + `shiboken6.isValid(self)` guard + decomposed helper methods per `CDE-PYT-021`).
  - Upgrade `PlayerInspector` and `DrawingPerspectiveSection` to 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) with read-only inherited scene summary and non-blocking override/disabled info notice (`QLabel`), decomposed into flat helper methods (`_build_perspective_section`, `_refresh_perspective_section`, `_update_perspective_info_label`).
  - Add/update mirrored unit tests (`test_scene_property_commands.py`, `test_drawing_perspective_commands.py`, `test_scene_environment_inspector.py`, `test_player_inspector.py`, `test_drawing_perspective_section.py`).
- **WP3 — Scene Designer Canvas Parity (`GamePane`) & Horizon Lines (`GuidePane`):**
  - Create `src/pacdesigner/canvaspane/elements/perspective_horizon_element.py` (`PerspectiveHorizonElement`).
  - Update `drawable_projection.py` and `drawing_strategies.py` to resolve effective scaling via `resolve_perspective_scaling`.
  - Update `projection_builder.py` to project `PerspectiveHorizonElement` and refresh player + drawables + horizon lines on `environment_changed`.
  - Add/update mirrored unit tests (`test_perspective_horizon_element.py`, `test_drawable_projection.py`, `test_projection_builder_perspective.py`; ensure `autouse=True` registry reset fixtures per `LL-IMP-026`).
- **WP4 — E2E Tests, Use Cases, `e2e_coverage.yaml` & Documentation Synchronization:**
  - Add/update E2E tests in `test_e2e_fw_scene_rendering.py`, `test_e2e_inspector_geometry_and_scene.py`, `test_e2e_inspector_drawables_and_components.py`, `test_e2e_canvas_viewport_and_guides.py`, and `test_inspector_lifecycle_e2e.py`.
  - Update Use Case DSL docs (`UC-FW-004`, `UC-DSN-003`, `UC-DSN-012`, `UC-DSN-013`) and hash-verified `e2e_coverage.yaml` files (`fw/` and `dsn/`).
  - Sync specs (`FW-SCENE-RENDERING.md`, `DSN-CANVAS.md`, `DSN-INSPECTOR.md`) to `IMPLEMENTED` / `Tested: true`.
  - Update architecture docs (`scene_and_scenery.md`, `drawables_and_rendering.md`, `scene_designer_canvas.md`) and user docs (`docs/user/designer/property-inspectors.md`, `docs/user/designer/canvas-and-manipulation.md`, and framework scene authoring docs).
- **WP5 — Compliance, Independent Audit & Full Quality Gate (Standalone):**
  - Run full `poetry run python run_qa.py` (Ruff, Pyright, Pytest >= 90% coverage, all compliance checks).
  - Execute independent read-only subagent audit verifying all ACs, spec traceability, and doc sync.
  - Final atomic commit.

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
| :--- | :--- | :---: | :---: | :--- |
| `src/pacframework/core/scene/drawings.py` | Source | 43 | +20 | Normal Zone (<= 500 LOC) |
| `src/pacframework/core/scene/models.py` | Source | 139 | +12 | Normal Zone (<= 500 LOC) |
| `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 193 | +15 | Normal Zone (<= 500 LOC) |
| `src/pacframework/rendering/drawables/moving_image.py` | Source | 203 | +15 | Normal Zone (<= 500 LOC) |
| `src/pacframework/presentation/coordinators/scene_coordinator.py` | Source | 160 | +10 | Normal Zone (<= 500 LOC) |
| `src/pacdesigner/commands/scene_property_commands.py` | Source | 271 | +55 | Normal Zone (<= 500 LOC) |
| `src/pacdesigner/commands/drawing_perspective_commands.py` | Source | 75 | +35 | Normal Zone (<= 500 LOC) |
| `src/pacdesigner/inspector/environment/scene_environment_inspector.py` | Source | 149 | +140 | Normal Zone (<= 500 LOC); decompose helpers (`CDE-PYT-021`) |
| `src/pacdesigner/inspector/player/player_inspector.py` | Source | 211 | +90 | Normal Zone (<= 500 LOC); decompose helpers (`CDE-PYT-021`) |
| `src/pacdesigner/inspector/drawing_perspective_section.py` | Source | 179 | +90 | Normal Zone (<= 500 LOC); decompose helpers (`CDE-PYT-021`) |
| `src/pacdesigner/canvaspane/elements/perspective_horizon_element.py` | Source (New) | 0 | +95 | Normal Zone (<= 500 LOC) |
| `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 83 | +12 | Normal Zone (<= 500 LOC) |
| `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | Source | 281 | +20 | Normal Zone (<= 500 LOC) |
| `src/pacdesigner/canvaspane/projection_builder.py` | Source | 410 | +35 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacframework/core/scene/test_drawings_perspective_scaling.py` | Unit Test | 76 | +60 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacframework/core/scene/test_entities_perspective_scaling.py` | Unit Test | 107 | +45 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py` | Unit Test | 165 | +45 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` | Unit Test | 141 | +60 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/commands/test_drawing_perspective_commands.py` | Unit Test (New) | 0 | +90 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/inspector/environment/test_scene_environment_inspector.py` | Unit Test | 93 | +90 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | Unit Test | 37 | +90 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_perspective_section.py` | Unit Test | 82 | +90 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_perspective_horizon_element.py` | Unit Test (New) | 0 | +95 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Unit Test | 298 | +60 | Normal Zone (<= 500 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder_perspective.py` | Unit Test (New) | 0 | +90 | Dedicated split keeping `test_projection_builder.py` (497 LOC) <= 500 LOC |
| `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | E2E Test | 217 | +65 | Normal Zone (<= 500 LOC) |
| `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` | E2E Test | 172 | +75 | Normal Zone (<= 500 LOC) |
| `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | E2E Test | 170 | +55 | Normal Zone (<= 500 LOC) |
| `tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py` | E2E Test | 151 | +65 | Normal Zone (<= 500 LOC) |
| `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` | E2E Test | 109 | +15 | Normal Zone (<= 500 LOC) |

---

## II. HOW (Implementation Log)

### 1. Source Code Changes
- [x] **WP1 (Framework Core & Runtime):**
  - `src/pacframework/core/scene/drawings.py`: Added canonical `resolve_perspective_scaling(*, entity_scaling, is_inheriting_scene_scaling, scene_scaling)`.
  - `src/pacframework/core/scene/models.py`: Added `SceneryModel.perspective_scaling` and `PlayerSceneModel.is_inheriting_perspective` (renamed from `inherit_perspective_scaling` to comply with `CDE-PYT-016`).
  - `src/pacframework/rendering/drawables/animated_sprite.py`: Added `AnimatedSpriteDrawingModel.is_inheriting_perspective` and wired `resolve_perspective_scaling` in `_ensure_entity()`.
  - `src/pacframework/rendering/drawables/moving_image.py`: Added `MovingImageDrawingModel.is_inheriting_perspective` and wired `resolve_perspective_scaling` in `_ensure_entity()`.
  - `src/pacframework/presentation/coordinators/scene_coordinator.py`: Wired `resolve_perspective_scaling` for `self.player.perspective_scaling` in `change_scene()`.
- [x] **WP2 (Designer Commands & Property Inspectors):**
  - `src/pacdesigner/commands/scene_property_commands.py`: Added `UpdateScenePerspectiveScalingCommand` and extended `UpdatePlayerPropertyCommand` with `is_inheriting_perspective` and `_update_scaling` undo guard.
  - `src/pacdesigner/commands/drawing_perspective_commands.py`: Extended `UpdateDrawingPerspectiveScalingCommand` with `is_inheriting_perspective`.
  - `src/pacdesigner/inspector/environment/scene_environment_inspector.py`: Added checkable Scene Global Perspective Scaling section with two-tier spinner dispatch (`P-CDE-QT6-013`) and atomic `UpdateScenePerspectiveScalingCommand`.
  - `src/pacdesigner/inspector/player/player_inspector.py`: Upgraded to 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`), two-tier spinner dispatch, inherited readout, and non-blocking override/disabled info notice (`F-DSN-INSPECTOR-009-C-004`).
  - `src/pacdesigner/inspector/drawing_perspective_section.py`: Upgraded to 3-mode selector, two-tier spinner dispatch, `environment_changed` refresh, inherited readout, and non-blocking info notice (`F-DSN-INSPECTOR-011-C-003`).
- [x] **WP3 (Canvas GamePane Parity & GuidePane Horizon Lines):**
  - `src/pacdesigner/canvaspane/elements/perspective_horizon_element.py`: Created `PerspectiveHorizonElement` rendering non-interactive dashed `y_near`/`y_far` reference lines strictly on `GuidePane` (`F-DSN-CANVAS-009-C-016`).
  - `src/pacdesigner/canvaspane/projection/drawable_projection.py`: Wired `resolve_perspective_scaling` in `create_player_element` (`F-DSN-CANVAS-008-C-015`).
  - `src/pacdesigner/canvaspane/registries/drawing_strategies.py`: Wired `resolve_perspective_scaling` and `calculate_perspective_scale` for `MovingImageDrawingModel` and `AnimatedSpriteDrawingModel` (`F-DSN-CANVAS-008-C-015`).
  - `src/pacdesigner/canvaspane/projection_builder.py`: Projected `PerspectiveHorizonElement` in `_rebuild_all()` whenever `scene.scenery.perspective_scaling` is configured (`F-DSN-CANVAS-009-C-016`).

### 2. Test Code Changes
- [x] **WP1–WP4 Unit & E2E Tests:**
- **WP1:**
  - `tests/functional/unit/pacframework/core/scene/test_drawings_perspective_scaling.py`: Added `test_resolve_perspective_scaling_hierarchy` and `test_drawables_inherit_override_and_disable_scene_perspective_scaling` (`F-FW-SCENE-RENDERING-003-C-004`).
  - `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py`: Added `test_scene_coordinator_resolves_player_perspective_scaling` (`F-FW-SCENE-RENDERING-003-C-004`).
- **WP2:**
  - `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py`: Added `test_update_scene_perspective_scaling_command` and `test_update_player_property_command_inheritance_flag`.
  - `tests/functional/unit/pacdesigner/commands/test_drawing_perspective_commands.py`: Created mirrored unit tests for 3-mode drawing perspective commands and undo/redo.
  - `tests/functional/unit/pacdesigner/inspector/environment/test_scene_environment_inspector.py`: Added `test_scene_environment_inspector_global_perspective_scaling` (`F-DSN-INSPECTOR-012-C-006`).
  - `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`: Updated refresh test and added `test_player_inspector_three_mode_perspective_and_info_notice` (`F-DSN-INSPECTOR-009-C-004`).
  - `tests/functional/unit/pacdesigner/inspector/test_drawing_perspective_section.py`: Updated initialization test and added `test_drawing_perspective_section_three_modes_notice_and_undo` (`F-DSN-INSPECTOR-011-C-003`).
- **WP3:**
  - `tests/functional/unit/pacdesigner/canvaspane/elements/test_perspective_horizon_element.py`: Created unit tests for `PerspectiveHorizonElement` protocol, inverted-Y coordinates, and dashed GuidePane rendering (`F-DSN-CANVAS-009-C-016`).
  - `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder_perspective.py`: Created dedicated unit test module verifying live `GamePane` parity and `GuidePane` horizon projection/resizing (`F-DSN-CANVAS-008-C-015`, `F-DSN-CANVAS-009-C-016`), keeping `test_projection_builder.py` <= 500 LOC.
- **WP4 (E2E Tests, Use Cases & Documentation Sync):**
  - `tests/functional/e2e/pacframework/support/gameplay_driver.py` & `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`: Added `get_entity_scale` facade method and E2E test `test_scene_global_perspective_scaling_inheritance_override_and_disable` (`F-FW-SCENE-RENDERING-003-C-004`).
  - `tests/functional/e2e/pacdesigner/support/inspector_driver.py`: Added `edit_scene_perspective_in_inspector` and updated `edit_player_in_inspector` / `edit_drawing_perspective` for 3-mode perspective selectors.
  - `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py`, `test_e2e_inspector_drawables_and_components.py`, `test_e2e_canvas_viewport_and_guides.py`: Added live E2E coverage for `SceneEnvironmentInspector` global perspective, `PlayerInspector` / `DrawingPerspectiveSection` 3-mode notices, `GamePane` parity, and `GuidePane` horizon lines.
  - Synced specs (`FW-SCENE-RENDERING.md`, `DSN-CANVAS.md`, `DSN-INSPECTOR.md`), `e2e_coverage.yaml` (`fw/` + `dsn/`), architecture docs (`scene_and_scenery.md`, `scene_designer_canvas.md`), and user docs (`scenes-and-rendering.md`, `property-inspectors.md`, `canvas-and-manipulation.md`).

### 3. Execution Log / Notes
- **WP1 Complete:** 16/16 targeted pytest tests passed; `run_qa.py --preflight` passed (0 errors). Renamed boolean field to `is_inheriting_perspective` per `CDE-PYT-016` and synced spec hashes + docstring audit cache.
- **WP2 Complete:** 17/17 targeted pytest tests passed; `run_qa.py --preflight` passed (0 errors). Fixed `UpdatePlayerPropertyCommand` undo restoration when reverting custom override to `None`.
- **WP3 Complete:** 9/9 targeted pytest tests passed; `run_qa.py --preflight` passed (0 errors).
- **WP4 Complete:** 10/10 targeted E2E tests passed (2 FW + 8 Designer); specs, `e2e_coverage.yaml`, architecture docs, and user docs synchronized.
- **WP5 Independent Audit & Resolution:** Independent read-only `research` subagent (`4dac2753-2ba1-4333-aadb-78ed16efddf3`) identified 2 defects: (1) `project_static_image_drawing` used raw `base_scale` instead of `calculate_perspective_scale` when constructing `MovingImageDrawingModel` drawboxes on `GamePane`; (2) `PlayerInspector` perspective spinboxes lacked two-tier `valueChanged` live preview + `editingFinished` atomic commit with no-op guard (`P-CDE-QT6-013`). Both defects were fixed in `drawing_strategies.py` and `player_inspector.py` with strengthened assertions in `test_projection_builder_perspective.py` and `test_player_inspector.py` (8/8 targeted tests passed).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Quality Gate (`run_qa.py`)
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline
- [x] Full `poetry run python run_qa.py` passed cleanly (Ruff, Pyright, Pytest >= 90% coverage, Compliance)

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY (86.19s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.42s)
  [PASS]  Ruff Lint Check (Framework) (0.35s)
  [PASS]  Pyright Type Check (Framework) (44.49s)
  [PASS]  ASE Static Compliance Check (43.70s)
  [PASS]  Pytest Functional (Framework) (55.19s)
  [PASS]  Pytest E2E (Scene Designer) (16.63s)
  [PASS]  Pytest E2E (Framework) (11.79s)
  [PASS]  Pytest Tools (45.80s)
  [PASS]  Pytest Repository Scripts (13.75s)
  [PASS]  Pytest Agent Skills (48.43s)
  [PASS]  Ruff Format Check (Demo Game) (0.30s)
  [PASS]  Ruff Lint Check (Demo Game) (0.32s)
  [PASS]  Pyright Type Check (Demo Game) (7.30s)
  [PASS]  Pytest Functional (Demo Game) (16.34s)
  [PASS]  Pytest Compliance (Demo Game) (12.14s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 117 agent steps
- **Phases (Tools & Turns):** Prep: 83 tools (5 user turns) | Impl: 184 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 83 calls
- **Total Tool Invocations:** 267
- **Top Tools:** `edit_file`: 72 (27.0%), `read_file`: 55 (20.6%), `run_command`: 52 (19.5%), `call_mcp_tool`: 51 (19.1%), `update_focus`: 18 (6.7%)
- **Code Churn:** +3289 / -812 lines (Net: +2477, Total: 4101 across 42 files)
- **Read-to-Write Ratio:** 0.60 | **AST-to-View Ratio:** 0.93 | **Targeted Inspection Ratio:** 0.95

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (9 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (18 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Upfront Boolean Predicate Naming (`CDE-PYT-016`):** Check predicate prefixes (`is_`, `has_`, `can_`) on new Pydantic boolean fields during Design-Freeze (`is_inheriting_perspective` vs `inherit_perspective_scaling`) to avoid cross-layer spec/model/test renames during WP1.
- **Value of Independent Read-Only Audit (`HRN-TSK-001`):** The independent `research` subagent caught two real defects before QA: (1) `project_static_image_drawing` using raw `base_scale` instead of `calculate_perspective_scale` for `MovingImageDrawingModel` drawboxes on `GamePane`, and (2) missing two-tier spinner dispatch (`P-CDE-QT6-013`) in `PlayerInspector`.
- **User Documentation Traceability (`P-DOC-SPC-008` / `P-DOC-SPC-009`):** Always cite Feature IDs (`F-*`) rather than Constraint IDs (`F-*-C-*`) in `docs/user/` guides.


## V. Post-Implementation & Archiving
- [ ] Archive session logs and move task to `docs/engineering/tasks/archive/`.
