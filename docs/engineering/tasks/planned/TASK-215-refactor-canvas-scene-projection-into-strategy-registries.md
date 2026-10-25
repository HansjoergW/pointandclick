---
id: TASK-215
title: Refactor Canvas Scene Projection into Strategy Registries
type: task
status: planned
task_type: REFACTORING
description: "Refactor canvas scene projection away from procedural if/isinstance branching into extensible projection strategy registries for drawings, movements, and layer geometries."
tags: [task, refactoring, designer, canvaspane, projection, registry]
---

# TASK-215: Refactor Canvas Scene Projection into Strategy Registries

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Architecture: [ADR-012](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
  - Specification: [DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md)
  - Active Guidelines: [doc/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d7e79dfe-5f58-4d67-ba17-f321ca53912b`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`

---

## SECTION I: WHAT (Design & Requirements)

### 1. Goal & Context
During the evolution of `SceneProjectionBuilder` and its submodules (`geometry_projection.py`, `drawable_projection.py`), scene projection logic accumulated widespread `if/isinstance` type-branching:
- Branching on drawing model types (`AnimatedSpriteDrawingModel`, `MovingImageDrawingModel`, `StaticImageDrawingModel`).
- Branching on movement models (`PatrolMovementModel`, `EllipseMovementModel`) to construct trajectory guides.
- Branching on canvas element classes during visibility updates and event propagation.

This procedural branching prevents clean, open-closed extensibility via registries, tightly couples the projection coordinator to every concrete domain model class, and makes adding new drawing types, custom entities, or movement gizmos error-prone.

The goal of this task is to refactor the projection pipeline to use a **Projection Strategy Registry** pattern:
1. Polymorphic projector strategies registered by domain model type (e.g. `DrawingProjectorRegistry`, `MovementTrajectoryRegistry`).
2. Uniform element interfaces where canvas elements self-manage layer visibility and rendering updates without external `isinstance` checks.
3. Clean extensibility for upcoming EditorPane and new drawing/movement types without modifying coordinator code.

### 2. High-Level Scope
- Define projector protocols (`DrawingProjector`, `MovementTrajectoryProjector`, `GeometryProjector`).
- Implement default strategy implementations for all existing drawing models, movements, and navigation geometry.
- Introduce `ProjectionRegistry` providing decoupled registration and lookup.
- Refactor `SceneProjectionBuilder` and projection submodules to delegate exclusively to the registries.
- Ensure 100% parity with existing GamePane and GuidePane projections and unit tests.

---

## SECTION II: HOW (Implementation Details)
*(To be populated during detailed task elaboration / implementation)*

---

## SECTION III: QA (Quality Assurance)
*(To be executed upon implementation)*
