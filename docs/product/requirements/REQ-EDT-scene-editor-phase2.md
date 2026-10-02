---
id: REQ-SCENE-EDITOR-PHASE2
title: "Technical Requirements: Visual Scene Editor (Phase 2: In-Engine Debug Mode & Productivity)"
type: requirement
status: approved
description: Technical requirements specification for the Visual Scene Editor Phase 2, covering In-Engine Debug Simulation mode (F5, headless HUD, state injection), Undo/Redo command history, layer visibility toggles, and hotkey legend overlay.
tags: [requirement, technical, editor, scene-editor, arcade, debug-mode, undo-redo, layers, hotkeys]
prefix: REQ-EDT2
---

# Technical Requirements: Visual Scene Editor (Phase 2: In-Engine Debug Mode & Productivity)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md)
  - Domain Rules: [docs/domain/domain_rules.md](../../domain/domain_rules.md) (`DR-004`, `DR-005`)
  - Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../architecture/subsystems/editor.md)
  - Phase 1 Requirements: [docs/product/requirements/REQ-EDT-scene-editor-phase1.md](./REQ-EDT-scene-editor-phase1.md)

---

## REQ-EDT2-001: In-Engine Debug Simulation Mode (Edit ↔ Play Mode Switcher)
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `REQ-SCENE-EDITOR-PHASE1`
* **Technical Description:**
  The `SceneEditorView` must support toggling into a live, interactive test execution view (`SceneDebugView`) via shortcut (`F5` or Play button) without restarting the window or destroying the OpenGL context. Pressing `Escape` or the return button in `SceneDebugView` immediately restores the `SceneEditorView` with the exact camera and selection state preserved.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Pressing `F5` in `SceneEditorView` transitions the active Arcade window view to `SceneDebugView`.
  * [x] AC-2: `SceneDebugView` instantiates the engine gameplay loop for the currently edited scene in-memory without requiring file re-reading.
  * [x] AC-3: Pressing `Escape` during debug simulation returns seamlessly to `SceneEditorView`.
  * [x] AC-4: Returning to the editor does not persist gameplay state modifications (ink flags, item mutations) to the scene definition unless explicitly approved.

---

## REQ-EDT2-002: Headless HUD Mode in Debug View
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  When executing inside `SceneDebugView`, default full-screen game overlays (main menu bars, settings buttons, persistent inventory drawer) must be suppressed by default (`headless HUD`), maximizing visible screen space to focus on scene navigation, walkbox paths, and hotspot triggers. A minimal, semi-transparent editor debug bar at the screen edge displays FPS, active camera coordinates, and a "Return to Editor (Esc)" button.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Standard menu overlay and inventory HUD sections are hidden by default during debug simulation.
  * [x] AC-2: Minimalist debug overlay shows scene ID, camera zoom/position, and exit button.
  * [x] AC-3: Character movement, pathfinding across the walkbox, and hotspot interactions remain 100% operational in headless mode.

---

## REQ-EDT2-003: State & Inventory Injection Setup
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  The editor context must provide a test configuration model (`DebugLaunchConfig`) allowing developers to preconfigure starting conditions prior to pressing `F5`:
  - **Spawn Location:** Start at designated entrance, player default, or "spawn at mouse cursor".
  - **Inventory Items:** Pre-inject selected items from `items.json` into the player inventory for interaction testing.
  - **Active Held Item:** Pre-select an active item in hand.
  - **Ink Story Flags:** Predefine initial story variables (e.g. `door_unlocked = true`).
* **Technical Acceptance Criteria:**
  * [x] AC-1: `DebugLaunchConfig` dataclass captures spawn location, initial items, active item, and story flags.
  * [x] AC-2: Selecting "Spawn at Cursor" places the player entity at the cursor's world coordinates (clamped to nearest walkbox point) upon entering debug play.
  * [x] AC-3: Injected inventory items and ink flags are properly passed to the running game engine session.

---

## REQ-EDT2-004: Undo / Redo Command History (`Ctrl+Z`, `Ctrl+Y`)
* **Status:** Implemented
* **Type:** Functional / Architecture
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  The `EditorContext` must maintain an action history stack (`CommandHistory`) supporting multi-level Undo (`Ctrl+Z`) and Redo (`Ctrl+Y` or `Ctrl+Shift+Z`) for scene mutations, including:
  - Moving walkbox vertices
  - Adding / deleting walkbox vertices
  - Moving hotspot vertices
  - Modifying hotspot properties
* **Technical Acceptance Criteria:**
  * [x] AC-1: Vertex drags and mutations create distinct undoable command objects.
  * [x] AC-2: Pressing `Ctrl+Z` reverts the most recent action and updates the visual canvas immediately.
  * [x] AC-3: Pressing `Ctrl+Y` re-applies the undone action.
  * [x] AC-4: Performing a new action after an undo clears the redo stack.
  * [x] AC-5: Dirty state (`*`) properly reflects whether the current state differs from the saved disk state.

---

## REQ-EDT2-005: Layer & Graphic Visibility Toggles
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  The editor canvas must support toggling the visual rendering of individual scene layers via keyboard shortcuts or toolbar toggles:
  - Background texture (`B`)
  - Foreground / Parallax texture (`F`)
  - Walkbox polygon & handles (`W`)
  - Hotspot outlines & labels (`H`)
  - Alignment grid overlay (`G`)
* **Technical Acceptance Criteria:**
  * [x] AC-1: Keyboard shortcuts (`B`, `F`, `W`, `H`, `G`) toggle rendering of corresponding layers in real-time.
  * [x] AC-2: Hiding a layer deactivates hit-testing / gizmo interaction for that layer (e.g., hidden hotspots cannot be inadvertently clicked).
  * [x] AC-3: Status bar reflects current active layer filters.

---

## REQ-EDT2-006: Hotkey Help & Legend Overlay
* **Status:** Implemented
* **Type:** Functional / Ergonomics
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  Pressing `F1` or `?` toggles a floating semi-transparent on-screen cheat sheet displaying all editor shortcuts (Navigation, Selection, Undo/Redo, Layer Toggles, Play/Debug).
* **Technical Acceptance Criteria:**
  * [x] AC-1: Pressing `F1` or `?` toggles the help overlay.
  * [x] AC-2: Overlay displays categorized shortcut list without blocking window events.
  * [x] AC-3: Overlay can be dismissed by pressing `F1`, `?`, or clicking outside.
