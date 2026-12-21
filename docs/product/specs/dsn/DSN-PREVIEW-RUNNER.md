---
id: SPEC-DSN-PREVIEW-RUNNER
context_id: DSN-PREVIEW-RUNNER
title: "Scene Designer Gameplay Preview Subprocess and Debug Configuration"
type: specification
status: ACTIVE
description: "Standalone game subprocess preview execution using configured scene, player position, and debug overrides."
last_updated: 2026-10-19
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
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — Saves dirty scene data or exports temporary scene configurations prior to preview launch.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Run menu and preview toolbar button dispatch preview start and stop requests.

---

## Features

### F-DSN-PREVIEW-RUNNER-001: Isolated Subprocess Game Scene Preview Execution
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `7fc96`
- **References:** [Ref: Preview Runner Architecture](#ref-preview-runner-architecture)

Launches standalone game engine subprocess preview instances directly from the designer without blocking the PySide6 UI thread.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-001-C-001` | Preview subprocess executes asynchronously without freezing or blocking the designer UI thread. | `IMPLEMENTED` | `true` | `09063` |
| `F-DSN-PREVIEW-RUNNER-001-C-002` | Crashing or terminating the preview child process leaves the editor window fully responsive. | `IMPLEMENTED` | `true` | `15339` |
| `F-DSN-PREVIEW-RUNNER-001-C-003` | Closing the designer window automatically terminates any active preview child process without leaving orphaned processes. | `IMPLEMENTED` | `true` | `ac841` |

### F-DSN-PREVIEW-RUNNER-002: Scene Boundary Isolation and Exit Hotspot Suppression
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `ddf6d`
- **References:** [Ref: Preview Runner Architecture](#ref-preview-runner-architecture)

Allows previewing an isolated scene by intercepting and suppressing room transition events on exit hotspots.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-002-C-001` | Interacting with exit hotspots in isolated mode halts scene transitions and logs an informative notification. | `IMPLEMENTED` | `true` | `350c7` |

### F-DSN-PREVIEW-RUNNER-003: UI Chrome and Menu Deactivation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f78ca`
- **References:** [Ref: Preview Runner Architecture](#ref-preview-runner-architecture)

Suppresses main menu hotkeys and menu overlays during preview mode for focused scene testing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-003-C-001` | Pressing ESC in preview mode does not trigger the main game menu overlay when menu deactivation is active. | `IMPLEMENTED` | `true` | `ed189` |
| `F-DSN-PREVIEW-RUNNER-003-C-002` | When menu deactivation is active, the top HUD menu bar is not instantiated or rendered and save/load/pause menu modals are suppressed. | `IMPLEMENTED` | `true` | `f0fe4` |

### F-DSN-PREVIEW-RUNNER-004: Simulation Context and State Injection
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `62f9c`
- **References:** [Ref: Preview Runner Architecture](#ref-preview-runner-architecture)

Injects simulation context including initial player coordinates, inventory items, and story variables via a temporary SaveGameDataModel payload.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-004-C-001` | Packages configured player coordinates, inventory items, and variable overrides into a temporary savegame JSON file. | `IMPLEMENTED` | `true` | `7d33c` |
| `F-DSN-PREVIEW-RUNNER-004-C-002` | The engine loads the temporary savegame state on launch, restoring player spawn position and inventory state immediately. | `IMPLEMENTED` | `true` | `afd35` |

### F-DSN-PREVIEW-RUNNER-005: Run Configuration Dialog
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `2c069`
- **References:** [Ref: Preview Runner Architecture](#ref-preview-runner-architecture)

Provides an authoring dialog to inspect and configure preview launch parameters including spawn points, inventory checklists, and variable overrides.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-005-C-001` | Run configuration dialog lists all defined scene entrances alongside custom coordinate overrides. | `IMPLEMENTED` | `true` | `8de6e` |
| `F-DSN-PREVIEW-RUNNER-005-C-002` | Inventory checklist dynamically populates from the active project items.json database. | `IMPLEMENTED` | `true` | `c4a35` |
| `F-DSN-PREVIEW-RUNNER-005-C-003` | Preview configuration settings persist per scene across editor sessions. | `IMPLEMENTED` | `true` | `e628a` |

---

## References

### Ref: Preview Runner Architecture
- Architecture reference: `src/pacdesigner/preview/` (`subprocess_runner.py`, `run_dialog.py`, `state_builder.py`, `variable_extractor.py`).
- Design Record: [ADR-009: Standalone PySide6 Scene Editor Architecture](../../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md).
