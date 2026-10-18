---
id: SPEC-DSN-COMMAND-UNDO
context_id: DSN-COMMAND-UNDO
title: "Scene Designer Command History, Atomic Undo/Redo, and Dirty Tracking"
type: specification
status: DRAFT
description: "Command history lifecycle via QUndoStack, batching atomic actions such as vertex drags and transformations with dirty state tracking."
last_updated: 2026-10-18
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
- **In Scope:** Command history management (`QUndoStack`), concrete designer command classes (`BaseCommand`, `AddHotspotCommand`, `DeleteVertexCommand`, `InsertVertexCommand`, `TranslateVerticesCommand`), atomic action batching during multi-handle drags, clean/dirty state signaling, and undo/redo shortcut handling.
- **Out of Scope:** Canvas graphics item coordinate transformations (handled by `DSN-CANVAS`), inspector widget updates (handled by `DSN-INSPECTOR`), menu bar action triggers (handled by `DSN-SHELL`), and writing scenes to disk (handled by `DSN-PROJECT-IO`).

### Narrative Story
> **As a** game designer making edits to a scene,
> **I want to** freely experiment with geometry adjustments, coordinate shifts, and object additions with instant, atomic Undo (`Ctrl+Z`) and Redo (`Ctrl+Shift+Z`),
> **So that** I can roll back accidental mistakes safely without corrupting scene topology or losing uncommitted changes.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Canvas tools instantiate and push commands onto the undo stack upon user gestures.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Inspector property edits create atomic commands that push onto the shared stack.
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — Document clean state synchronizes with file save actions and dirty indicator.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Edit menu actions and window title dirty asterisk updates are driven by stack clean state.

---

## Features

### F-DSN-COMMAND-UNDO-001: Atomic Command History and Undo/Redo Stack
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `2f4aa`
- **References:** [Ref: Command Undo Architecture](#ref-command-undo-architecture)

Directs command history lifecycle via QUndoStack, batching atomic actions such as vertex drags and transformations with dirty state tracking.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-COMMAND-UNDO-001-C-001` | Dragging multiple selected vertices must commit exactly one atomic undo command upon mouse release. | `DRAFT` | `false` | `e6219` |
| `F-DSN-COMMAND-UNDO-001-C-002` | Clean undo stack state must synchronize with DocumentContext dirty flag. | `DRAFT` | `false` | `6029a` |

---

## References

### Ref: Command Undo Architecture
- Architecture reference: `src/pacdesigner/commands/` and `src/pacdesigner/state/document_context.py`.
