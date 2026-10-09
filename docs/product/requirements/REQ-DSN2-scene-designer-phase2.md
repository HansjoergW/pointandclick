---
id: REQ-DSN2-SCENE-DESIGNER-PHASE2
title: "Technical Requirements: Standalone Scene Designer (Phase 2 Preview & State Injection)"
type: requirement
status: approved
description: Technical requirements specification for the Standalone PySide6 Scene Designer Phase 2, covering subprocess game preview execution, process lifecycle management, exit suppression, simulation context configuration dialog, and SaveGameDataModel state injection.
tags: [requirement, technical, designer, scene-editor, pyside6, subprocess, preview, simulation, savegame]
prefix: REQ-DSN2
---

# Technical Requirements: Standalone Scene Designer (Phase 2 Preview & State Injection)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - PRD: [PRD: Standalone Visual Scene Editor (docs/product/prd/scene-editor.md)](../prd/scene-editor.md) (`PRD-EDT-006`, `PRD-EDT-007`)
  - Architectural Decision Record: [ADR-009: Standalone PySide6 Scene Editor Architecture (docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)](../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md) (`Room / Scene`, `Walkbox`, `Hotspot`, `Inventory Item`, `Inventory State`)
  - Savegame Data Models: `pacframework.core.savegame.models.SaveGameDataModel`

---

## REQ-DSN2-001: Subprocess Engine Preview Runner & Process Lifecycle
* **Status:** Implemented
* **Type:** Functional / Reliability
* **References:** `PRD-EDT-006`, `ADR-009`
* **Technical Description:**
  `pacdesigner.preview.subprocess_runner.SubprocessPreviewRunner` must manage the execution lifecycle of game preview instances using `PySide6.QtCore.QProcess`:
  1. **Non-Blocking Launch:** Starts the engine as a separate child process via `poetry run pac run ...` or directly executing `python -m <game_module> --project <root>`.
  2. **Dedicated CLI Command for Scene Preview:** The engine CLI layer (`pacframework.cli`) provides a `pac preview` command (or flags on `pac run`) supporting `--scene <path_or_id>`, `--state-file <path>`, `--disable-menu`, and `--isolate-scene` (suppressing scene changes).
  3. **Process Supervision:** Emits signals on process start, state change, and exit (`started`, `finished(exit_code)`, `error_occurred(error_str)`).
  4. **Output Capture & Logging:** Standard output and standard error from the child process are forwarded to the editor's output log or status bar.
  5. **Guaranteed Clean Teardown:** The runner stops and terminates any running child process when the user clicks "Stop Preview", when launching a new preview session, or when the `MainWindow` closes (`closeEvent`).
* **Technical Acceptance Criteria:**
  * [x] AC-1: Pressing `F5` or clicking the "Play / Preview" toolbar button launches the preview runner asynchronously without blocking the PySide6 UI thread.
  * [x] AC-2: Crashing the child engine process (e.g., simulating a script error) emits an error signal, updates the editor status bar, and leaves `pacdesigner` fully responsive.
  * [x] AC-3: Clicking "Stop Preview" or triggering `F5` while running cleanly terminates the child process.
  * [x] AC-4: Closing the editor window while a preview process is running terminates the child process without leaving orphaned processes.

---

## REQ-DSN2-002: Scene Boundary Isolation & Exit Hotspot Suppression
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-006`
* **Technical Description:**
  When previewing an isolated scene, authors need to test interactions without accidentally triggering scene changes to neighbor rooms:
  1. The preview launch configuration includes an `isolate_scene: bool` flag (default `True`).
  2. In isolated mode, the engine's `InteractionCoordinator` or `HotspotActionRegistry` overrides actions of type `change_scene` / `exit_to` or suppresses `SceneChangeRequestedEvent`.
  3. Instead of transitioning to another room, the engine displays an informative feedback message (e.g. floating debug notification or log: `"Scene change to '<target_scene>' suppressed in preview mode"`).
* **Technical Acceptance Criteria:**
  * [x] AC-1: Launching the game in preview mode with `--isolate-scene` ensures the player cannot leave the active scene through exit hotspots.
  * [x] AC-2: Interacting with an exit hotspot triggers walk-to and facing behavior normally, but halts execution before scene transition.
  * [x] AC-3: The engine logs a debug warning or toast notification indicating that the scene exit was suppressed.

---

## REQ-DSN2-003: UI Chrome & Menu Deactivation in Preview Mode
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-006`
* **Technical Description:**
  In preview mode, authors want maximum focus on the scene viewport, walkbox geometry, and entity collision:
  1. The preview runner supports a `--disable-menu` flag passed to the engine.
  2. When set, `GameEnvironmentBuilder` / `GameUIBuilder` disables standard menu hotkeys (e.g. `ESC` menu modal) or hides the menu button HUD elements.
  3. The inventory HUD remains active if items are configured, but can optionally be toggled off.
