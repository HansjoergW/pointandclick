---
id: ARC-SCENE-DESIGNER-WORKSPACE-AND-CONFIG
title: Scene Designer Workspace, Configuration, and Staging Architecture
type: architecture
status: approved
description: Architectural specification for pacdesigner workspace configuration, per-scene preferences in .pac/, and transient staging for preview runner.
tags: [architecture, subsystem, designer, pacdesigner, workspace, staging, config]
---

# Scene Designer Workspace & Configuration Architecture

## 1. Overview & Goals

The `pacdesigner` workspace architecture separates **global project/workspace state** from **per-scene configuration** and **scene staging**. This ensures:
1. **Clean Separation of Concerns:** Editor metadata does not pollute production runtime game definitions (`demo_game/assets/data/scenes/*.yaml`).
2. **Deterministic Workspace Memory:** The designer reopens with the user's preferred layout, active project root, last opened scene, and custom launch settings.
3. **Safe Staging Workflow:** Experimental scene modifications are staged in-memory and can be tested via the preview runner through a temporary shadow file before being explicitly saved to disk.
4. **Isolated Git Footprint:** Workspace and scene editor settings reside in a dedicated `.pac/` directory at the project root, keeping version control diffs clean and modular.

---

## 2. Directory Layout & Storage Model

All designer workspace state is persisted within the target game project directory under a dedicated `.pac/` folder:

```text
<project_root>/
  .pac/
    .gitignore                      # Ignores staging/ and machine-local files
    workspace.json                  # Global project/editor settings, recent scenes, window layout
    staging/                        # Transient shadow YAML and asset files used by preview runner
      assets/                       # Staged uncommitted assets (images, audio)
      <scene_id>.staged.yaml
    scenes/                         # Per-scene editor preferences
      <scene_id>.json
```

### Git Strategy
- `.pac/staging/` is automatically ignored via a generated `.pac/.gitignore`.
- `.pac/workspace.json` contains machine-local workstation settings (window positions, geometry, local python executable).
- `.pac/scenes/*.json` contains project-level scene editor preferences (custom camera zoom, guide visibility, grid alignment) that can be committed or shared among developers.

---

## 3. Data Contracts & JSON Schemas

### 3.1 Workspace State (`.pac/workspace.json`)

```json
{
  "version": 1,
  "project_root": "c:/ieu/projects/pointAndClick/demo_game",
  "last_opened_scene": "assets/data/scenes/street.yaml",
  "recent_scenes": [
    "assets/data/scenes/street.yaml",
    "assets/data/scenes/parlor.yaml"
  ],
  "window": {
    "geometry_base64": "...",
    "state_base64": "...",
    "maximized": false,
    "width": 1600,
    "height": 900
  },
  "panes": {
    "hierarchy_visible": true,
    "inspector_visible": true,
    "canvas_mode": "split_horizontal",
    "splitter_sizes": [300, 950, 350]
  },
  "preview_runner": {
    "python_executable": null,
    "default_resolution": [1280, 720],
    "debug_mode": true,
    "mute_audio": false
  }
}
```

### 3.2 Per-Scene Settings (`.pac/scenes/<scene_id>.json`)

```json
{
  "version": 1,
  "scene_id": "street",
  "camera": {
    "center_x": 640.0,
    "center_y": 360.0,
    "zoom": 1.0
  },
  "guides": {
    "show_walkboxes": true,
    "show_hotspots": true,
    "show_actors": true,
    "show_exits": true,
    "show_perspective_lines": false,
    "grid_enabled": true,
    "grid_spacing": 16,
    "snap_to_grid": false
  },
  "preview_overrides": {
    "start_entrance": "door_west",
    "custom_variables": {}
  },
  "tree_state": {
    "expanded_nodes": [
      "Environment",
      "Drawings",
      "Walkboxes"
    ]
  }
}
```

---

