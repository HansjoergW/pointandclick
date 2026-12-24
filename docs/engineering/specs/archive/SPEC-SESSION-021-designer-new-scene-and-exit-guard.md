---
id: SPEC-SESSION-021
title: "Scene Designer New Scene Initialization and Unsaved-Changes Exit Guard"
type: general
status: completed
created: 2026-12-24
conversation_id: 892ee6bc-313c-4785-9b64-79560e19922a
target_specs:
  - SPEC-DSN-PROJECT-IO
  - SPEC-DSN-SHELL
  - SPEC-FW-SCENE-RENDERING
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-CANVAS
---

# SPEC-SESSION-021: Scene Designer New Scene Initialization and Unsaved-Changes Exit Guard

## 1. Session Goal
Define three missing Scene Designer (`pacdesigner`) and Framework (`pacframework`) workflows as formal `DEFINED` specification features:
1. **New Scene Initialization:** Allow designers to create and initialize a new schema-valid `SceneModel` directly from the Scene Designer UI without manually authoring YAML files on disk first.
2. **Unsaved-Changes Exit & Destructive Transition Guard:** Prevent accidental loss of unsaved in-memory scene modifications on application exit (`closeEvent` / `File -> Exit`) and all other destructive document transitions.
3. **Load-Time Horizontal/Vertical Mirroring for Static & Moving Image Drawables:** Allow mirroring static and moving image drawables (`flip_x`, `flip_y`) uniformly for both standalone images and `Object-Sheet Manifest` regions strictly at texture/pixmap load time.

## 2. Baseline Context (Current Designer Capabilities)
- **`DSN-PROJECT-IO` (`src/pacdesigner/state/document_context.py`, `src/pacdesigner/app/workspace_coordinator.py`):**
  - `F-DSN-PROJECT-IO-006-C-006` prompts on scene switches (`prepare_scene_switch()`), but `MainWindow.closeEvent()` and `action_open_project()` bypass this guard completely.
  - Furthermore, `prepare_scene_switch()` currently returns `True` even if the user selects `Save` on an unsaved scene and cancels the `Save As` dialog.
  - `F-DSN-PROJECT-IO-006-C-007` specifies in-memory initialization of brand-new scenes without immediate disk write, but no UI entry point or dialog exists to trigger it.
- **`DSN-SHELL` (`src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/main_window_file_actions.py`):**
  - `File` menu (`Ref: Menu Hierarchy Specification`) exposes `Open Project...`, `Open Scene...`, `Save Scene`, `Save Scene As...`, and `Exit`, omitting `New Scene...` (`Ctrl+N`).
  - Main toolbar Zone 1 (`Project`) exposes `Open Project` and `Save Scene`, omitting `New Scene`.
  - `action_save_as_scene()` opens `QFileDialog.getSaveFileName()` with an empty default path (`""`) instead of pre-populating `<project_root>/assets/data/scenes/<scene_id>.yaml`.
- **`SceneModel` (`src/pacframework/core/scene/models.py`):**
  - `SceneryModel.background_image` is optional (`str | None = None`).
  - `PlayerSceneModel.walkboxes` requires `min_length=1` (`WalkboxModel` with unique `id` and `>= 3` `PixelPoint` vertices).

## 3. Captured Requirements & Decisions
- **New Scene Initialization (`F-DSN-PROJECT-IO-007`, `F-DSN-SHELL-005`):**
  - Exposed in `File -> New Scene...` (`Ctrl+N`, directly above `Open Scene...`) and Main Toolbar Zone 1 (`Project`, icon `file-plus.svg` / `SP_FileIcon`). Enabled whenever an active project root is loaded.
  - Opens a lightweight modal **New Scene** dialog accepting:
    - `Scene ID` (required, trimmed, valid identifier/filename stem, unique across existing scenes in the active project).
    - Optional `Background Image` via existing `ScopedAssetPicker`.
  - Initializes a schema-valid `SceneModel` in memory with a default 4-vertex `Walkbox` (`walkbox_1`), a `Player` `start_point` centered inside it, empty `hotspots`, and the selected optional `background_image`.
  - Starts in memory only (`file_path=None`, `is_dirty=True`), clears the undo stack, stops any active preview subprocess, and displays the scene ID with a dirty marker (`*`) in the window title and status bar.
  - First `Save Scene` (`Ctrl+S`) triggers `Save Scene As...` pre-populated with `<project_root>/assets/data/scenes/<scene_id>.yaml`. Upon successful save, clears the dirty state, refreshes the toolbar scene list, and selects the saved scene.