* **Technical Acceptance Criteria:**
  * [x] AC-1: When `--disable-menu` is active, pressing `ESC` does not open the main menu overlay.
  * [x] AC-2: The game window renders purely the scene canvas, dialogue subtitles (if triggered), and inventory bar.

---

## REQ-DSN2-004: Simulation Context & State Injection via SaveGame Mechanism
* **Status:** Implemented
* **Type:** Technical / Architecture
* **References:** `PRD-EDT-007`
* **Technical Description:**
  Rather than writing bespoke initialization logic for every engine subsystem, the preview launcher leverages the existing `SaveGameDataModel` and `SaveLoadCoordinator` architecture:
  1. The editor packages the preview run configuration into a temporary `SaveGameDataModel` payload:
     - `scene_id`: Selected scene ID.
     - `player_position`: Selected spawn point `[x, y]` or entrance coordinates.
     - `player_facing`: Initial direction (`down`, `up`, `left`, `right`).
     - `inventory`: List of item IDs selected in the run configuration.
     - `ink_state`: Serialized dictionary/string with initial Ink variable states.
     - `custom_data`: Metadata flags including `{"preview_mode": True, "isolate_scene": True}`.
  2. The payload is written to a temporary JSON file (e.g. `.pac_preview_state.json` in the project cache / temp directory).
  3. The engine starts and immediately executes state restoration from this file, utilizing existing `GameLoadedEvent` handlers in `PACGameplayView` and `NarrativeCoordinator`.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Launching preview writes a valid `SaveGameDataModel` JSON payload.
  * [x] AC-2: Upon engine launch, the player character spawns at the exact injected `[x, y]` coordinates.
  * [x] AC-3: The player's inventory immediately contains all injected item IDs upon scene setup.
  * [x] AC-4: Story conditions in Ink evaluate according to the injected variables (e.g. dialogues branching as if a puzzle was solved).

---

## REQ-DSN2-005: Run & Simulation Settings Dialog (`RunConfigurationDialog`)
* **Status:** Implemented
* **Type:** Functional (UI)
* **References:** `PRD-EDT-007`, `ADR-009`
* **Technical Description:**
  `pacdesigner.preview.run_dialog.RunConfigurationDialog` (subclassing `PySide6.QtWidgets.QDialog`) provides an authoring UI to inspect and configure preview launch parameters:
  1. **Spawn Point Selection:** Dropdown listing all scene entrances defined in the scene file, plus an "Active Cursor / Custom [x, y]" coordinate override.
  2. **Inventory Checklist:** Multi-select checklist populated dynamically from the project's item database (`items.json`), allowing instant checking/unchecking of items.
  3. **Variable Overrides Table:** Key-value table allowing addition, removal, and value editing of story variables (e.g. `variable_name: bool / int / str`).
  4. **Mode Toggles:** Checkboxes for "Isolate Scene (suppress exits)", "Disable Main Menu", and "Launch Fullscreen".
  5. **Persistence:** Configuration is saved per scene or project in editor settings (`.pacdesigner/preview_config.json`) so designers do not need to reconfigure flags between consecutive preview runs.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Dialog opens via `Run -> Run Configuration...` menu and toolbar config button.
  * [x] AC-2: All project items from `items.json` appear in the inventory list with their localized or canonical names.
  * [x] AC-3: Checking items adds them to the injected inventory list.
  * [x] AC-4: Adding variable rows in the table serializes into the injected narrative state.
  * [x] AC-5: Settings persist across editor sessions for the current scene.
