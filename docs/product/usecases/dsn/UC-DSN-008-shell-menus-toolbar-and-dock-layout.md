---
id: UC-DSN-008
title: shell-menus-toolbar-and-dock-layout
type: usecase
status: approved
description: "Verify MainWindow shell dock layout, 6-menu hierarchy, accelerator shortcuts, toolbar zones, scene combobox switching, undo/redo sync, and status bar coordinate updates."
subsystem: pacdesigner
category: PROJECT_AND_SCENE_LIFECYCLE
actor: Game Designer
tags: [usecase, pacdesigner, e2e, shell, menus, toolbar]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_shell_menus_and_toolbar.py
  test_marker: UC-DSN-008
---

# UC-DSN-008: Shell Menus, Toolbar Zones, and Dock Layout

## Metadata
- **Category:** `PROJECT_AND_SCENE_LIFECYCLE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/dsn/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial Document State:** Empty `MainWindow` (Scenario A) and sandbox project with two scenes (`room_test.yaml`, `room_alt.yaml`) (Scenarios B & C).
- **Active Canvas Tool:** `select`
- **Active Selection:** None

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Empty Shell State & Menu Bar Hierarchy

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `inspect_empty_shell` | `MainWindow(context=DocumentContext())` | Central canvas, hierarchy dock, inspector dock, and status bar exist; scene-dependent actions (`Undo`, `Redo`, `Stop Preview`) are disabled gracefully |
| 2 | `verify_menu_hierarchy` | `File, Edit, View, Tools, Run, Help` | Menu bar has the exact 6 top-level menus in order with expected internal separator groupings |
| 3 | `verify_menu_shortcuts` | `Ctrl+Shift+O`, `Ctrl+O`, `Ctrl+S`, `Ctrl+Z`, `Ctrl+Y`, `Ctrl+0..3`, `F5`, `Shift+F5`, `F1` | Standard accelerator key sequences are bound on menu actions |

### Scenario B: Toolbar Functional Zones, Icons & Scene Combobox

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `verify_toolbar_zones` | `Main Toolbar` | Toolbar actions are grouped in strict zone order (Project, History, Scene, View/Panes, Preview, Tools) separated by visual dividers |
| 2 | `verify_toolbar_icons_and_omissions` | `Main Toolbar` buttons | Every toolbar button has a non-null icon and tooltip; geometry/selection toggles and Open Scene dialog button are omitted |
| 3 | `select_scene_from_toolbar` | `scene_name="room_alt.yaml"` | Toolbar scene combobox lists both scenes, syncs active scene, and switching loads `room_alt.yaml` immediately |
| 4 | `verify_undo_redo_toolbar_sync` | `select_walkbox` -> `drag_selection` -> `undo` -> `redo` | Undo/Redo toolbar actions enable/disable in sync with `QUndoStack` |

### Scenario C: Status Bar Coordinates & Independent Pane Toggles

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `move_cursor_over_canvas` | `offset_x=120, offset_y=80` | Status bar coordinate label updates dynamically (`X: ..., Y: ...`) |
| 2 | `toggle_main_pane` | `game`, `guide`, `edit` | Each pane toggles independently via toolbar/View menu actions with `Ctrl+1`, `Ctrl+2`, `Ctrl+3` bindings |

---

## 3. Boundary & Error Scenarios
- Launching `MainWindow` with no active project populates the scene combobox with `(No scenes found)` and disables it without crashing.
- Moving the cursor across the canvas outside or inside the viewport updates status bar coordinates cleanly without throwing exceptions.
