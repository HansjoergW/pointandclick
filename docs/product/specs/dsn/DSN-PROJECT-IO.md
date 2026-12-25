---
id: SPEC-DSN-PROJECT-IO
context_id: DSN-PROJECT-IO
title: "Scene Designer Workspace Project Resolution, Document Context, and YAML I/O"
type: specification
status: ACTIVE
description: "Project workspace resolution, scene YAML reading, and formatting with strict flow sequence rules for coordinates."
last_updated: 2026-12-24
tags: [specification, designer, project, yaml, io, formatting, workspace, staging]
related_specs:
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-PREVIEW-RUNNER
  - SPEC-DSN-SHELL
---

# SPEC-DSN-PROJECT-IO: Scene Designer Workspace Project Resolution, Document Context, and YAML I/O

## Context

### Scope & Boundaries
- **In Scope:** Project root and assets discovery (`ProjectResolver`), active scene document lifecycle state container (`DocumentContext`), universal YAML serialization with custom emitter (`CustomYamlDumper`, `FlowSequence`), adherence to engine schema standards (e.g. compact `[x, y]` flow sequences), workspace settings management (`.pac/workspace.json`), per-scene preferences (`.pac/scenes/<scene_id>.json`), shadow preview staging (`.pac/staging/`), external file modification detection, and asset staging.
- **Out of Scope:** Application window file menu actions (handled by `DSN-SHELL`), undo/redo history tracking (handled by `DSN-COMMAND-UNDO`), and launching previews (handled by `DSN-PREVIEW-RUNNER`).

### Narrative Story
> **As a** game designer opening and saving scenes,
> **I want to** load project folders, retain my window layout and scene zoom/guide preferences across sessions, and test unsaved staged modifications safely in preview mode without polluting version-controlled game data,
> **So that** version control diffs remain clean, git conflicts are minimized, and scenes seamlessly load into the framework engine.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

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
| `F-DSN-PROJECT-IO-001-C-001` | Accepts an explicit CLI project argument or automatically detects the project root from the current working directory. | `IMPLEMENTED` | `true` | `fdad0` |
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
| `F-DSN-PROJECT-IO-002-C-003` | Saved YAML strictly validates against the engine `SceneModel` schema without errors. | `IMPLEMENTED` | `true` | `aade4` |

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
| `F-DSN-PROJECT-IO-003-C-002` | Preserves scene data model integrity across undo and redo command stack transitions. | `IMPLEMENTED` | `true` | `84855` |

### F-DSN-PROJECT-IO-004: Workspace Configuration and Session State Persistence
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3f629`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Manages workspace-level project settings in .pac/workspace.json including project root, last opened scene, recent scenes, window layout geometry, major pane visibility, and global preview runner configurations.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-004-C-001` | Persists workspace-level configuration to a dedicated .pac/workspace.json file in the active project root. | `IMPLEMENTED` | `true` | `876ec` |
| `F-DSN-PROJECT-IO-004-C-002` | Restores and updates last opened scene and recent scenes list across designer sessions. | `IMPLEMENTED` | `true` | `afc3c` |
| `F-DSN-PROJECT-IO-004-C-003` | Restores global window geometry, splitter sizes, and major pane visibility across designer sessions without per-scene layout jumping. | `IMPLEMENTED` | `true` | `2c69d` |
| `F-DSN-PROJECT-IO-004-C-004` | Automatically opens the last accessed scene from workspace settings on application startup, gracefully falling back to a clean canvas if the scene file is missing. | `IMPLEMENTED` | `true` | `ab4cc` |

### F-DSN-PROJECT-IO-005: Per-Scene Editor Settings and Guide Preferences
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `eeec1`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Manages scene-specific editor preferences in .pac/scenes/<scene_id>.json including canvas camera zoom and pan offsets, selective guide layer visibilities, grid spacing and snap settings, and scene tree expansion states.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-005-C-001` | Persists scene-specific editor preferences in modular .pac/scenes/<scene_id>.json files isolated from runtime scene YAML files. | `IMPLEMENTED` | `true` | `cf9ea` |
| `F-DSN-PROJECT-IO-005-C-002` | Restores canvas camera zoom factor, pan coordinates, and selective guide layer visibility independently for each scene. | `IMPLEMENTED` | `true` | `aa003` |
| `F-DSN-PROJECT-IO-005-C-003` | Restores grid spacing and grid snap toggles specific to the opened scene without modifying global editor preferences. | `DRAFT` | `false` | `f4cd6` |
| `F-DSN-PROJECT-IO-005-C-004` | Gracefully handles missing or renamed scene entities referenced in scene settings by discarding invalid references with non-blocking user notifications. | `IMPLEMENTED` | `true` | `add65` |
| `F-DSN-PROJECT-IO-005-C-005` | Automatically persists scene viewport, guide layer visibility, and grid settings to .pac/scenes/<scene_id>.json upon scene change or application shutdown. | `IMPLEMENTED` | `true` | `54426` |

### F-DSN-PROJECT-IO-006: Scene Staging and Transient Undo Lifecycle
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `288a6`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Manages in-memory document staging, transient undo/redo lifecycle, and shadow preview execution before explicit disk write.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-006-C-001` | In-memory scene modifications do not alter production scene YAML files until an explicit save command is executed. | `IMPLEMENTED` | `true` | `61085` |
| `F-DSN-PROJECT-IO-006-C-002` | Preview runner executes using a temporary staging file serialized under .pac/staging/ when dirty in-memory modifications exist. | `IMPLEMENTED` | `true` | `5aad2` |
| `F-DSN-PROJECT-IO-006-C-003` | Undo and redo command stacks are strictly transient and scoped to the active in-memory session, clearing upon scene close or save. | `IMPLEMENTED` | `true` | `9d77c` |
| `F-DSN-PROJECT-IO-006-C-004` | Automatically stages newly imported assets and scene models into .pac/staging/ for preview execution, and cleans up staging files upon save, scene switch, or clean application exit. | `IMPLEMENTED` | `true` | `c7e13` |
| `F-DSN-PROJECT-IO-006-C-005` | Monitors active scene disk files for external modifications and prompts the user to reload from disk or retain the in-memory version. | `IMPLEMENTED` | `true` | `625bd` |
| `F-DSN-PROJECT-IO-006-C-006` | Prompts the user with a confirmation dialog offering Save, Do not Save, or Cancel when switching scenes with unsaved in-memory modifications. | `IMPLEMENTED` | `true` | `5d237` |
| `F-DSN-PROJECT-IO-006-C-007` | Initializes brand-new scenes in memory with a default scene template without immediately writing an empty scene YAML file to disk until the first user save. | `IMPLEMENTED` | `true` | `75e67` |
| `F-DSN-PROJECT-IO-006-C-008` | Terminates active preview subprocesses gracefully when closing the designer or switching between scenes before staging files are deleted. | `IMPLEMENTED` | `true` | `91a36` |

