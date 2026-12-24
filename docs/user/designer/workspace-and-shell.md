---
id: UG-DSN-WORKSPACE-SHELL
title: Workspace, Shell & Undo History
type: userguide
status: active
description: Reference for the pacdesigner application shell, menu bar, toolbar zones, project workspace discovery, YAML I/O, .pac session persistence, shadow staging, and atomic QUndoStack undo/redo.
tags: [userguide, designer, shell, project-io, undo]
---

# Workspace, Shell & Undo History

Scene Designer provides a structured PySide6 desktop shell (`MainWindow`) backed by deterministic project discovery, schema-compliant YAML serialization, isolated `.pac/` workspace preferences, and an atomic `QUndoStack` command history.

---

## 1. Application Window & Dockable Layout

The main window (`F-DSN-SHELL-001`) organizes authoring tools around a central 3-pane canvas:

- **Menu Bar:** Six top-level menus in fixed order.
- **Main Toolbar:** Six functional zones separated by dividers.
- **Left Dock:** Scene Hierarchy tree (`SceneTreeView`).
- **Right Dock:** Context-sensitive Property Inspector (`InspectorPanel`).
- **Bottom / Dockable Panel:** Cutscene Sequencer dock (when authoring cutscenes).
- **Status Bar:** Displays active tool context and live cursor coordinates updated dynamically in engine virtual-pixel space as you move across the canvas.

Window geometry, dock splitter sizes, and major pane visibility persist across sessions. Use **View → Reset Window Layout** to restore the default dock arrangement at any time.

---

## 2. Menu Bar Hierarchy & Shortcuts

The menu bar (`F-DSN-SHELL-002`) strictly follows six top-level menus. Actions that require an active project or Scene disable gracefully when none is loaded.

| Menu | Actions & Shortcuts |
| :--- | :--- |
| **File** | `Open Project...` (`Ctrl+Shift+O`), `New Scene...` (`Ctrl+N`), `Open Scene...` (`Ctrl+O`), `Save Scene` (`Ctrl+S`), `Save Scene As...` (`Ctrl+Shift+S`), `Exit` (`Ctrl+Q`) |
| **Edit** | `Undo` (`Ctrl+Z`), `Redo` (`Ctrl+Y` / `Ctrl+Shift+Z`), `Delete` (`Del`) |
| **View** | `Zoom to Fit` (`Ctrl+0`), `Zoom In` (`Ctrl++`), `Zoom Out` (`Ctrl+-`), `Reset Zoom (100%)` (`Ctrl+1`), **Panes →** `Game Pane` (`Ctrl+1`), `Guide Pane` (`Ctrl+2`), `Edit Pane` (`Ctrl+3`), `Reset Window Layout` |
| **Tools** | `Select / Move` (`S`), `Add Vertex` (`A`), `Create Hotspot` (`H`), `LPC Sprite Creator...`, `Set LPC Spritesheets Directory...` |
| **Run** | `Run Preview` (`F5`), `Stop Preview` (`Shift+F5`), `Preview Settings...` |
| **Help** | `Documentation` (`F1`), `Keyboard Shortcuts`, `About pacdesigner` |

---

## 3. Main Toolbar Zones

The main toolbar (`F-DSN-SHELL-003`) uses vector icons (with `QStyle` fallbacks) and descriptive tooltips, organized into six sequential zones separated by visual dividers. Geometry editing toggles and redundant file-open buttons are intentionally omitted to keep the toolbar uncluttered.

1. **Zone 1 (Project):** `Open Project`, `New Scene`, `Save Scene`.
2. **Zone 2 (History):** `Undo`, `Redo` (enabled state automatically synchronized with `QUndoStack`).
3. **Zone 3 (Scene):** `Scene:` label + scene selector dropdown populated automatically with all Scenes detected in the active project; selecting a Scene loads it immediately.
4. **Zone 4 (View / Panes):** `Zoom to Fit`, `Game Pane` (checkable), `Pin GamePane` (checkable), `Guide Pane` (checkable), `Edit Pane` (checkable).
5. **Zone 5 (Preview):** `Run Preview`, `Stop Preview`, `Preview Settings`.
6. **Zone 6 (Tools):** `LPC Sprite Creator`.

---

## 4. Project Workspace Discovery & Universal YAML I/O