## 4. Staging, Preview & File Modification Lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant UI as Designer UI (Hierarchy / Inspector / Canvas)
    participant Watcher as QFileSystemWatcher (Disk Monitor)
    participant Doc as DocumentContext (In-Memory)
    participant Staging as StagingManager (.pac/staging/)
    participant Runner as PreviewRunner (Subprocess)
    participant Disk as Production Scene File (YAML)

    UI->>Doc: Modify property / vertex / drawing
    Doc->>Doc: Mark dirty (in-memory changes)
    Note over Doc: Production disk YAML remains untouched!

    alt User Clicks "Run Preview"
        UI->>Staging: stage_scene(doc.scene_model, staged_assets)
        Staging->>Staging: Write temporary .pac/staging/<scene_id>.staged.yaml
        Staging->>Staging: Mirror uncommitted assets into .pac/staging/assets/
        UI->>Runner: launch_preview(.pac/staging/<scene_id>.staged.yaml)
        Runner-->>UI: Subprocess launches Arcade window with staged changes
    else User Switches Scene with Unsaved Changes
        UI->>UI: Prompt Dialog (Save / Don't Save / Cancel)
        alt Save Chosen
            UI->>Disk: write_scene(path, doc.scene_model)
        else Don't Save Chosen
            UI->>Staging: cleanup_staging_files()
        else Cancel Chosen
            UI->>UI: Abort scene switch
        end
    else User Clicks "Save" (Ctrl+S)
        UI->>Disk: write_scene(path, doc.scene_model)
        Doc->>Doc: Clear dirty flag (markClean)
        Staging->>Staging: Clean up staged shadow files
    else Disk File Modified Externally
        Watcher->>UI: File changed signal triggered
        UI->>UI: Prompt User (Reload from Disk / Keep In-Memory)
        alt Reload Chosen
            UI->>Disk: reload_scene()
            Disk-->>Doc: Overwrite in-memory model
        else Keep Chosen
            UI->>Doc: Maintain dirty in-memory state
        end
    end
```

### Key Principles
1. **Zero Premature Disk Writes:** In-memory changes never alter the source scene file until the user presses `Ctrl+S` or executes `File -> Save`.
2. **Fidelity in Preview:** The preview runner executes using the exact staged in-memory scene via `.pac/staging/<scene_id>.staged.yaml` and copies uncommitted assets into `.pac/staging/assets/`.
3. **Transient Undo/Redo:** The `QUndoStack` tracks changes only for the active editing session in memory. Closing the scene or application discards the in-memory undo stack (prompting to save if dirty).
4. **Graceful Drift Handling:** If an entity (e.g. entrance or tree node) referenced in `.pac/scenes/<scene_id>.json` has been deleted or renamed in YAML, the loader safely drops the orphan reference with a non-blocking toast/log and loads the rest.
5. **Brand-New Scene Initialization:** New scenes start as an in-memory default template without creating empty stub files on disk until the user explicitly saves.

---

## 5. Subsystem Component Architecture

1. **`WorkspaceManager` (`pacdesigner.state.workspace_manager`):**
   - Responsible for discovering, loading, and saving `.pac/workspace.json`.
   - Manages recent scenes, window state, and preview runner configurations.
2. **`SceneSettingsManager` (`pacdesigner.state.scene_settings_manager`):**
   - Manages `.pac/scenes/<scene_id>.json`.
   - Serializes/deserializes camera zoom/pan, selective guide layer visibility, and grid snapping.
   - Handles graceful degradation on entity drift.
3. **`StagingManager` (`pacdesigner.state.staging_manager`):**
   - Manages `.pac/staging/`.
   - Exports the current in-memory `SceneModel` to a shadow YAML file for subprocess preview.
   - Copies uncommitted external assets to `.pac/staging/assets/`.
   - Cleans up staging artifacts on save, scene switch, or application exit.
4. **`DiskChangeWatcher` (`pacdesigner.state.disk_watcher`):**
   - Integrates `QFileSystemWatcher` on the open scene YAML.
   - Emits signals prompting the user when external disk modifications occur.
