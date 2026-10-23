---
id: SPEC-DSN-HIERARCHY
context_id: DSN-HIERARCHY
title: "Scene Designer Hierarchy Tree View and Entity Organization"
type: specification
status: ACTIVE
description: "Interactive tree view reflecting entity layers, walkboxes, and hotspots with bidirectional canvas selection synchronization."
last_updated: 2026-10-20
tags: [specification, designer, hierarchy, tree_view, entities]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-SHELL
---

# SPEC-DSN-HIERARCHY: Scene Designer Hierarchy Tree View and Entity Organization

## Context

### Scope & Boundaries
- **In Scope:** Scene hierarchy tree model (`SceneTreeModel`), tree view widget (`SceneTreeView`), tree nodes (`TreeNode`), structural entity categorization (scenery backgrounds/foregrounds/drawings, player navigation start points, entrances, walkboxes, and hotspots), bidirectional selection synchronization between the tree and canvas items, granular data update signaling, and layer visibility checkboxes.
- **Out of Scope:** Direct manipulation of geometry vertices (handled by `DSN-CANVAS`), property forms and numeric editors (handled by `DSN-INSPECTOR`), undo history recording and command execution (handled by `DSN-COMMAND-UNDO`), and window dock management (handled by `DSN-SHELL`).

### Narrative Story
> **As a** game designer managing complex scenes with numerous overlapping objects,
> **I want to** view and navigate all scene items in a structured hierarchy tree,
> **So that** I can easily find, select, hide, or organize entities, walkboxes, and hotspots regardless of canvas zoom or stacking order.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Tree selection synchronously highlights items on the canvas, and vice versa.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Node reordering or deletion dispatches through undo commands.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Tree selection changes drive which inspector panel is displayed.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Hosts the hierarchy dock panel within the application shell layout.

---

## Features

### F-DSN-HIERARCHY-001: Scene Element Hierarchy Tree Navigation
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `af015`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides the hierarchical scene tree model and view displaying all elements in the active scene with selection synchronization driving the active canvas edit plane.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-001-C-001` | Tree view categorizes loaded scene elements under structured groups for Scenery, Player & Navigation, and Hotspots. | `IMPLEMENTED` | `true` | `34b04` |
| `F-DSN-HIERARCHY-001-C-002` | Selecting a tree node sets the single active document selection, displaying its properties in inspector and activating its interactive handles on canvas Edit Plane. | `DEFINED` | `false` | `cbe72` |
| `F-DSN-HIERARCHY-001-C-003` | Entity selection occurs strictly via the tree view, with canvas clicks over passive items never stealing or mutating tree selection. | `DEFINED` | `false` | `3f66d` |
| `F-DSN-HIERARCHY-001-C-004` | Tree view enforces strict SingleSelection mode where selecting an entity activates its interactive handles on the canvas Edit Plane. | `DEFINED` | `false` | `05088` |
| `F-DSN-HIERARCHY-001-C-005` | Entity selection is cleared strictly by clicking empty space in the hierarchy tree view; clicks on empty canvas areas never deselect. | `DEFINED` | `false` | `5467e` |

### F-DSN-HIERARCHY-002: Granular Model Updates and Document Synchronization
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `46129`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides granular update handling for modified scene entities without resetting the complete tree model.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-002-C-001` | Modifying entity properties emits targeted dataChanged signals without triggering full tree model resets. | `IMPLEMENTED` | `true` | `bf813` |
| `F-DSN-HIERARCHY-002-C-002` | Undoing or redoing scene modifications reflects updated titles and entity counts in the hierarchy tree. | `DEFINED` | `false` | `5d473` |

### F-DSN-HIERARCHY-003: Layer and Entity Visibility Toggles in Hierarchy
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `9c9e3`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides individual visibility checkboxes in the hierarchy tree strictly for leaf entity items, with parent category headers non-checkable.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-003-C-001` | Every individual scene item (each drawing, walkbox, hotspot, entrance, and player start) provides an independent checkbox to toggle its canvas visibility. | `DEFINED` | `false` | `e2bba` |
| `F-DSN-HIERARCHY-003-C-002` | Foreground layer tree item provides a visibility checkbox that defaults to unchecked (hidden) upon loading a scene. | `DEFINED` | `false` | `e96d2` |
| `F-DSN-HIERARCHY-003-C-003` | Parent category headers (e.g. Scenery, Drawings, Hotspots) do not display checkboxes; visibility checkboxes are restricted strictly to concrete entity items. | `DEFINED` | `false` | `5412f` |
| `F-DSN-HIERARCHY-003-C-004` | Selecting a hidden tree entity automatically enables its visibility checkbox so its visuals and edit handles become immediately visible on canvas. | `DEFINED` | `false` | `c9a52` |
| `F-DSN-HIERARCHY-003-C-005` | Tree items provide visual styling reflecting canvas visibility with dimmed text or status icons when unchecked. | `DEFINED` | `false` | `675d7` |


### F-DSN-HIERARCHY-004: Scene Entity Hierarchy Drag-and-Drop Reordering
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `c98da`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Supports reordering scene entity stacking and hierarchy via interactive drag-and-drop actions.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-004-C-001` | Dragging drawing or hotspot tree items reorders items in the underlying scene definition. | `DEFINED` | `false` | `3ac94` |
| `F-DSN-HIERARCHY-004-C-002` | Reordering operations execute via QUndoCommand to support atomic undo and redo. | `DEFINED` | `false` | `49fbc` |

---

## References

### Ref: Hierarchy Architecture
- Architecture reference: `src/pacdesigner/hierarchy/`.
- Technical implementation: `SceneTreeModel` in `src/pacdesigner/hierarchy/scene_tree_model.py` and `SceneTreeView` in `src/pacdesigner/hierarchy/scene_tree_view.py`.