### Creating a New Scene (`F-DSN-PROJECT-IO-007`, `F-DSN-SHELL-005`)
- Trigger **File → New Scene...** (`Ctrl+N`) or click **New Scene** in Toolbar Zone 1 (enabled whenever an active project root is loaded).
- The **New Scene** dialog validates a non-empty, project-unique `Scene ID` (`A-Z`, `a-z`, `0-9`, `_`, `-`) and optionally lets you pick a background image via `ScopedAssetPicker`.
- Confirming initializes a schema-valid in-memory `SceneModel` with a default 4-vertex `Walkbox` (`walkbox_1`) and centered `Player` `start_point` without writing to disk immediately (`file_path=None`, `is_dirty=True`, window title and status bar show `<scene_id>*`).
- First **Save Scene** (`Ctrl+S`) opens **Save Scene As...** pre-populated with `<project_root>/assets/data/scenes/<scene_id>.yaml`, saves the file, clears the dirty indicator, and refreshes/selects the scene in the toolbar dropdown.

### Unsaved-Changes Exit & Transition Guard (`F-DSN-PROJECT-IO-008`)
- Closing the application (`File → Exit`, `Ctrl+Q`, window close button), creating a new scene, opening another scene, switching scenes via the toolbar dropdown, or opening another project while `is_dirty=True` prompts with **Save**, **Discard**, or **Cancel**.
- Choosing **Save** triggers Save / Save As and aborts the transition/exit if Save As is cancelled or saving fails; **Discard** cleans up `.pac/staging/`, persists UI preferences, and proceeds; **Cancel** returns to the editor with unsaved changes intact (reverting any toolbar combobox selection). Clean scenes exit or switch immediately without prompting.

### Project Root & Relative Assets (`F-DSN-PROJECT-IO-001`)
- Launch with `poetry run pac-designer -p <project_root> [-s <scene_path>]`, or let `pac-designer` auto-detect a project root containing `assets/` (or `demo_game/assets/`) from the current working directory.
- All background, foreground, parallax, sprite, and audio paths resolve strictly relative to the active project root — never coupling Scene files to machine-specific absolute paths.

### Compact YAML Serialization (`F-DSN-PROJECT-IO-002`)
Scene Designer reads and writes universal Scene YAML using `CustomYamlDumper`:
- Every 2D `PixelPoint` serializes as a compact flow sequence (`[x, y]`), keeping Scene diffs clean and compliant with `DOC-AST-003`:
  ```yaml
  walkbox:
    - [120, 40]
    - [1160, 40]
    - [1160, 260]
    - [120, 260]
  ```
- Every saved Scene validates cleanly against the framework `SceneModel` schema and clears the dirty indicator in the window title and status bar.

### Central Document Context (`F-DSN-PROJECT-IO-003`)
`DocumentContext` owns the active `SceneModel`, dirty state, and active selection, emitting fine-grained Qt signals so the Hierarchy, Canvas, and Inspector stay synchronized across edits, undo, and redo without losing model integrity.

---

## 5. Session Persistence, Per-Scene Preferences & Staging

Scene Designer isolates editor metadata from production game files under `<project_root>/.pac/`:

| File / Directory | Responsibility |
| :--- | :--- |
| `.pac/workspace.json` (`F-DSN-PROJECT-IO-004`) | Stores project root, last opened Scene, recent Scenes list, global window geometry, splitter sizes, major pane visibility, and global preview settings. Automatically reopens the last Scene on startup (falling back cleanly to an empty canvas if missing). |
| `.pac/scenes/<scene_id>.json` (`F-DSN-PROJECT-IO-005`) | Persists per-Scene camera zoom, pan offset, and selective guide layer visibility independently for each Scene upon Scene switch or shutdown. Missing or renamed entity references are discarded gracefully with non-blocking notifications. |
| `.pac/staging/` (`F-DSN-PROJECT-IO-006`) | Holds temporary staged Scene YAML and newly imported assets when running a gameplay preview with unsaved in-memory edits. |

### Safe Staging & External Change Protection (`F-DSN-PROJECT-IO-006`)
- **Non-destructive editing:** Production `room_*.yaml` files are never modified until you explicitly press `Save Scene` (`Ctrl+S`). Brand-new Scenes initialize in memory with a default template and are not written to disk until first save.
- **Unsaved switch guard:** Switching Scenes with unsaved edits prompts with **Save**, **Do not Save**, or **Cancel**.
- **External disk watcher:** If the open `room_*.yaml` file is modified outside Scene Designer (for example via Git or a text editor), a dialog asks whether to reload from disk or keep your in-memory version.
- **Clean shutdown:** Active preview subprocesses are terminated gracefully and `.pac/staging/` files are cleaned up on save, Scene switch, or clean exit.

