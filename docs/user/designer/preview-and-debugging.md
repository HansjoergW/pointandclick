---
id: UG-DSN-PREVIEW
title: Gameplay Preview & Debugging
type: userguide
status: active
description: Guide to launching isolated Scene Debug View gameplay previews from Scene Designer, suppressing exit transitions and UI menus, injecting simulation state, and using the Run Configuration dialog.
tags: [userguide, designer, preview, debugging, scene-debug-view]
---

# Gameplay Preview & Debugging

Scene Designer lets you verify `Walkbox` pathfinding, `Hotspot` interactions, parallax scrolling, audio emitters, and Cutscene `ActionList`s directly inside the real **PACFramework** Arcade engine via **Scene Debug View** — without manually running CLI commands or saving unfinished edits over production Scene files.

---

## 1. Non-Blocking Subprocess Execution (`F-DSN-PREVIEW-RUNNER-001`)

Press **`F5`** (**Run → Run Preview** or the toolbar **Run Preview** button) to launch the active Scene:

- **Asynchronous Subprocess:** The game engine executes in an isolated child process (`SubprocessPreviewRunner`) without blocking or freezing the PySide6 editor UI thread.
- **Unsaved Staging:** When the open Scene has unsaved modifications, Scene Designer serializes a temporary staged copy under `.pac/staging/` so you can test edits safely before saving.
- **Fault Isolation & Clean Teardown:** If the preview process crashes or is closed early, Scene Designer stays completely responsive. Pressing **`Shift+F5`** (**Stop Preview**), switching Scenes, or closing Scene Designer automatically terminates any active preview subprocess so no orphaned processes remain.

---

## 2. Scene Isolation & UI Chrome Deactivation (`F-DSN-PREVIEW-RUNNER-002`, `F-DSN-PREVIEW-RUNNER-003`)

Scene Debug View focuses strictly on the Scene you are authoring:

- **Exit Hotspot Suppression (`F-DSN-PREVIEW-RUNNER-002`):** In isolated preview mode, interacting with exit `Hotspot`s intercepts and halts Scene transitions, logging an informative notification instead of loading another Room.
- **UI Chrome & Menu Deactivation (`F-DSN-PREVIEW-RUNNER-003`):** When menu deactivation is enabled, the top HUD menu bar is omitted, save/load/pause menu modals are suppressed, and pressing `ESC` does not open the main game menu overlay.

---

## 3. Simulation State Injection & Run Configuration Dialog (`F-DSN-PREVIEW-RUNNER-004`, `F-DSN-PREVIEW-RUNNER-005`)

Open **Run → Preview Settings...** (or click **Preview Settings** in toolbar Zone 5) to open the **Run Configuration Dialog** (`RunConfigurationDialog`):

- **Spawn Point Selection:** Choose any defined Scene entrance from the active Scene or enter custom `(x, y)` virtual-pixel spawn coordinates.
- **Inventory State Checklist:** Dynamically populates from the project's `items.json` / `items.yaml` database so you can pre-equip any `Inventory Item`s needed to test item-on-hotspot puzzles.
- **Ink Story Variable Overrides:** Override narrative variables (flags, counters, strings) to test conditional `visible_if` drawables, locked/unlocked doors, or alternate dialogue branches immediately.
- **Cutscene Launch:** Configure the preview to trigger a specific Scene cutscene directly on start (integrating with [Cutscene Sequencer & Choreography](./cutscene-editor.md)).
- **Temporary Savegame Injection (`F-DSN-PREVIEW-RUNNER-004`):** On launch, `PreviewStateBuilder` packages the selected spawn coordinates, `Inventory State`, and variable overrides into a temporary `SaveGameDataModel` payload that the framework restores immediately upon startup.
- **Per-Scene Persistence:** Preview settings persist per Scene across editor sessions so your test configurations are ready the next time you open that Scene.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-001` | [DSN-PREVIEW-RUNNER](../../product/specs/dsn/DSN-PREVIEW-RUNNER.md) | Non-blocking subprocess preview execution, crash resilience, and clean teardown |
| `F-DSN-PREVIEW-RUNNER-002` | [DSN-PREVIEW-RUNNER](../../product/specs/dsn/DSN-PREVIEW-RUNNER.md) | Isolated Scene boundary enforcement and exit `Hotspot` transition suppression |
| `F-DSN-PREVIEW-RUNNER-003` | [DSN-PREVIEW-RUNNER](../../product/specs/dsn/DSN-PREVIEW-RUNNER.md) | HUD menu bar omission and `ESC` / pause / save / load modal suppression |
| `F-DSN-PREVIEW-RUNNER-004` | [DSN-PREVIEW-RUNNER](../../product/specs/dsn/DSN-PREVIEW-RUNNER.md) | Temporary `SaveGameDataModel` injection for spawn position, `Inventory State`, and variables |
| `F-DSN-PREVIEW-RUNNER-005` | [DSN-PREVIEW-RUNNER](../../product/specs/dsn/DSN-PREVIEW-RUNNER.md) | Run Configuration dialog with entrance/coordinate picker, item checklist, and per-Scene persistence |
