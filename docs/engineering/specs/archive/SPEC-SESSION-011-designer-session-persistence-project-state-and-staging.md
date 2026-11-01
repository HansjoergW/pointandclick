---
id: SPEC-SESSION-011
session_id: SPEC-SESSION-011
title: "Scene Designer Session Persistence, Project State, and Scene Staging"
type: specification
status: completed
description: "SpecSession defining project vs scene configuration scope, persistence formats, workspace layout, run configuration, staging/caching before disk write, and undo/redo lifecycle across designer sessions."
created_at: 2026-11-01
conversation_ids:
  - dc51d304-128f-40ae-aaff-8c6f7cec2568
tags: [spec_session, designer, project_settings, scene_settings, persistence, staging, cache, undo_redo, run_config]
---

# SPEC-SESSION-011: Scene Designer Session Persistence, Project State, and Scene Staging

## Metadata
- **Session ID:** `SPEC-SESSION-011`
- **Status:** COMPLETED
- **Conversation ID:** `dc51d304-128f-40ae-aaff-8c6f7cec2568`
- **Related Tasks:**
  - `TASK-XXX`: Designer Workspace & Project State Persistence (To be planned)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md)
  - [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)
- **Source Notes & Directives:**
  - [notes.txt](../../../notes.txt): Project data storage, last opened scene, active pane settings, scene settings, run configuration, staging/cache before disk flush, and undo/redo lifecycle across sessions.

---

## I. Context & Motivation

When working with `pacdesigner`, user adjustments to the working environment, scene properties, guide options, viewports, and run configurations currently reset whenever the editor is closed or a different scene is loaded. Furthermore:
1. **No Workspace / Project Memory:** The editor does not remember the last opened scene, window dimensions, active tool selections, or custom launch configurations.
2. **Ambiguous Configuration Scoping:** It is not clearly differentiated which settings belong to the **Global / Project Level** (e.g. project root, window geometry, recent files, preview python path) versus the **Per-Scene Level** (e.g. guide visibility, grid spacing, zoom level, camera center, run entrypoint/preview flags).
3. **Storage Format & Directory Architecture Undefined:** How and where should designer state be stored without polluting clean game assets or creating messy git diffs? (e.g. `.pac/` directory, project config JSON/YAML, standalone scene sidecar files).
4. **Scene Staging & Run Preview Lifecycle:** Currently, modifying scene values immediately modifies in-memory state or directly asks to save. There is a need for a clear staging/caching workflow: load current scene state -> modify & stage changes -> test in run preview -> explicitly flush to effective scene file on disk.
5. **Undo/Redo Lifecycle:** Should the undo/redo stack persist across restarts, or should it reset upon closing/saving?

---

## II. Key Architectural Dimensions & Decision Options

### Dimension 1: Configuration Scope & Partitioning
- **Project-Level Scope:**
  - Project root path & asset directories.
  - Last opened scene path and recent scene list.
  - Global IDE window geometry (window position, size, maximized state).
  - Major pane visibility & docking states (Hierarchy, Inspector, Canvas/Game/Guide, Console).
  - Global Preview / Runner defaults (Python executable, fallback window dimensions, debug flags).
- **Scene-Level Scope:**
  - Viewport & Canvas camera state: Zoom factor, pan offset / center coordinates.
  - Visual Guides & Overlays: Grid snap toggle, grid spacing, guide layer visibility (walkboxes, hotspots, actors, perspective lines, exits, parallax guide planes).
  - Scene-specific Run/Preview parameters: Custom start entrance, initial actor overrides, preview debug flags.
  - Scene Tree expanded nodes / state.

### Dimension 2: Persistence Storage Architecture & File Format
- **Option A (Dedicated Hidden Workspace Folder - Recommended):**
  - Store in `<project_root>/.pac/` (git-ignorable or team-shareable):
    - `.pac/project.json` (or `workspace.json`): Global workspace settings, recent scenes, window layout.
    - `.pac/scenes/<scene_id>.json`: Scene-specific editor state (camera, guides, tree collapse state).
  - *Pros:* Zero pollution of production scene YAMLs (`data/scenes/*.yaml`); clean git separation.
- **Option B (Single Monolithic Project File):**
  - All workspace and all scene-specific editor states bundled into a single file `<project_root>/.pac/designer.json` (or `.pacdesigner.json`).
  - *Pros:* Single file to read/write.
  - *Cons:* High git conflict risk if multiple designers work on different scenes.
- **Option C (Embedded Sidecar / Metadata in Scene YAML):**
  - Store editor state inside the actual scene YAML file under a top-level `editor_meta:` key.
  - *Pros:* Always stays with the scene.
  - *Cons:* Pollutes production game data, violates strict separation between engine runtime data and editor tooling metadata.

### Dimension 3: Major Pane Settings Scope (Global vs. Per-Scene)
- **Option A (Global Project/User Scope):**
  - Major 3-pane layout (Hierarchy, Canvas, Inspector) is global. Designers have preferred workstation setups (e.g., dual monitors, specific dock proportions) that should not jump around when switching between scenes.
- **Option B (Per-Scene Scope):**
  - Every scene restores its own pane layout (e.g. cutscene needs large canvas, dialogue scene needs inspector).
- **Option C (Hybrid):**
  - Docking layout and pane visibility are global; selective canvas guides (walkbox guide, perspective guide, grid) are scene-specific.

### Dimension 4: Scene Staging & In-Memory Cache before Disk Flush
- **Problem:** If a designer modifies a scene, tests it in the preview runner, but doesn't want to commit changes to the actual `demo_game/assets/data/scenes/*.yaml` file until verified.
- **Option A (In-Memory Staged Document + Temporary Preview Export):**
  - Memory holds the working `DocumentContext`.
  - Preview runner executes either by passing in-memory state or writing a temporary staging file (`.pac/staging/<scene_id>.yaml`) for the preview subprocess.
  - Production scene YAML is untouched until explicit user `Save` (`Ctrl+S`).
- **Option B (Direct Disk Write with Undo):**
  - Changes immediately overwrite scene files upon save, preview only runs saved files.

### Dimension 5: Undo / Redo Lifecycle Across Sessions
- **Option A (Session-Only Transient Stack - Industry Standard):**
  - `QUndoStack` is purely in-memory. When closing the scene or editor, if dirty, prompt to save. On save/close, undo stack is cleared.
  - *Rationale:* Serializing arbitrary command stacks across restarts is brittle, error-prone, and adds heavy complexity with minimal real-world value.
- **Option B (Persistent Undo Stack / Command Journal):**
  - Record full command journal to disk. Allows undo after reopening the app.

---

## III. Questions for Decision & User Alignment

1. **Storage Location:** Do we adopt `<project_root>/.pac/` with `workspace.json` (project-level) and `.pac/scenes/<scene_id>.json` (scene-level)?
2. **Major Pane Settings:** Should pane docking/visibility be global (Option C: global layout, but scene-specific guide visibility/camera), or tied to each scene?
3. **Scene Staging & Preview:** Should the Run/Preview runner support running staged/unsaved changes via a temporary shadow file in `.pac/staging/`, without overwriting the production YAML?
4. **Undo/Redo:** Confirm that Undo/Redo is session-only (Option A), or do you envision persistent undo history?
5. **Additional Settings:** What other settings should be tracked? (e.g., Audio audition volume, theme/scaling, custom launch arguments, recent color palettes)?