---

## 6. Atomic Undo/Redo Command History

All canvas drags, keyboard nudges, hierarchy additions/deletions, cutscene edits, and inspector commits run through a shared `QUndoStack`:

- **Atomic Batching (`F-DSN-COMMAND-UNDO-001`):** Dragging one or multiple selected vertices commits exactly one atomic `QUndoCommand` on mouse release. The undo stack's clean state synchronizes directly with `DocumentContext`'s dirty flag.
- **Reversible Hotspot Commands (`F-DSN-COMMAND-UNDO-002`):** Adding, modifying, or deleting a `Hotspot` is fully reversible, restoring exact polygon geometry, `walk_to` coordinates, actions, and metadata on redo.
- **Safe Walkbox Vertex Commands (`F-DSN-COMMAND-UNDO-003`):** Vertex insertion and deletion restore exact original indices and coordinates on undo; deleting a vertex that would leave fewer than 3 vertices in a polygon is rejected automatically.
- **Window-Level Undo Forwarding (`F-DSN-COMMAND-UNDO-004`):** Pressing `Ctrl+Z` or `Ctrl+Y` / `Ctrl+Shift+Z` while keyboard focus sits inside a coordinate spinbox, line edit, or inspector form immediately triggers `DocumentContext` undo/redo without requiring focus loss first.
- **Transient Scope (`F-DSN-PROJECT-IO-006`):** The undo/redo stack is scoped strictly to the active in-memory session and resets cleanly on Scene close or save.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-SHELL-001` | [DSN-SHELL](../../product/specs/dsn/DSN-SHELL.md) | Application window, dockable workspace layout, and live status bar coordinates |
| `F-DSN-SHELL-002` | [DSN-SHELL](../../product/specs/dsn/DSN-SHELL.md) | Six-menu bar hierarchy, standard accelerators, and graceful action disabling |
| `F-DSN-SHELL-003` | [DSN-SHELL](../../product/specs/dsn/DSN-SHELL.md) | Main toolbar zones, Scene selector combobox, pane toggles, and Undo/Redo sync |
| `F-DSN-PROJECT-IO-001` | [DSN-PROJECT-IO](../../product/specs/dsn/DSN-PROJECT-IO.md) | Project workspace root discovery and relative asset path resolution |
| `F-DSN-PROJECT-IO-002` | [DSN-PROJECT-IO](../../product/specs/dsn/DSN-PROJECT-IO.md) | Universal Scene YAML serialization with compact `[x, y]` flow sequences |
| `F-DSN-PROJECT-IO-003` | [DSN-PROJECT-IO](../../product/specs/dsn/DSN-PROJECT-IO.md) | Central `DocumentContext` state container and typed change signals |
| `F-DSN-PROJECT-IO-004` | [DSN-PROJECT-IO](../../product/specs/dsn/DSN-PROJECT-IO.md) | Workspace configuration and session persistence in `.pac/workspace.json` |
| `F-DSN-PROJECT-IO-005` | [DSN-PROJECT-IO](../../product/specs/dsn/DSN-PROJECT-IO.md) | Per-Scene editor settings and guide preferences in `.pac/scenes/<scene_id>.json` |
| `F-DSN-PROJECT-IO-006` | [DSN-PROJECT-IO](../../product/specs/dsn/DSN-PROJECT-IO.md) | In-memory staging, `.pac/staging/` shadow preview, disk watcher, and transient undo lifecycle |
| `F-DSN-COMMAND-UNDO-001` | [DSN-COMMAND-UNDO](../../product/specs/dsn/DSN-COMMAND-UNDO.md) | Atomic `QUndoStack` command batching and dirty-flag synchronization |
| `F-DSN-COMMAND-UNDO-002` | [DSN-COMMAND-UNDO](../../product/specs/dsn/DSN-COMMAND-UNDO.md) | Reversible `Hotspot` lifecycle and manipulation commands |
| `F-DSN-COMMAND-UNDO-003` | [DSN-COMMAND-UNDO](../../product/specs/dsn/DSN-COMMAND-UNDO.md) | Atomic `Walkbox` vertex insertion and deletion commands with 3-vertex floor |
| `F-DSN-COMMAND-UNDO-004` | [DSN-COMMAND-UNDO](../../product/specs/dsn/DSN-COMMAND-UNDO.md) | Window-level `Ctrl+Z` / `Ctrl+Y` forwarding from focused inspector fields |
