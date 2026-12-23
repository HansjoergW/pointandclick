---
id: UG-DSN-HIERARCHY
title: Scene Hierarchy & Entity Management
type: userguide
status: active
description: Guide to the Scene Designer Hierarchy tree structure, dual GamePane/GuidePane visibility columns, granular synchronization, parallax layers, and entity lifecycle actions.
tags: [userguide, designer, hierarchy, tree-view, entities]
---

# Scene Hierarchy & Entity Management

The **Scene Hierarchy** dock (`SceneTreeView`) is the single source of truth for selecting, organizing, creating, deleting, and toggling visibility of every element in a Scene.

---

## 1. Canonical Tree Structure & Selection Rules

Every loaded Scene is organized into clear structural groups (`F-DSN-HIERARCHY-001`, `F-DSN-HIERARCHY-006`, `F-DSN-HIERARCHY-007`, `F-DSN-HIERARCHY-008`):

```text
Scene: <scene_name>                                    [Game]   [Guide]
├── Environment
│   ├── Background                                      [x]       [-]
│   ├── Foreground                                      [ ]       [-]
│   ├── Layers (sorted by z_index)                      [-]       [-]
│   │   └── <layer_id>                                  [x]       [-]
│   ├── Audio                                           [-]       [-]
│   │   └── <emitter_id>  (static emitters only)        [-]       [x]
│   └── Scenery Hotspots                                [-]       [-]
│       └── <hotspot_id>                                [-]       [x]
├── Player & Navigation
│   ├── Player                                          [-]       [x]
│   │   └── Perspective Scaling (optional)              [-]       [x]
│   ├── Entrances                                       [-]       [x]
│   │   └── <entrance_id>                               [-]       [x]
│   ├── Walkbox                                         [-]       [x]
│   └── Static Obstacles                                [-]       [x]
├── Drawings
│   └── <drawing_id>                                    [x]       [x]
│       ├── Visual                                      [x]       [-]
│       ├── Movement (omitted if stationary)            [-]       [x]
│       ├── Hotspot (if attached)                       [-]       [x]
│       ├── Obstacle (if blocks_movement)               [-]       [x]
│       ├── Perspective Scaling (if configured)         [-]       [x]
│       └── Audio (if entity-attached emitter exists)   [-]       [x]
└── Cutscenes
    └── <cutscene_id>
```

### Selection & Label Conventions (`F-DSN-HIERARCHY-001`, `F-DSN-HIERARCHY-002`)
- **Strict `SingleSelection`:** Selecting a tree node activates its Property Inspector form and mounts its interactive handles exclusively on `EditorPane`.
- **Clean bare identifiers:** Nodes show clean IDs and category names without file paths, coordinate strings, vertex counts, or redundant `Drawing:` / `Entrance:` prefixes.
- **Clearing selection:** Click empty space below the tree nodes to deselect; clicking empty canvas space never clears tree selection.
- **Granular synchronization (`F-DSN-HIERARCHY-002`):** Editing properties, undoing, or redoing emits targeted `dataChanged` updates without collapsing your expanded tree branches.

---

## 2. Dual Visibility Columns (`GamePane` vs. `GuidePane`)

`SceneTreeView` provides two fixed-width visibility columns (`F-DSN-HIERARCHY-003`) while the primary name column expands with dock width:

- **`Game` Column (`GamePane`):** Controls visual art rendering. Shown on `Background`, `Foreground` (unchecked/hidden by default on Scene load), parallax `Layers`, composite `Drawing` parent nodes (master visual toggle), and `Visual` component sub-nodes.
- **`Guide` Column (`GuidePane`):** Controls passive reference wireframes, trajectories, and attenuation rings independently of `GamePane`. Shown on `Walkbox`, `Static Obstacles`, `Scenery Hotspots`, `Player`, `Entrances`, static `<emitter_id>` nodes, composite `Drawing` parent nodes (master guide toggle), and component sub-nodes (`Movement`, `Hotspot`, `Obstacle`, `Perspective Scaling`, `Audio`).
- **Auto-reveal on selection:** Selecting a hidden entity automatically enables its visibility so you can immediately see and edit it. Unchecked items render dimmed in the tree for quick scanning.
- **Master pane precedence:** Toggling a `Guide` column checkbox updates only `GuidePane` visibility without altering `GamePane` art visibility.

---

## 3. Creating & Deleting Scene Entities

All creation and deletion actions execute as atomic `QUndoCommand`s supporting full `Ctrl+Z` / `Ctrl+Y` undo/redo:

- **Scenery Hotspots (`F-DSN-HIERARCHY-001`):** Right-click **Environment → Scenery Hotspots** and choose **Add Hotspot**. Scene Designer assigns a unique ID, creates a 4-vertex rectangular polygon centered in the viewport with a default `walk_to` target, and selects it immediately.
- **Drawings (`F-DSN-HIERARCHY-005`):** Right-click **Drawings** to open the **Add Drawing** type-selection dialog (`static_image`, `animated_sprite`, etc.). Right-click an existing drawing (or press `Del`) to delete it atomically.
- **Parallax Scenery Layers (`F-DSN-HIERARCHY-006`):** `Environment → Layers` lists all `scenery.layers` sorted by `z_index`. Add or delete parallax layers via the context menu or `Del` key with full undo/redo.
- **Multiple Walkboxes (`F-DSN-HIERARCHY-008`):** `Player & Navigation → Walkboxes` lists all `player.walkboxes` entries as bare `<walkbox_id>` child nodes with individual `GuidePane` visibility toggles. Right-click **Walkboxes** → **Add Walkbox** to append a viewport-centered 4-vertex walkbox, or delete any walkbox (when more than one exists) via context menu / `Del` key with full undo/redo.
- **Static Positional Audio Emitters (`F-DSN-HIERARCHY-007`):**
  - `Environment → Audio` lists all `scene.audio.emitters` where `target_entity_id` is `None` (entity-attached emitters live strictly under their target `<drawing_id>` node).
  - Right-click **Environment → Audio** and select **Add Audio Emitter** to create a static emitter with a unique default ID (`emitter_N`), empty `file: ""`, viewport-centered `PixelPoint` position, `min_distance: 100`, `max_distance: 600`, and `bus: ambience`, immediately selecting the new node.
  - Delete static emitters via context menu or `Del` with atomic undo/redo.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-HIERARCHY-001` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | Scene element tree taxonomy, `SingleSelection`, clean labels, and Hotspot creation |
| `F-DSN-HIERARCHY-002` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | Granular `dataChanged` synchronization across edits and undo/redo |
| `F-DSN-HIERARCHY-003` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | Dual `GamePane`/`GuidePane` visibility columns, master toggles, and auto-reveal |
| `F-DSN-HIERARCHY-005` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | Drawing creation dialog and atomic `QUndoCommand` deletion lifecycle |
| `F-DSN-HIERARCHY-006` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | `Layers` node sorted by `z_index` with `GamePane` toggles and Add/Delete commands |
| `F-DSN-HIERARCHY-007` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | Static positional audio emitters under `Environment → Audio` with Guide toggles and Add/Delete |
| `F-DSN-HIERARCHY-008` | [DSN-HIERARCHY](../../product/specs/dsn/DSN-HIERARCHY.md) | Multiple named `Walkbox` polygons under `Player & Navigation → Walkboxes` with Guide toggles and Add/Delete |