### F-DSN-PROJECT-IO-007: New Scene Initialization and First-Save Persistence
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `4aa76`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Initializes a brand-new schema-valid `SceneModel` in memory via a lightweight creation dialog (Scene ID and optional background image) and handles first-save persistence and workspace scene-list synchronization.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-007-C-001` | Prompts the user with a New Scene dialog accepting a non-empty, trimmed `Scene ID` matching `^[A-Za-z0-9_-]+$` that is unique across existing project scene IDs and scene filenames, plus an optional `background_image` selected via `ScopedAssetPicker`; cancelling the dialog leaves the active scene unchanged. | `IMPLEMENTED` | `true` | `5f22c` |
| `F-DSN-PROJECT-IO-007-C-002` | Initializes the new `SceneModel` in memory with a default 4-vertex `Walkbox` (`walkbox_1`, integer `PixelPolygon` per `DR-007` sized to the selected background or project virtual resolution fallback `1920x1080`), a `Player` `start_point` (`PixelPoint`) inside `walkbox_1` per `DR-001`, empty `hotspots`, and the selected optional `background_image` without writing to disk until the first explicit save. | `IMPLEMENTED` | `true` | `af641` |
| `F-DSN-PROJECT-IO-007-C-003` | Marks the newly initialized in-memory scene as dirty (`file_path=None`, `is_dirty=True`), clears the undo stack, and stops any running preview subprocess prior to switching into the new scene. | `IMPLEMENTED` | `true` | `b8c85` |
| `F-DSN-PROJECT-IO-007-C-004` | Invoking Save (`Ctrl+S`) on an unsaved new scene (`file_path=None`) opens the Save Scene As dialog pre-populated with `<project_root>/assets/scenes/[<zone>/]<scene_id>/scene.yaml` and creates the Scene Bundle directory along with `backgrounds/` and `objects/` subdirectories on save, then updates `file_path`, clears the dirty state, refreshes the project scene list, and selects the saved scene. | `IMPLEMENTED` | `true` | `69c55` |

### F-DSN-PROJECT-IO-008: Unsaved Changes Guard on Application Exit and Destructive Transitions
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `aa163`
- **References:** [Ref: Project IO Architecture](#ref-project-io-architecture)

Guards all destructive document-exit transitions - including application shutdown (`closeEvent` / `File -> Exit`), scene switching, new scene creation, and project switching - against accidental loss of unsaved in-memory modifications.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PROJECT-IO-008-C-001` | Intercepts window close events (`closeEvent`, `File -> Exit`, `Ctrl+Q`, window close button) and prompts with a `Save`, `Discard`, or `Cancel` confirmation dialog whenever the active scene has unsaved modifications (`is_dirty=True`). | `IMPLEMENTED` | `true` | `3b0e5` |
| `F-DSN-PROJECT-IO-008-C-002` | Applies the same `Save`, `Discard`, or `Cancel` unsaved-changes guard consistently before replacing the active scene via `New Scene...`, `Open Scene...`, toolbar scene combobox selection (reverting the combobox selection on cancel/abort), or `Open Project...`. | `IMPLEMENTED` | `true` | `89999` |
| `F-DSN-PROJECT-IO-008-C-003` | Choosing `Save` triggers `Save Scene` (or `Save Scene As...` when `file_path` is unset) and aborts the transition (`event.ignore()` on exit) if the user cancels the save dialog or if saving fails. | `IMPLEMENTED` | `true` | `95765` |
| `F-DSN-PROJECT-IO-008-C-004` | Choosing `Discard` discards in-memory modifications, stops any active preview subprocess, persists workspace/scene UI settings, cleans up `.pac/staging/`, and completes the exit or transition; choosing `Cancel` aborts the exit or transition with the dirty scene intact. | `IMPLEMENTED` | `true` | `6b014` |
| `F-DSN-PROJECT-IO-008-C-005` | Allows application exit and document transitions to proceed immediately without prompting when no scene is loaded or the active scene has no unsaved modifications (`is_dirty=False`). | `IMPLEMENTED` | `true` | `b4d7c` |

---

## References

### Ref: Project IO Architecture
- Architecture reference: `src/pacdesigner/state/` (`project_resolver.py`, `document_context.py`, `scene_io.py`, `yaml_dumper.py`).
- Subsystem Architecture: [Scene Designer Workspace & Configuration Architecture](../../architecture/subsystems/scene_designer_workspace_and_config.md).
- Design Record: [ADR-009: Standalone PySide6 Scene Editor Architecture](../../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md).
