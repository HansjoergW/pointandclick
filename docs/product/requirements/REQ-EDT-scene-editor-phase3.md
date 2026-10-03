---
id: REQ-SCENE-EDITOR-PHASE3
title: "Technical Requirements: Visual Scene Editor (Phase 3: Project Root Context & Scene Selection / Switcher)"
type: requirement
status: approved
description: Technical requirements specification for the Visual Scene Editor Phase 3, covering Project Root resolution (--project CLI option, game config & asset alignment), Scene Picker Modal Dialog with search/filter, and dynamic in-editor Scene Switching (Ctrl+O).
tags: [requirement, technical, editor, scene-editor, arcade, project-root, scene-picker, scene-switching, asset-alignment]
prefix: REQ-EDT3
---

# Technical Requirements: Visual Scene Editor (Phase 3: Project Root Context & Scene Selection / Switcher)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md)
  - Domain Rules: [docs/domain/domain_rules.md](../../domain/domain_rules.md) (`DR-004`, `DR-005`)
  - Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../architecture/subsystems/editor.md)
  - Phase 1 Requirements: [docs/product/requirements/REQ-EDT-scene-editor-phase1.md](./REQ-EDT-scene-editor-phase1.md)
  - Phase 2 Requirements: [docs/product/requirements/REQ-EDT-scene-editor-phase2.md](./REQ-EDT-scene-editor-phase2.md)

---

## REQ-EDT3-001: Project Root Context Resolution & CLI Option
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `REQ-SCENE-EDITOR-PHASE1`
* **Technical Description:**
  The Visual Scene Editor CLI command (`pac editor scene`) must support an explicit project root parameter (`-d` / `--project`), defaulting to the current working directory (`.`). When specified or inferred from the loaded scene file:
  - The project root directory is inspected for game configuration (`assets/config/game_config.yaml` or `config/game_config.yaml`).
  - An `EditorProjectContext` or enhanced `EditorContext` encapsulates this project root, ensuring that all asset lookups, audio directories, items files, and sprite manifest paths resolve against the target game project rather than the framework execution directory.
  - If a scene path is passed via `-p` / `--path` without an explicit `--project`, the project root is automatically inferred by scanning parent directories for `game_config.yaml` or `assets/` indicators.
* **Technical Acceptance Criteria:**
  * [x] AC-1: `pac editor scene` accepts `--project` / `-d` pointing to a game project directory (e.g. `./demo_game`).
  * [x] AC-2: If `--project` is omitted, the current working directory is used as default, or inferred if `--path` resides within a detectable project structure.
  * [x] AC-3: The active project root and detected game configuration are accessible via the editor context.

---

## REQ-EDT3-002: Simulation Asset & Manifest Alignment & Virtual Resolution Scaling
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `REQ-SCENE-EDITOR-PHASE2`
* **Technical Description:**
  `DebugSimulationLauncher` must construct `PACGameConfig` and runtime contexts using the active project root and game configuration. All relative paths for audio (music/ambience), sprite sheets (player and entity animators), and sprite manifests (e.g. `assets/sprites/...`) must resolve against the project's actual `assets_dir`. This prevents missing asset exceptions when running scenes via `F5` debug mode from outside the game folder.
  Furthermore, `DebugSimulationLauncher` must preserve the project's configured virtual resolution (`resolution.virtual_width` and `resolution.virtual_height`) rather than overwriting it with the editor window pixel dimensions, ensuring that scenery backgrounds, player sprites, entity sprites, and walkboxes scale uniformly under the letterboxed gameplay camera.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Launching debug simulation (`F5`) inside a scene from `demo_game` loads scene audio without path errors.
  * [x] AC-2: Manifest-based entity sprites (e.g. `smoke.yaml` or custom NPC sheets) resolve correctly relative to the project assets directory during debug simulation.
  * [x] AC-3: Player spritesheet and items database (`items.json` or `items.yaml`) are loaded from the project configuration.
  * [x] AC-4: Virtual resolution scaling preserves the aspect ratio and scale of player, walkbox, and scene entities uniformly with the background scenery.

---

## REQ-EDT3-003: Project Scene Discovery & Scene Picker Modal Dialog via Arcade GUI
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  The editor subsystem must provide an interactive modal dialog (`ScenePickerDialog`) built using `arcade.gui` (`UIManager`, `UIBoxLayout`, `UIInputText`, `UIFlatButton`, scrollable layouts) displaying all discovered scene files (`*.yaml` / `*.json`) within the project's scene directory.
  - Features real-time text search / filtering across scene IDs and filenames via `UIInputText`.
  - Provides full mouse navigation (clicking, scrolling) and keyboard navigation (`Up`, `Down`, `Enter`, `Esc`).
  - Supports opening the selected scene via double-click or Enter, or canceling the dialog via Esc or close button.
  - If `pac editor scene` is launched without a `--path`, the editor automatically displays this Scene Picker Dialog against the active project.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Scene files located under the project's scene directory (default `assets/data/scenes` or configured `scenes_dir`) are discovered and listed.
  * [x] AC-2: Dialog provides a search filter box narrowing down the scene list as the user types.
  * [x] AC-3: Selecting a scene via mouse click / double-click or keyboard navigation and pressing Enter loads the chosen scene into the editor.
  * [x] AC-4: Pressing Escape closes the dialog without changing state.

---

## REQ-EDT3-004: In-Editor Scene Switching & Dirty State Verification
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  While `SceneEditorView` is running, users must be able to switch to another scene via shortcut (`Ctrl+O`) or menu action without quitting the editor window:
  - If the currently loaded scene has unsaved modifications (`context.is_dirty`), a confirmation prompt asks whether to save, discard, or cancel.
  - Upon confirmation, `ScenePickerDialog` is presented to choose the new scene.
  - Loading the new scene resets editor camera viewport coordinates, selection state, and history stack, and re-initializes `SceneryLayerRenderer` and gizmos for the new scene.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Pressing `Ctrl+O` in `SceneEditorView` triggers the scene switching workflow.
  * [x] AC-2: If unsaved modifications exist, switching prompts for confirmation (or prevents silent loss).
  * [x] AC-3: Selecting a new scene replaces the active scene in `EditorContext` and refreshes the canvas renderer and gizmos.
  * [x] AC-4: Window title and status bar update to reflect the newly active scene ID.
