---
id: SPEC-DSN-COMMAND-UNDO
context_id: DSN-COMMAND-UNDO
title: "Scene Designer Command History, Atomic Undo/Redo, and Dirty Tracking"
type: specification
status: ACTIVE
description: "Command history lifecycle via QUndoStack, batching atomic actions such as vertex drags and transformations with dirty state tracking."
last_updated: 2027-01-02
tags: [specification, designer, commands, undo, redo, dirty_state]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-PROJECT-IO
  - SPEC-DSN-SHELL
---

# SPEC-DSN-COMMAND-UNDO: Scene Designer Command History, Atomic Undo/Redo, and Dirty Tracking

## Context

### Scope & Boundaries
- **In Scope:** Command history management (`QUndoStack`), concrete designer command classes (`BaseCommand`, `AddHotspotCommand`, `DeleteHotspotCommand`, `ModifyHotspotCommand`, `DeleteVertexCommand`, `InsertVertexCommand`, `TranslateVerticesCommand`), atomic action batching during multi-handle drags, clean/dirty state signaling, and undo/redo shortcut handling.
- **Out of Scope:** Canvas graphics item coordinate transformations (handled by `DSN-CANVAS`), inspector widget updates (handled by `DSN-INSPECTOR`), menu bar action triggers (handled by `DSN-SHELL`), and writing scenes to disk (handled by `DSN-PROJECT-IO`).

### Narrative Story
> **As a** game designer making edits to a scene,
> **I want to** freely experiment with geometry adjustments, coordinate shifts, and object additions with instant, atomic Undo (`Ctrl+Z`) and Redo (`Ctrl+Shift+Z`),
> **So that** I can roll back accidental mistakes safely without corrupting scene topology or losing uncommitted changes.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Canvas tools instantiate and push commands onto the undo stack upon user gestures.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Inspector property edits create atomic commands that push onto the shared stack.
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — Document clean state synchronizes with file save actions and dirty indicator.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Edit menu actions and window title dirty asterisk updates are driven by stack clean state.

---

## Features

### F-DSN-COMMAND-UNDO-001: Atomic Command History and Undo/Redo Stack
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `2f4aa`
- **References:** [Ref: Command Undo Architecture](#ref-command-undo-architecture), [UC-DSN-001](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

Directs command history lifecycle via QUndoStack, batching atomic actions such as vertex drags and transformations with dirty state tracking.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-COMMAND-UNDO-001-C-001` | Dragging multiple selected vertices must commit exactly one atomic undo command upon mouse release. | `IMPLEMENTED` | `true` | `e6219` |
| `F-DSN-COMMAND-UNDO-001-C-002` | Clean undo stack state must synchronize with DocumentContext dirty flag. | `IMPLEMENTED` | `true` | `6029a` |
| `F-DSN-COMMAND-UNDO-001-C-003` | `UpdateDrawingSizeCommand` and `UpdateDrawingPositionCommand` atomically mutate and reverse unified `(width, height)` (including clearing to `None` for 1:1 native size) and `static_img_object` bottom-center `position` (`PixelPoint`), emitting `drawing_changed` and synchronizing Inspector and all canvas panes on Undo/Redo (superseding `UpdateDrawingDrawboxCommand` and `UpdateDrawingScaleCommand`). | `IMPLEMENTED` | `true` | `23b62` |

### F-DSN-COMMAND-UNDO-002: Reversible Hotspot Lifecycle and Manipulation Commands
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `89803`
- **References:** [Ref: Hotspot Commands Architecture](#ref-hotspot-commands-architecture)

Provides concrete reversible commands for adding, updating, and removing hotspot entities on the canvas.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-COMMAND-UNDO-002-C-001` | Undoing an added hotspot removes it cleanly from DocumentContext and canvas drawing manager. | `IMPLEMENTED` | `true` | `5ee90` |
| `F-DSN-COMMAND-UNDO-002-C-002` | Redoing an added hotspot restores its exact geometry, actions, and metadata. | `IMPLEMENTED` | `true` | `7c0ec` |
| `F-DSN-COMMAND-UNDO-002-C-003` | `UpdateHotspotPropertyCommand` atomically mutates and reverses `name`, `name_key`, `walk_to`, `enabled`, `visible_if`, and `actions` (supporting explicit clearing of optional fields to `None` via an unset sentinel) on both standalone `HotspotModel` and embedded `EmbeddedHotspotModel` targets, emitting `hotspot_changed` and (for embedded targets) `drawing_changed`. | `IMPLEMENTED` | `true` | `56cce` |
| `F-DSN-COMMAND-UNDO-002-C-004` | `AddHotspotActionCommand`, `UpdateHotspotActionCommand`, and `RemoveHotspotActionCommand` atomically add, edit, and remove individual `(verb, payload)` entries on both standalone and embedded hotspots, restoring the exact prior key presence and value on Undo and emitting `hotspot_changed` (plus `drawing_changed` for embedded targets). | `IMPLEMENTED` | `true` | `46a53` |

### F-DSN-COMMAND-UNDO-003: Atomic Walkbox Vertex Insertion and Deletion Commands
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `99025`
- **References:** [Ref: Vertex Commands Architecture](#ref-vertex-commands-architecture)

Provides atomic undoable commands for inserting and deleting walkbox vertices without polygon shape corruption.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-COMMAND-UNDO-003-C-001` | Undoing a vertex deletion restores the vertex at its precise original index and coordinate. | `IMPLEMENTED` | `true` | `83215` |
| `F-DSN-COMMAND-UNDO-003-C-002` | Deleting a vertex is rejected by the command if the resulting polygon would contain fewer than 3 vertices. | `IMPLEMENTED` | `true` | `2ec36` |

### F-DSN-COMMAND-UNDO-004: Window-Level Undo Forwarding from Focused Input Editors
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `192b3`
- **References:** [Ref: Command Undo Architecture](#ref-command-undo-architecture)

Direct dispatch of global Ctrl+Z undo and Ctrl+Y / Ctrl+Shift+Z redo when focus is held within coordinate spinboxes, line edits, or form fields.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-COMMAND-UNDO-004-C-001` | Pressing Ctrl+Z while keyboard focus resides inside a coordinate spinbox or property field immediately triggers DocumentContext undo without requiring focus loss. | `IMPLEMENTED` | `true` | `95b6a` |
| `F-DSN-COMMAND-UNDO-004-C-002` | Pressing Ctrl+Y or Ctrl+Shift+Z while keyboard focus resides inside an inspector field immediately triggers DocumentContext redo without requiring focus loss. | `IMPLEMENTED` | `true` | `204fb` |

---

## References

### Ref: Command Undo Architecture
- Implementation: `src/pacdesigner/commands/` and `src/pacdesigner/state/document_context.py`.
- Architectural context: `docs/product/architecture/subsystems/scene_designer.md`.

### Ref: Hotspot Commands Architecture
- Implementation: `src/pacdesigner/commands/add_hotspot_command.py`, `delete_hotspot_command.py`, and `modify_hotspot_command.py`.

### Ref: Vertex Commands Architecture
- Implementation: `src/pacdesigner/commands/insert_vertex_command.py`, `delete_vertex_command.py`, and `translate_vertices_command.py`.
