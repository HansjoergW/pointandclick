---
id: SPEC-DSN-PROJECT-IO
context_id: DSN-PROJECT-IO
title: "Scene Designer Workspace Project Resolution, Document Context, and YAML I/O"
type: specification
status: ACTIVE
description: "Project workspace resolution, scene YAML reading, and formatting with strict flow sequence rules for coordinates."
last_updated: 2026-10-19
tags: [specification, designer, project, yaml, io, formatting]
related_specs:
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-PREVIEW-RUNNER
  - SPEC-DSN-SHELL
---

# SPEC-DSN-PROJECT-IO: Scene Designer Workspace Project Resolution, Document Context, and YAML I/O

## Context

### Scope & Boundaries
- **In Scope:** Project root and assets discovery (`ProjectResolver`), active scene document lifecycle state container (`DocumentContext`), universal YAML serialization with custom emitter (`CustomYamlDumper`, `FlowSequence`), and adherence to engine schema standards (e.g. compact `[x, y]` flow sequences).
- **Out of Scope:** Application window file menu actions (handled by `DSN-SHELL`), undo/redo history tracking (handled by `DSN-COMMAND-UNDO`), and launching previews (handled by `DSN-PREVIEW-RUNNER`).

### Narrative Story
> **As a** game designer opening and saving scenes,
> **I want to** load project folders, discover background art automatically, and save scene files in clean, human-readable YAML format with compact coordinate pairs,
> **So that** version control diffs remain clean, git conflicts are minimized, and scenes seamlessly load into the framework engine.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Document clean state synchronizes with the undo stack markClean() state.
- [SPEC-DSN-PREVIEW-RUNNER](./DSN-PREVIEW-RUNNER.md) — Resolves project python executable and scene paths for preview launch.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — File open, save, and save-as actions invoke project I/O methods.

---

## Features

### F-DSN-PROJECT-IO-001: Project Workspace Root Discovery and Asset Resolution
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `cb612`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Discovers project root directories, scans available scene files, and resolves relative asset paths for backgrounds and sprites deterministically.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-001-C-001` | Accepts an explicit CLI project argument or automatically detects the project root from the current working directory. | `DEFINED` | `false` | `fdad0` |
| `F-DSN-PROJECT-IO-001-C-002` | Resolves all relative background and sprite paths relative to the active project root without absolute path coupling. | `IMPLEMENTED` | `true` | `a986c` |

### F-DSN-PROJECT-IO-002: Universal Scene YAML Serialization and Flow Sequences
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `561d6`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Serializes and deserializes scene definitions using PyYAML with custom emitter rules enforcing compact coordinate flow sequences.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-002-C-001` | Saved scene YAML files format all 2D coordinate pairs as compact flow sequences. | `IMPLEMENTED` | `true` | `80f04` |
| `F-DSN-PROJECT-IO-002-C-002` | Saving a scene clears the dirty indicator in the window title and status bar. | `IMPLEMENTED` | `true` | `60a57` |
| `F-DSN-PROJECT-IO-002-C-003` | Saved YAML strictly validates against engine JSON schema scene.schema.json without errors. | `DEFINED` | `false` | `98a9b` |

### F-DSN-PROJECT-IO-003: Active Document Context State Container
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `561e1`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Provides a central document context managing the loaded scene data model, dirty state tracking, and fine-grained Qt change notifications.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-003-C-001` | Emits typed Qt signals upon scene property modifications, item selections, and dirty state transitions. | `IMPLEMENTED` | `true` | `3f606` |
| `F-DSN-PROJECT-IO-003-C-002` | Preserves scene data model integrity across undo and redo command stack transitions. | `DEFINED` | `false` | `84855` |

---

## References

### Ref: Project IO Architecture
- Architecture reference: `src/pacdesigner/state/` (`project_resolver.py`, `document_context.py`, `scene_io.py`, `yaml_dumper.py`).
- Design Record: [ADR-009: Standalone PySide6 Scene Editor Architecture](../../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md).
