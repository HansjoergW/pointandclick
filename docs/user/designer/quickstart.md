---
id: UG-DSN-QUICKSTART
title: "Quickstart: Authoring Your First Scene in Scene Designer"
type: userguide
status: active
description: Step-by-step walkthrough for launching pacdesigner on demo_game, navigating the 3-pane canvas, editing Walkbox and Hotspot geometry, saving YAML, and launching a Scene Debug View preview.
tags: [userguide, designer, quickstart, walkthrough]
---

# Quickstart: Authoring Your First Scene in Scene Designer

This walkthrough guides you through an end-to-end editing session using the bundled `demo_game/` reference project.

---

## 1. Launch Scene Designer

From the repository root, launch Scene Designer pointing at `demo_game/`:

```bash
# Option 1: Windows batch launcher
.\run_designer.cmd

# Option 2: Direct Poetry command with explicit Scene
poetry run pac-designer -p demo_game -s demo_game/assets/data/scenes/room_street.yaml
```

If `-p` / `--project` is omitted, `pac-designer` automatically detects `./assets` or `./demo_game/assets` from the current working directory. On subsequent launches, it restores your window layout and reopens the last accessed Scene recorded in `.pac/workspace.json`.

---

## 2. Orient Yourself in the Workspace

Scene Designer opens with three primary workspace regions:

1. **Left Dock — Scene Hierarchy:** Lists all Scene entities under **Environment**, **Player & Navigation**, **Drawings**, and **Cutscenes**, with two visibility columns: `GamePane` (visual art) and `GuidePane` (wireframes and trajectories).
2. **Center — 3-Pane Canvas:**
   - **GamePane (`Ctrl+1`):** Passive, game-accurate visual rendering of the background, parallax layers, depth-sorted drawables, and player preview.
   - **GuidePane (`Ctrl+2`):** Passive, non-interactive wireframes for `Walkbox`, `Hotspot`s, entrances, patrol/ellipse paths, and audio attenuation rings.
   - **EditorPane (`Ctrl+3`):** Interactive manipulation handles strictly for the single entity currently selected in the Scene Hierarchy.
3. **Right Dock — Property Inspector:** Displays context-sensitive numeric fields, asset pickers, and coordinate tables for the active selection.

Use the mouse wheel to zoom centered on the cursor, drag to pan, or press `Ctrl+0` (`Zoom to Fit`). Watch the status bar at the bottom to see live virtual-pixel coordinates in engine space (origin `(0, 0)` at bottom-left).

---

## 3. Select and Adjust the Walkbox

1. In the **Scene Hierarchy** under **Player & Navigation**, click **Walkbox**.
   - `EditorPane` highlights the `Walkbox` polygon outline with zoom-invariant vertex handles.
   - The **Property Inspector** opens the Walkbox polygon table showing all `(X, Y)` integer `PixelPoint` vertices.
2. Click a vertex handle on the canvas (or `Shift+Click` multiple handles for multi-selection).
3. Drag the selected handle(s) to reshape the walkable area, or nudge them with arrow keys (`1 px` per tap, `5 px` with `Shift`).
4. Release the mouse button: the change commits as a single atomic command on the undo stack, updates the Inspector table in place, and marks the window title with a dirty indicator.
5. Press `Ctrl+Z` to undo and `Ctrl+Y` (or `Ctrl+Shift+Z`) to redo — even while keyboard focus is inside an Inspector spinbox.

---

## 4. Create and Configure a Hotspot

1. In the **Scene Hierarchy**, right-click **Environment → Scenery Hotspots** and select **Add Hotspot**.
   - Scene Designer creates a uniquely named 4-vertex rectangular `Hotspot` centered in the viewport with a default `walk_to` target and immediately selects it.
2. On `EditorPane`, drag the polygon vertex handles and the distinct **walk-to pin** (`Shift+Click` to move vertices and the walk-to pin together).
3. In the **Property Inspector**, edit the `Hotspot` identifier, localized display name key, and action mappings (for example `look: ink:look_lamp` or `use: cutscene:intro`).

---

## 5. Test Without Overwriting Production Files

Before saving to disk, click **Run Preview** (`F5`) on the toolbar:

- Because your Scene has unsaved modifications, Scene Designer serializes a temporary staged copy into `.pac/staging/` and launches an isolated subprocess in **Scene Debug View**.
- Exit `Hotspot`s are suppressed so you stay inside the current Scene, and HUD/menu overlays are deactivated for focused testing.
- Need to test with specific `Inventory Item`s, story flags, or an entrance spawn? Open **Run → Preview Settings...** (or click **Preview Settings** on the toolbar) to configure injected state before pressing `F5`.
- Press `Shift+F5` or close the Scene Debug View window to stop.

---

## 6. Save Clean, Schema-Valid YAML

Press `Ctrl+S` (**File → Save Scene**):

- Scene Designer writes `room_street.yaml` with compact flow-sequence coordinates (such as `[320, 140]`), validates against `SceneModel`, clears the dirty indicator, and cleans up `.pac/staging/`.
- Editor-only preferences (zoom, pan, guide visibility) stay isolated in `.pac/scenes/room_street.json` so your Git diffs contain only real game data.

---

## Next Steps

- Learn the full menu, toolbar, and staging lifecycle in [Workspace, Shell & Undo History](./workspace-and-shell.md).
- Master all canvas manipulation handles in [3-Pane Canvas & Direct Manipulation](./canvas-and-manipulation.md).
- Build layered characters directly inside Scene Designer with the [LPC Sprite Creator](./lpc-sprite-creator.md).
