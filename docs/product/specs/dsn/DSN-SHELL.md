---
id: SPEC-DSN-SHELL
context_id: DSN-SHELL
title: "Scene Designer Application Shell, Window Layout, and Action Dispatch"
type: specification
status: DRAFT
description: "Application window shell, dockable workspace layout management, menu bar hierarchy, toolbar action dispatch, and status bar coordinate feedback."
last_updated: 2026-10-18
tags: [specification, designer, shell, window, actions]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-PREVIEW-RUNNER
  - SPEC-DSN-PROJECT-IO
---

# SPEC-DSN-SHELL: Scene Designer Application Shell, Window Layout, and Action Dispatch

## Context

### Scope & Boundaries
- **In Scope:** Application window shell (`MainWindow`), dockable widget layout management (`LayoutManager`), menu bar hierarchy (File, Edit, View, Run, Help), main toolbar action triggers, status bar updates, and action dispatch coordinating subsystem requests.
- **Out of Scope:** Concrete graphics item rendering on the canvas (handled by `DSN-CANVAS`), undo/redo command execution mechanics (handled by `DSN-COMMAND-UNDO`), inspector widget forms (handled by `DSN-INSPECTOR`), scene tree model internal state (handled by `DSN-HIERARCHY`), preview subprocess launching (handled by `DSN-PREVIEW-RUNNER`), and YAML loading/saving disk serialization (handled by `DSN-PROJECT-IO`).

### Narrative Story
> **As a** game designer authoring adventure scenes,
> **I want to** access a structured desktop editor window with persistent dock panels, intuitive menu bars, and quick toolbar shortcuts,
> **So that** I can seamlessly navigate tools, open projects, toggle views, and trigger gameplay previews without visual clutter.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Main central canvas view hosted inside the shell layout.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Connects Edit menu actions (Undo/Redo) and shortcut keystrokes (`Ctrl+Z`, `Ctrl+Shift+Z`).
- [SPEC-DSN-HIERARCHY](./DSN-HIERARCHY.md) — Left dock widget showing scene element tree.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Right dock widget providing contextual property inspectors.
- [SPEC-DSN-PREVIEW-RUNNER](./DSN-PREVIEW-RUNNER.md) — Run menu actions launching game scene previews.
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — File menu actions triggering Open Project, Save Scene, and dirty indicators.

---

## Features

### F-DSN-SHELL-001: Application Window and Dockable Workspace Layout
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `b513c`
- **References:** [Ref: Shell Layout](#ref-shell-layout)

Provides the primary PySide6 application window containing a menu bar, customizable dock widgets for hierarchy and inspector panels, a central scene canvas, and a status bar displaying current tool and coordinate feedback.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SHELL-001-C-001` | Dock widgets must support dock, undock, and tabbed docking states without losing panel state. | `DRAFT` | `false` | `d6224` |
| `F-DSN-SHELL-001-C-002` | Status bar coordinates must update dynamically as the cursor moves across the central canvas. | `DRAFT` | `false` | `f259e` |

---

## References

### Ref: Shell Layout
- Architecture reference: `src/pacdesigner/app/main_window.py` and `src/pacdesigner/app/layout_manager.py`.
