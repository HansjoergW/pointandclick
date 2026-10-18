---
id: SPEC-DSN-PREVIEW-RUNNER
context_id: DSN-PREVIEW-RUNNER
title: "Scene Designer Gameplay Preview Subprocess and Debug Configuration"
type: specification
status: DRAFT
description: "Standalone game subprocess preview execution using configured scene, player position, and debug overrides."
last_updated: 2026-10-18
tags: [specification, designer, preview, runner, subprocess, debug]
related_specs:
  - SPEC-DSN-PROJECT-IO
  - SPEC-DSN-SHELL
---

# SPEC-DSN-PREVIEW-RUNNER: Scene Designer Gameplay Preview Subprocess and Debug Configuration

## Context

### Scope & Boundaries
- **In Scope:** Subprocess preview execution framework (`SubprocessPreviewRunner`), preview configuration model (`PreviewConfigModel`), preview state builder (`PreviewStateBuilder`), and runtime configuration dialog (`RunConfigurationDialog`) allowing designers to launch the game engine targeting the active scene with custom start coordinates and debug flags.
- **Out of Scope:** The underlying game engine runtime loop itself (handled by `FW-SCENE-RUNTIME` / `pacframework`), menu action triggers (handled by `DSN-SHELL`), and scene YAML serialization (handled by `DSN-PROJECT-IO`).

### Narrative Story
> **As a** game designer testing walkbox pathfinding and hotspot interactions,
> **I want to** trigger a one-click scene preview directly from the designer with configurable start positions,
> **So that** I can instantly verify how the player character navigates the scene in the real Arcade engine without manually launching the CLI.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — Saves dirty scene data or exports temporary scene configurations prior to preview launch.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Run menu and preview toolbar button dispatch preview start and stop requests.

---

## Features

### F-DSN-PREVIEW-RUNNER-001: Isolated Subprocess Game Scene Preview Execution
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `145e0`
- **References:** [Ref: Preview Runner Architecture](#ref-preview-runner-architecture)

Launches standalone game subprocess preview from within the designer using configured scene, player position, and debug overrides.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-001-C-001` | Preview subprocess executes in an isolated process without blocking designer UI. | `DRAFT` | `false` | `0856d` |
| `F-DSN-PREVIEW-RUNNER-001-C-002` | Preview launch arguments dialog allows setting custom initial player coordinates and flags. | `DRAFT` | `false` | `45020` |

---

## References

### Ref: Preview Runner Architecture
- Architecture reference: `src/pacdesigner/preview/`.
