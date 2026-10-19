---
id: SPEC-DSN-PROJECT-IO
context_id: DSN-PROJECT-IO
title: "Scene Designer Workspace Project Resolution, Document Context, and YAML I/O"
type: specification
status: DRAFT
description: "Project workspace resolution, scene YAML reading, and formatting with strict flow sequence rules for coordinates."
last_updated: 2026-10-18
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

### F-DSN-PROJECT-IO-001: Project Workspace Resolution and Structured YAML Serialization
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `d719b`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Handles project workspace resolution, scene YAML reading, and formatting with strict flow sequence rules for coordinates.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-001-C-001` | Saved scene YAML files must format coordinate pairs as compact flow sequences. | `DRAFT` | `false` | `ccdf7` |
| `F-DSN-PROJECT-IO-001-C-002` | Project resolver detects assets relative to project root without absolute path coupling. | `DRAFT` | `false` | `ee71a` |

---

## References

### Ref: Project IO Architecture
- Architecture reference: `src/pacdesigner/state/` (`project_resolver.py`, `document_context.py`, `yaml_dumper.py`).
