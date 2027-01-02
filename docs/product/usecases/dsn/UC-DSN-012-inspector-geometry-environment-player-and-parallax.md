---
id: UC-DSN-012
title: inspector-geometry-environment-player-and-parallax
type: usecase
status: approved
description: "Verify InspectorPanel context switching, in-place refresh stability, Walkbox/Hotspot/PolygonDetailWidget editing, Environment/WorldBounds, Audio, Entrances, and LayerInspector with Undo/Redo."
subsystem: pacdesigner
category: PROPERTY_INSPECTORS_AND_LIFECYCLE
actor: Game Designer
tags: [usecase, pacdesigner, e2e, inspector, walkbox, hotspot, environment, entrances, parallax]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py
  test_marker: UC-DSN-012
---

# UC-DSN-012: Inspector Geometry, Environment, Player, Entrances & Parallax

## Metadata
- **Category:** `PROPERTY_INSPECTORS_AND_LIFECYCLE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/dsn/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial Document State:** Sandbox scene loaded with walkbox, hotspots, drawings, and environment.
- **Active Selection:** None initially.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Context Switching, In-Place Refresh, Walkbox & Polygon Detail Table

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `clear_selection` -> `select_tree_item` | None -> `walkbox` -> `hotspot` -> `drawing` | Empty placeholder shown when unselected; `InspectorPanel` mounts matching form |
| 2 | `verify_in_place_spinbox_preservation` | edit walkbox vertex + external canvas drag | Active `WalkboxInspector` and `CoordinateListWidget` spinboxes are preserved in-place |
| 3 | `add_reorder_delete_polygon_points` | `CoordinateListWidget` + canvas vertex select | Add, move-up, delete (respecting min 3 vertices), and canvas-to-table row sync |

### Scenario B: Hotspot, Environment/World Bounds & Audio Inspectors

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `edit_hotspot_in_inspector` | `name`, `walk_to`, polygon table | `UpdateHotspotPropertyCommand` & `walk_to` commit with Undo/Redo |
| 2 | `edit_world_bounds_in_inspector` | `environment` (`SceneEnvironmentInspector`) -> `Use Custom World Bounds` toggle + `width=2560, height=1200` | `SceneEnvironmentInspector` manages `world_bounds` with viewport defaults, toggle reset to `None`, and atomic Undo/Redo while `EnvironmentInspector` (`background`/`foreground`) omits `world_bounds` |
| 3 | `edit_audio_in_inspector` | `audio` -> `music_volume=0.5, loop=False, fade=2.0` | `AudioInspector` configures BGM/ambience channels |

### Scenario C: Entrances & Parallax Layer Inspectors

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `add_and_edit_entrances` | `entrances` -> `entrance:gate` | `EntrancesInspector` adds entrance; `EntranceDetailInspector` shows read-only ID & edits X/Y/direction with Undo |
| 2 | `edit_layer_in_inspector` | `layer:far_bg` -> `z_index=-25, scroll_x=0.35, keep_aspect_ratio=True, scale_x=2.0` | `LayerInspector` updates parallax attributes and paired `Scale X`/`Scale Y` atomically with Undo/Redo |

---

## 3. Boundary & Error Scenarios
- Deleting a vertex via `CoordinateListWidget` when only 3 vertices remain is rejected cleanly.
- Toggling `Render drop shadow` in `PlayerInspector` defaults to `False` and supports atomic undo/redo (`F-DSN-INSPECTOR-009-C-005`).
- Editing standalone Hotspot metadata (`name`, `name_key`, optional `walk_to` toggle clearing to `None`, `enabled`, `visible_if`) and Actions CRUD (`+ Add`, inline edit with `QCompleter` suggestions, `-` remove) commits atomic `QUndoCommand`s reversible via `Ctrl+Z` / `Ctrl+Y` (`F-DSN-INSPECTOR-003-C-004..006`, `F-DSN-COMMAND-UNDO-002-C-003..004`).
