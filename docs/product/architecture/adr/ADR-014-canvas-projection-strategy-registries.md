---
id: ARC-ADR-014-CANVAS-PROJECTION-STRATEGY-REGISTRIES
title: "ADR-014: Canvas Scene Projection Strategy Registries"
type: architecture
status: approved
description: Architectural Decision Record establishing the Two-Tier Strategy Registry pattern for Scene Designer canvas projection, decoupling domain models from visual element instantiation.
date: 2026-10-31
tags: [adr, architecture, designer, canvaspane, projection, registries, strategy]
---

# ADR-014: Canvas Scene Projection Strategy Registries

## Status
Accepted

## Context
The Scene Designer canvas architecture (introduced in [ADR-012](ADR-012-scene-designer-canvas-3-pane-architecture.md)) relies on `SceneProjectionBuilder` and its projection helpers (`drawable_projection.py`, `geometry_projection.py`) to transform domain models (`DocumentContext`, `DrawingBaseModel`, `MovementConfig`) into visual `CanvasElement` instances in `CanvasSceneModel`.

As new drawing and movement types were introduced (such as `StaticImageDrawingModel`, `AnimatedSpriteDrawingModel`, `PatrolMovementConfig`, `EllipseMovementConfig`), the projection pipeline accumulated procedural branching:
1. **Drawing Models:** `create_drawable_element` explicitly branches on `isinstance(model, StaticImageDrawingModel)` and `isinstance(model, AnimatedSpriteDrawingModel)`. Adding future drawing types (such as vector shapes, light overlays, particle emitters) forces modifications to the central projection function, violating the Open-Closed Principle.
2. **Movement Trajectories:** `_resolve_movement_gizmo` explicitly branches via `isinstance` on concrete movement configurations (`PatrolMovementConfig`, `EllipseMovementConfig`) to instantiate corresponding trajectory guides (`PatrolTrajectoryGuide`, `EllipseTrajectoryGuide`).
3. **Layer & Element Projection:** `SceneProjectionBuilder` performs hardcoded type checking when updating element visibilities and geometries on layer toggles (`isinstance(wb, WalkboxElement)`, etc.).

This procedural coupling tightly binds the projection coordinator to every concrete domain configuration model, creates friction for upcoming drawing types and custom editor elements, and bloats module sizes.

## Decision: Two-Tier Registry with Shared Config Models

We refactor the canvas scene projection pipeline to use decoupled **Strategy Registries** built on top of the framework's existing `ComponentRegistry` base infrastructure:

### 1. Two-Tier Registry Architecture & Reusing `ComponentRegistry`
Rather than creating bespoke ad-hoc dictionary registries, the designer leverages `pacframework.core.registries.ComponentRegistry[TComponent, TConfig]`:
- **Shared Binding Key:** Both the runtime framework registries (`movement_registry`, `drawable_registry`) and designer registries (`movement_gizmo_registry`, `drawing_projector_registry`) register against the **identical string `type_name`** (e.g. `"patrol"`, `"ellipse"`, `"static_image"`) and the **identical Pydantic `config_model`**.
- **Clean Layer Boundary:** 
  - `pacframework` registers runtime engine controllers (`MovementController`, `BaseDrawableRenderer`) with zero Qt dependencies.
  - `pacdesigner` registers visual projection and interaction gizmos (`MovementTrajectoryProjector`, `DrawingProjector`) with PySide6/QPainter dependencies.
  - Neither layer pollutes the other; the domain schema in `pacframework.core` serves as the sole shared contract.

### 2. Strategy Protocols & Registries

Rather than introducing heavy, stateful Strategy classes, the designer registries store **functional factories** registered with `ComponentRegistry[TConfig, TComponent]`:

1. **Drawing Projector Registry (`drawing_projector_registry`):**
   ```python
   # Factory callable signature:
   def project_drawing_element(
       *,
       config: DrawingBaseModel,
       context: DocumentContext,
       drawing_id: str,
       scene_height: float,
       layer_visible: bool,
   ) -> DrawableElement: ...
   ```
   - Module singleton `drawing_projector_registry = ComponentRegistry[DrawingBaseModel, DrawableElement]()`.
   - Dispatch resolves via `drawing_projector_registry.create(config=model, context=context, ...)`, resolving by matching `type(model)` to the registered `config_model`.
   - Built-in factories for `StaticImageDrawingModel` and `AnimatedSpriteDrawingModel`.

2. **Movement Trajectory Registry (`movement_trajectory_registry`):**
   ```python
   # Factory callable signature:
   def create_movement_gizmo(
       *,
       config: MovementConfig,
       scene_height: float,
       render_y_offset: float = 0.0,
   ) -> MovementGizmo: ...
   ```
   - Module singleton `movement_trajectory_registry = ComponentRegistry[MovementConfig, MovementGizmo]()`.
   - Built-in factories for `PatrolMovementConfig` and `EllipseMovementConfig`.

### 3. Graceful Fallback Strategy for External / Custom Components
When third-party games or extensions define custom runtime movement controllers or drawing types without registering a designer-specific projection strategy:
- **Unknown Movement:** Defaults to `StationaryMovement` (displaying the ground pivot crosshair and base position drag handle, ensuring entity placement remains fully editable).
- **Unknown Drawable:** Defaults to `FallbackBoundingBoxDrawable` (rendering a dashed bounding box with the entity name and ground pivot), preventing editor crashes while visually indicating missing asset preview.

### 4. Uniform Canvas Element Protocols
`SceneProjectionBuilder` communicates exclusively through standard `CanvasElement` protocol methods:
- Direct invocation of `set_visible_in_game_pane` and `set_visible_in_guide_pane` on elements without inspecting concrete classes (`isinstance(elem, WalkboxElement)`, etc.).
- Module singletons include clean `reset()` hooks for unit test fixtures.

## Consequences

### Positive
- **Open-Closed Extensibility:** External packages and plugins register custom drawables and movement gizmos using standard `register(...)` decorators.
- **Unified Schema Contract:** Shared Pydantic models guarantee consistency between runtime Arcade game execution and Qt-based scene designer preview.
- **Fail-Safe Robustness:** The graceful degradation fallback guarantees the designer never crashes when opening scenes containing custom game components lacking editor plugins.
- **Strict Layer Isolation:** `pacframework` remains completely headless and free of PySide6/Qt code.
- **Maintainable Module Sizes:** Projection logic decomposes into single-responsibility strategies under 400 LOC (CDE-PYT-018).

### Negative / Trade-offs
- Two separate registrations are needed for components with custom designer representations (runtime controller vs. designer gizmo).
- Requires a standard bootstrap registry initialization routine in `pacdesigner`.
