---
id: SPEC-DSN-INSPECTOR
context_id: DSN-INSPECTOR
title: "Scene Designer Property Inspectors and Contextual Panels"
type: specification
status: DRAFT
description: "Context-sensitive property inspectors for modifying selected scene entities, hotspots, walkboxes, and movement trajectories."
last_updated: 2026-10-18
tags: [specification, designer, inspector, properties, panels]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-SHELL
---

# SPEC-DSN-INSPECTOR: Scene Designer Property Inspectors and Contextual Panels

## Context

### Scope & Boundaries
- **In Scope:** Property inspector panel framework (`InspectorPanel`), specialized property sections (`DrawingInspector`, `HotspotInspector`, `WalkboxInspector`, `MovementInspectorRegistry`, `EllipseMovementSection`, `PatrolMovementSection`), two-tier coordinate spinners with atomic undo integration, polygon coordinate detail tables, and bidirectional synchronization with active canvas selections.
- **Out of Scope:** Direct rendering of gizmos on the canvas (handled by `DSN-CANVAS`), undo stack lifecycle (handled by `DSN-COMMAND-UNDO`), dock window management (handled by `DSN-SHELL`), and tree view hierarchy rendering (handled by `DSN-HIERARCHY`).

### Narrative Story
> **As a** game designer configuring scene objects,
> **I want to** select any entity, hotspot, walkbox, or movement path and inspect or fine-tune its properties in an organized panel,
> **So that** I can adjust coordinates, IDs, interaction verbs, and movement patrol points with numeric precision.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Property adjustments in inspector panels update visual canvas items in-place.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Inspector property edits create atomic commands on the shared undo stack.
- [SPEC-DSN-HIERARCHY](./DSN-HIERARCHY.md) — Selection events in the tree hierarchy populate the active inspector.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Hosts the inspector dock panel within the application window layout.

---

## Features

### F-DSN-INSPECTOR-001: Context-Sensitive Scene Entity and Geometry Property Inspection
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `aecb7`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides context-sensitive property inspectors for modifying selected scene entities, hotspots, walkboxes, and movement trajectories.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-001-C-001` | Coordinate inputs in inspector sections update target canvas items dynamically during editing. | `DRAFT` | `false` | `b472e` |
| `F-DSN-INSPECTOR-001-C-002` | Inspector sections register dynamically via MovementInspectorRegistry. | `DRAFT` | `false` | `04610` |

---

## References

### Ref: Inspector Architecture
- Architecture reference: `src/pacdesigner/inspector/` and `src/pacdesigner/inspector/movement/`.
