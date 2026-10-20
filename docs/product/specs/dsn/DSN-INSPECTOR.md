---
id: SPEC-DSN-INSPECTOR
context_id: DSN-INSPECTOR
title: "Scene Designer Property Inspectors and Contextual Panels"
type: specification
status: ACTIVE
description: "Context-sensitive property inspectors for modifying selected scene entities, hotspots, walkboxes, and movement trajectories."
last_updated: 2026-10-20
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

### F-DSN-INSPECTOR-001: Context-Sensitive Property Inspector Container
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `15287`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a context-sensitive inspector container that dynamically switches between property forms based on active document selection.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-001-C-001` | Selection changes in DocumentContext dynamically mount the matching inspector form for Walkbox, Hotspot, or Drawing. | `IMPLEMENTED` | `true` | `64185` |
| `F-DSN-INSPECTOR-001-C-002` | Displays an informative empty placeholder when no editable element is selected. | `IMPLEMENTED` | `true` | `60eff` |
| `F-DSN-INSPECTOR-001-C-003` | External document modifications refresh the active inspector form in-place without losing focus. | `IMPLEMENTED` | `true` | `e0f4e` |

### F-DSN-INSPECTOR-002: Walkbox Polygon Inspector and Detail Editing
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e7010`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a specialized property editor for walkbox polygon metadata and vertex coordinate inspection.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-002-C-001` | Displays total vertex count and embeds a polygon detail widget bound to WalkboxPolygonAdapter. | `IMPLEMENTED` | `true` | `a9db5` |
| `F-DSN-INSPECTOR-002-C-002` | Numeric vertex coordinates update the active walkbox model dynamically via undo commands. | `IMPLEMENTED` | `true` | `7ce80` |

### F-DSN-INSPECTOR-003: Hotspot Property and Interaction Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `69b12`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a dedicated property editor for hotspot identifiers, localized names, walk-to positions, and custom boundaries.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-003-C-001` | Editing hotspot name or localized string key dispatches UpdateHotspotPropertyCommand on commit. | `IMPLEMENTED` | `true` | `a1eda` |
| `F-DSN-INSPECTOR-003-C-002` | Editing walk-to coordinate spinners updates the hotspot target point with atomic undo support. | `IMPLEMENTED` | `true` | `55db1` |
| `F-DSN-INSPECTOR-003-C-003` | Embeds a polygon detail widget for inspecting and modifying custom polygon hotspot boundaries. | `IMPLEMENTED` | `true` | `aa0f1` |

### F-DSN-INSPECTOR-004: Scenery Drawing Property Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `6ff64`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a property inspector for scenery drawings configuring draw type, asset paths, ground offsets, and obstacle footprints.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-004-C-001` | Displays drawing ID, type discriminator, asset image path, and game drawbox coordinates. | `IMPLEMENTED` | `true` | `b5eda` |
| `F-DSN-INSPECTOR-004-C-002` | Editing ground offset updates the visual Y draw offset for depth sorting and ground pivot alignment. | `IMPLEMENTED` | `true` | `66c9b` |
| `F-DSN-INSPECTOR-004-C-003` | Provides collision toggles and spinboxes for vertical obstacle depth and optional explicit obstacle width. | `IMPLEMENTED` | `true` | `cb39f` |

### F-DSN-INSPECTOR-005: Extensible Movement Trajectory Inspector Registry
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `0747d`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides an extensible registry decoupling movement trajectory inspector sub-widgets from the drawing inspector.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-005-C-001` | Movement trajectory sections register dynamically by discriminator string without coupling core engine to Qt. | `IMPLEMENTED` | `true` | `faf93` |
| `F-DSN-INSPECTOR-005-C-002` | Patrol movement section provides waypoint coordinate editing and traversal mode selection. | `IMPLEMENTED` | `true` | `be349` |
| `F-DSN-INSPECTOR-005-C-003` | Ellipse movement section provides numeric controls for center, horizontal/vertical radii, render offset, and drift limits. | `IMPLEMENTED` | `true` | `558cd` |

### F-DSN-INSPECTOR-006: Reusable Polygon Detail Table and Vertex Manipulation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `5214b`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a reusable polygon detail table and vertex manipulation widget bound via PolygonAdapterProtocol.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-006-C-001` | Displays vertices in a tabular format with indexed rows and double spinboxes for X and Y coordinates. | `IMPLEMENTED` | `true` | `d7e8d` |
| `F-DSN-INSPECTOR-006-C-002` | In-place coordinate updates preserve active spinbox instances when vertex count is unchanged. | `IMPLEMENTED` | `true` | `07c28` |
| `F-DSN-INSPECTOR-006-C-003` | Action buttons allow adding points, deleting points respecting minimum vertex count, and reordering vertex sequence. | `IMPLEMENTED` | `true` | `eec96` |
| `F-DSN-INSPECTOR-006-C-004` | Selecting a vertex on the canvas synchronizes and highlights the corresponding row in the detail table. | `IMPLEMENTED` | `true` | `14cf5` |

---

## References

### Ref: Inspector Architecture
- Architecture reference: `src/pacdesigner/inspector/`.
- Dynamic Container: `InspectorPanel` in `src/pacdesigner/inspector/inspector_panel.py`.
- Form Inspectors: `DrawingInspector`, `HotspotInspector`, `WalkboxInspector`.
- Polygon Detail: `PolygonDetailWidget` and `PolygonAdapterProtocol` in `src/pacdesigner/inspector/polygon_detail_widget.py` and `polygon_adapters.py`.
- Movement Sections: `MovementInspectorRegistry`, `EllipseMovementSection`, `PatrolMovementSection` in `src/pacdesigner/inspector/movement/`.
