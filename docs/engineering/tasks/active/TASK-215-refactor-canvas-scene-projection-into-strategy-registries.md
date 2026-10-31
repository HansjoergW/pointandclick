---
id: TASK-215
title: Refactor Canvas Scene Projection into Strategy Registries
type: task
status: in_progress
task_type: REFACTORING
description: "Refactor canvas scene projection away from procedural if/isinstance branching into extensible projection strategy registries for drawings, movements, and layer geometries using the Two-Tier Registry pattern."
tags: [task, refactoring, designer, canvaspane, projection, registry]
---

# TASK-215: Refactor Canvas Scene Projection into Strategy Registries

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:**
  - Architecture: [ADR-012](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md), [ADR-014](../../../product/architecture/adr/ADR-014-canvas-projection-strategy-registries.md)
  - Specification: [DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md) (specifically `F-DSN-CANVAS-001-C-005`, `F-DSN-CANVAS-001-C-006`)
  - Subsystem: [Scene Designer Canvas](../../../product/architecture/subsystems/scene_designer_canvas.md#33-scene-projection-pipeline-two-tier-registry-architecture)
  - Active Guidelines: [doc/engineering/guidelines/](../../../engineering/guidelines/) (specifically CDE-PYT-018, CDE-TST-001, CDE-TST-011)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `c64baeb9-c1aa-4ca1-9814-626a28366d06`
  - **Preparation Logs:** [TASK-215-preparation-logs.zip](../archive/TASK-215-preparation-logs.zip)
  - **Implementation Conversation ID:** `c64baeb9-c1aa-4ca1-9814-626a28366d06`
  - **Retrospective Conversation ID:** `None`

---

## SECTION I: WHAT (Design & Requirements)

### 1. Goal & Context
During the evolution of `SceneProjectionBuilder` and its submodules (`geometry_projection.py`, `drawable_projection.py`), scene projection accumulated procedural `if/isinstance` type-branching:
- Procedural branching in `create_drawable_element` based on drawing model types (`StaticImageDrawingModel`, `AnimatedSpriteDrawingModel`).
- Procedural branching in `_resolve_movement_gizmo` on movement configs (`PatrolMovementConfig`, `EllipseMovementConfig`) to construct trajectory guides.
- Procedural branching on concrete canvas element classes in `SceneProjectionBuilder._on_layer_visibility_changed` (`isinstance(wb, WalkboxElement)`, etc.).

This procedural branching prevents clean, open-closed extensibility, tightly couples the projection coordinator to every concrete domain model class, and makes adding new drawing types, custom entities, or movement gizmos error-prone.

The goal of this task is to refactor the projection pipeline to follow the **Two-Tier Registry with Shared Config Models** architecture established in **ADR-014**:
1. Polymorphic projector strategies registered via `pacframework.core.registries.ComponentRegistry`.
2. Shared binding key (`type_name` and Pydantic `config_model`) bridging framework runtime models and designer visual representations.
3. Fail-safe graceful fallback strategy for external/game custom models lacking designer gizmos (`StationaryMovement`, `FallbackBoundingBoxDrawable`).
4. Strict protocol-based element updates eliminating `isinstance` checks in `SceneProjectionBuilder`.

### 2. Functional & Technical Acceptance Criteria
- [ ] `create_drawable_element` dispatches projection through `drawing_projector_registry` without procedural `isinstance` branching.
- [ ] Movement gizmo creation dispatches through `movement_trajectory_registry` without procedural `isinstance` branching.
- [ ] Unregistered external drawing models gracefully degrade to a fallback bounding box drawable without raising exceptions.
- [ ] Unregistered external movement configs gracefully degrade to `StationaryMovement` without raising exceptions.
- [ ] `SceneProjectionBuilder` uses uniform `CanvasElement` protocol calls (`set_visible_in_game_pane`, `set_visible_in_guide_pane`) for layer visibility dispatch without checking concrete element classes.
- [ ] All source and test modules strictly respect the $\le 400$ LOC ceiling (`CDE-PYT-018`, `CDE-TST-011`).
- [ ] Unit test paths follow bi-directional mirroring strictly under `tests/functional/unit/pacdesigner/canvaspane/registries/` (`CDE-TST-001`).
- [ ] Existing functional tests in `tests/functional/unit/pacdesigner/canvaspane/` pass with 100% backward compatibility.

### 3. Architecture & Design Specification

#### 3.1 Work Packages (WP Breakdown)
- **WP1: Registry Infrastructure & Protocols (`src/pacdesigner/canvaspane/registries/`)**
  - Implement `drawing_registry.py` and `movement_registry.py` wrapping `ComponentRegistry`.
  - Implement `protocols.py` defining functional factory protocols:
    - `DrawingProjectorCallable: (*, config: DrawingBaseModel, context: DocumentContext, drawing_id: str, scene_height: float, layer_visible: bool) -> DrawableElement`
    - `MovementTrajectoryProjectorCallable: (*, config: MovementConfig, scene_height: float, render_y_offset: float) -> MovementGizmo`
  - Implement fallback factories: `project_fallback_drawable` and `create_stationary_gizmo`.
- **WP2: Default Strategy Implementations & Bootstrap (`drawing_strategies.py`, `movement_strategies.py`, `bootstrap.py`)**
  - Extract and register `project_static_image_element` and `project_animated_sprite_element`.
  - Extract and register `create_patrol_trajectory_gizmo` and `create_ellipse_trajectory_gizmo`.
  - Provide `register_default_canvas_projectors()` and `reset_canvas_projector_registries()` for test hygiene.
- **WP3: Refactor Projection Builder & Submodules (`projection/`, `projection_builder.py`)**
  - Update `drawable_projection.py` to route through registries.
  - Refactor `SceneProjectionBuilder` layer visibility handlers to invoke polymorphic protocol setters on `CanvasElement`.
- **WP4: Targeted Verification & Quality Gate**
  - Add comprehensive unit tests in `tests/functional/unit/pacdesigner/canvaspane/registries/` mirroring all registry submodules.
  - Verify all existing canvaspane unit and functional tests pass.

#### 3.2 Module Size Pre-Flight Check
| Target Module / Test File | Current LOC | Estimated $\Delta$ | Projected LOC | Status / Decomposition Plan |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/canvaspane/registries/__init__.py` | 0 (New) | +30 | ~30 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/registries/protocols.py` | 0 (New) | +50 | ~50 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/registries/drawing_registry.py` | 0 (New) | +80 | ~80 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/registries/movement_registry.py` | 0 (New) | +80 | ~80 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | 0 (New) | +140 | ~140 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/registries/movement_strategies.py` | 0 (New) | +70 | ~70 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/registries/bootstrap.py` | 0 (New) | +60 | ~60 | Safe ($\le 400$) |
| `src/pacdesigner/canvaspane/projection/drawable_projection.py` | 270 | -90 | ~180 | Decomposed & reduced (Safe) |
| `src/pacdesigner/canvaspane/projection_builder.py` | 191 | -15 | ~176 | Reduced (Safe) |
| `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_registry.py` | 0 (New) | +120 | ~120 | Safe ($\le 400$) |
| `tests/functional/unit/pacdesigner/canvaspane/registries/test_movement_registry.py` | 0 (New) | +100 | ~100 | Safe ($\le 400$) |
| `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | 328 | +10 | ~338 | Monitored ($\le 400$) |
| `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | 172 | +0 | ~172 | Safe ($\le 400$) |

---

## SECTION II: HOW (Implementation Details)

### 1. Architectural Decomposition & File Plan
All new files are placed in `src/pacdesigner/canvaspane/registries/` and mirrored under `tests/functional/unit/pacdesigner/canvaspane/registries/`.

### 2. Step-by-Step Execution Plan
1. **Pre-flight Check:** Verify clean git working tree and test baseline.
2. **WP1 & WP2:** Implement `registries/` module with protocols, registries, strategies, fallback handlers, and bootstrap logic.
3. **WP3:** Refactor `drawable_projection.py` and `projection_builder.py` to route through the registries.
4. **WP4:** Implement mirrored unit tests in `tests/functional/unit/pacdesigner/canvaspane/registries/`.
5. **Quality Gate:** Run `--preflight` static check and full project QA gate `poetry run python run_qa.py`.

---

## SECTION III: QA (Quality Assurance)

### 1. Preflight Static Analysis
- [ ] `poetry run python run_qa.py --preflight` passes (Ruff Format, Ruff Lint, Pyright).

### 2. Targeted Functional Verification
- [ ] `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
- [ ] `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`
- [ ] `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py`
- [ ] `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/registries/`

### 3. Full Project Verification Gate
- [ ] `poetry run python run_qa.py` passes all test suites and coverage requirements.