- **Unsaved-Changes Guard on Exit & Destructive Transitions (`F-DSN-PROJECT-IO-008`):**
  - Applies a unified `Save` / `Discard` / `Cancel` confirmation guard across **all** destructive document-exit transitions when `is_dirty=True`:
    - Application exit (`closeEvent`, `File -> Exit`, `Ctrl+Q`, window close button)
    - Creating a `New Scene`
    - Opening another scene (`Open Scene...`)
    - Switching scenes via the toolbar combobox
    - Switching projects (`Open Project...`)
  - `Save` triggers `Save Scene` (or `Save Scene As...` when `file_path=None`) and **aborts** the transition (`event.ignore()` on exit) if the user cancels the save dialog or if saving fails.
  - `Discard` discards in-memory modifications, stops any active preview subprocess, persists workspace/scene UI settings, cleans up `.pac/staging/`, and proceeds with exit/transition.
  - `Cancel` aborts the exit/transition with the dirty scene intact.
  - Clean scenes (`is_dirty=False`) exit or transition immediately without prompting.

- **Load-Time Mirroring for Static & Moving Image Drawables (`F-FW-SCENE-RENDERING-004-C-005`, `F-DSN-INSPECTOR-004-C-010`, `F-DSN-CANVAS-005-C-003`):**
  - `StaticImageDrawingModel` and `MovingImageDrawingModel` declare `flip_x: bool = False` and `flip_y: bool = False`, applicable uniformly to standalone image paths and `Object-Sheet Manifest` (`object_id`) regions.
  - `load_static_image_texture` applies horizontal/vertical mirroring strictly at texture load time and caches by `(resolved_path, object_id, flip_x, flip_y)`, leaving `drawbox`, `ground_offset`, obstacle geometry, and per-frame renderer math untouched.
  - `DrawingInspector` exposes `Flip Horizontal` (`flip_x`) and `Flip Vertical` (`flip_y`) checkboxes for `static_img_object` and `moving_image` drawings, dispatching atomic `QUndoCommand`s and immediately refreshing the canvas.
  - `StaticDrawing` applies `flip_x` and `flip_y` during pixmap loading so `GamePane` renders mirrored drawables with 1:1 visual parity and zero per-frame transform overhead.

## 4. Architecture & Documentation Impact Checklist (For Implementation Task)
When planning and implementing the follow-up task, verify and update:
- `src/pacdesigner/app/main_window.py`, `main_window_file_actions.py`, `workspace_coordinator.py` — wire `New Scene...` menu/toolbar action, unified unsaved-changes guard (returning boolean save success), and `closeEvent` interception.
- `src/pacdesigner/dialogs/` — add lightweight `NewSceneDialog` using `ScopedAssetPicker` for optional background selection and project-unique `Scene ID` validation.
- `src/pacdesigner/state/document_context.py` — ensure clean in-memory new-scene initialization (`file_path=None`, `is_dirty=True`, undo stack clear).
- `src/pacframework/rendering/drawables/` & `src/pacframework/rendering/object_sheet.py` — add `flip_x` / `flip_y` fields to `StaticImageDrawingModel` and `MovingImageDrawingModel` and apply load-time texture flipping + cache key extension in `load_static_image_texture`.
- `src/pacdesigner/inspector/` & `src/pacdesigner/canvaspane/drawing/static_drawing.py` — add `Flip Horizontal` / `Flip Vertical` checkboxes in `DrawingInspector` (with `QUndoCommand`) and load-time pixmap flipping in `StaticDrawing`.
- `docs/user/designer/` & `docs/user/framework/` — document `New Scene...` (`Ctrl+N`), unsaved-changes exit guard, and `flip_x`/`flip_y` fields.

## 5. Progress Log
- **2026-12-24:** Initialized `SPEC-SESSION-021` on branch `docs/spec-session-021-designer-new-scene-and-exit-guard` in `docs/engineering/specs/active/`.
- **2026-12-24:** Aligned all 4 design axes with user (lightweight New Scene dialog, File menu + Toolbar Zone 1 placement, in-memory dirty initialization with pre-filled Save-As path, unified unsaved-changes guard across Exit/New/Open/Switch/Open Project with save-cancel abort).
- **2026-12-24:** Authored `DEFINED` features and constraints in [DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md) (`F-DSN-PROJECT-IO-007`, `F-DSN-PROJECT-IO-008`) and [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-005`, menu & toolbar references) with synchronized SHA-256 hashes.
- **2026-12-24:** Added load-time mirroring (`flip_x`, `flip_y`) for `StaticImageDrawingModel` and `MovingImageDrawingModel` (standalone images and `Object-Sheet Manifest` regions) across [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-004-C-005`), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-004-C-010`), and [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-005-C-003`) with synchronized SHA-256 hashes.
- **2026-12-24:** Completed `/review-spec`: tightened `Scene ID` regex (`^[A-Za-z0-9_-]+$`), filename-stem uniqueness, cancel-leaves-active-scene-unchanged, `DR-001`/`DR-007` default `Walkbox`/`start_point` sizing, auto-creation of `assets/data/scenes/` on first save, toolbar combobox selection revert on cancelled switch, no-scene-loaded clean exit, and standalone + manifest texture cache clearing via `clear_object_sheet_texture_cache` (`F-DSN-PROJECT-IO-007-C-001/002/004`, `F-DSN-PROJECT-IO-008-C-002/005`, `F-FW-SCENE-RENDERING-004-C-005`) with re-synchronized SHA-256 hashes.
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-021`.
