---
id: TASK-216
title: Support Global Scene Perspective Scaling with Entity Overrides
type: task
status: ready_to_implement
task_type: FEATURE_IMPLEMENTATION
description: "Allow defining a global default perspective_scaling in scene.scenery that Player and moving/animated Drawings inherit by default, with explicit Custom Override and Disabled modes, GuidePane horizon lines, and Designer override notices."
tags: [task, feature_implementation, scene, perspective_scaling, environment, drawings, player]
---

# TASK-216: Support Global Scene Perspective Scaling with Entity Overrides

## metadata
- **Status:** READY_TO_IMPLEMENT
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
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None

---

## I. WHAT (Definition & Scope)

### 1. Goal
Define a single room-level `perspective_scaling` (`y_near`, `scale_near`, `y_far`, `scale_far`) on `scene.scenery` so `Player` and moving/animated `Drawings` (`animated_sprite`, `moving_image`) automatically inherit the room's optical depth horizon by default based on their ground projection (`self.y`), while allowing any entity (including `Player`) to define a **Custom Override** or explicitly **Disable** perspective scaling. In `pacdesigner`, expose global perspective scaling in `SceneEnvironmentInspector`, render dashed `y_near`/`y_far` reference lines on `GuidePane`, provide a 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) with non-blocking informational notices in `PlayerInspector` and `DrawingPerspectiveSection`, and keep `GamePane` in 1:1 parity with `pacframework`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Scene & Entity Models (`pacframework.core.scene`):** `SceneryModel` supports optional `perspective_scaling: PerspectiveScalingModel | None = None`; `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` each declare `inherit_perspective_scaling: bool = True`. Exported JSON schemas (`pac schema export`) reflect the new fields.
- [ ] **Canonical Resolution Hierarchy (`resolve_perspective_scaling`):** All `MovingEntity`-backed entities (`PlayerCharacterEntity`, `AnimatedSpriteDrawable`, `MovingImageDrawable`) resolve effective scaling uniformly using absolute `[scale_near .. scale_far]` semantics:
  1. Explicit entity `perspective_scaling != None` → **Custom Override** (overrides scene global).
  2. `perspective_scaling is None` and `inherit_perspective_scaling is True` → **Inherit** `scene.scenery.perspective_scaling` (or fall back to `entity.scale` if scene global is unset).
  3. `perspective_scaling is None` and `inherit_perspective_scaling is False` → **Disabled** (always use `entity.scale`).
- [ ] **Scene Environment Inspector (`SceneEnvironmentInspector`):** Exposes a checkable Scene Global Perspective Scaling section (`y_near`, `scale_near`, `y_far`, `scale_far`) using two-tier spinner dispatch (`P-CDE-QT6-013`) and committing changes via atomic `UpdateScenePerspectiveScalingCommand` (`QUndoCommand`).
- [ ] **Entity & Player 3-Mode Inspectors (`PlayerInspector`, `DrawingPerspectiveSection`):** Expose a 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) with atomic undo/redo, displaying inherited scene values in `Inherit` mode and a non-blocking informational notice when overriding or disabling a configured scene global perspective scaling.
- [ ] **Canvas Parity & `GuidePane` Horizon Lines (`pacdesigner.canvaspane`):** `GamePane` renders `PlayerCharacterElement` and `DrawableElement` using `resolve_perspective_scaling` (refreshing live on `environment_changed`), and `GuidePane` renders two non-interactive horizontal dashed reference lines across scene width at `y_near` and `y_far` (zero text labels, per `F-DSN-CANVAS-009-C-003`) whenever `scene.scenery.perspective_scaling` is set.
- [ ] **Documentation & E2E Coverage Synchronization:** Specs (`FW-SCENE-RENDERING`, `DSN-CANVAS`, `DSN-INSPECTOR`), Use Cases + `e2e_coverage.yaml`, architecture subsystem docs, and user documentation (`docs/user/framework/`, `docs/user/designer/`) are updated and pass all compliance checks.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-003-C-004` | Constraint | `SceneryModel.perspective_scaling`, `inherit_perspective_scaling`, and canonical `resolve_perspective_scaling` hierarchy | [ ] | [ ] | [ ] |
| `F-DSN-CANVAS-008-C-015` | Constraint | `GamePane` `PlayerCharacterElement` and `DrawableElement` live parity via `resolve_perspective_scaling` | [ ] | [ ] | [ ] |
| `F-DSN-CANVAS-009-C-016` | Constraint | `GuidePane` non-interactive dashed `y_near`/`y_far` horizon reference lines across scene width | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-009-C-004` | Constraint | `PlayerInspector` 3-mode perspective selector, inherited readout, and override/disabled info notice | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-011-C-003` | Constraint | `DrawingPerspectiveSection` 3-mode perspective selector, inherited readout, and override/disabled info notice | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-012-C-006` | Constraint | `SceneEnvironmentInspector` Scene Global Perspective Scaling section with atomic `UpdateScenePerspectiveScalingCommand` | [ ] | [ ] | [ ] |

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
      inherit_scene_scaling: bool,
      scene_scaling: PerspectiveScalingModel | None,
  ) -> PerspectiveScalingModel | None: ...
  ```
- **`src/pacdesigner/commands/scene_property_commands.py`:**
  - `UpdateScenePerspectiveScalingCommand(*, context: DocumentContext, perspective_scaling: PerspectiveScalingModel | None, text: str = "Update Scene Perspective Scaling")`
  - `UpdatePlayerPropertyCommand`: add optional keyword-only `inherit_perspective_scaling: bool | None = None` (sentinel-safe so `None` preserves existing value, while explicit `True`/`False` updates `player.inherit_perspective_scaling`).
- **`src/pacdesigner/commands/drawing_perspective_commands.py`:**
  - `UpdateDrawingPerspectiveScalingCommand`: add optional keyword-only `inherit_perspective_scaling: bool | None = None` alongside `perspective_scaling: PerspectiveScalingModel | None` (with explicit `update_scaling: bool = True` or passing both values atomically from `DrawingPerspectiveSection`).
- **`src/pacdesigner/canvaspane/elements/perspective_horizon_element.py`:**
  - `PerspectiveHorizonElement(CanvasElement)`: renders two horizontal dashed lines at `scene_height - y_near` and `scene_height - y_far` spanning `[0.0, scene_width]` strictly in `draw_guide_pane(painter=..., scene_model=...)`. No text labels, no hit-testing, no `GamePane`/`EditorPane` output.

#### Work Packages (Sequential Execution Plan)
- **WP1 — Framework Core Models, Resolution Helper & Runtime Wiring:**
  - Implement `resolve_perspective_scaling` in `drawings.py`; add `SceneryModel.perspective_scaling`, `PlayerSceneModel.inherit_perspective_scaling`, `AnimatedSpriteDrawingModel.inherit_perspective_scaling`, `MovingImageDrawingModel.inherit_perspective_scaling`.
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
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)
*(To be executed upon implementation)*

---

## IV. Retrospective & Efficiency Analysis
- None

---

## V. Post-Implementation & Archiving
- [ ] Archive session logs and move task to `docs/engineering/tasks/archive/`.
