---
id: SPEC-DSN-HIERARCHY
context_id: DSN-HIERARCHY
title: "Scene Designer Hierarchy Tree View and Entity Organization"
type: specification
status: DRAFT
description: "Interactive tree view reflecting entity layers, walkboxes, and hotspots with bidirectional canvas selection synchronization."
last_updated: 2026-10-18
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
- **In Scope:** Scene hierarchy tree model (`SceneTreeModel`), tree view widget (`SceneTreeView`), tree nodes (`TreeNode`), visual representation of layer categories (drawings, walkboxes, hotspots), and bidirectional selection synchronization between the tree and canvas items.
- **Out of Scope:** Direct manipulation of geometry vertices (handled by `DSN-CANVAS`), property forms (handled by `DSN-INSPECTOR`), undo history recording (handled by `DSN-COMMAND-UNDO`), and window dock management (handled by `DSN-SHELL`).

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
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `3cc65`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Displays scene elements as an interactive tree view reflecting entity layers, walkboxes, and hotspots with bidirectional canvas selection synchronization.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-001-C-001` | Selecting a tree item highlights and selects the corresponding graphics item on canvas. | `DRAFT` | `false` | `eb8a3` |
| `F-DSN-HIERARCHY-001-C-002` | Tree view reflects document changes immediately upon undo or redo. | `DRAFT` | `false` | `79a03` |

---

## References

### Ref: Hierarchy Architecture
- Architecture reference: `src/pacdesigner/hierarchy/`.
