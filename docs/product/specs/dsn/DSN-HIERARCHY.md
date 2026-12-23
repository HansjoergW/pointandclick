---
id: SPEC-DSN-HIERARCHY
context_id: DSN-HIERARCHY
title: "Scene Designer Hierarchy Tree View and Entity Organization"
type: specification
status: ACTIVE
description: "Interactive tree view reflecting entity layers, walkboxes, and hotspots with bidirectional canvas selection synchronization."
last_updated: 2026-12-23
tags: [specification, designer, hierarchy, tree_view, entities]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-SHELL
---

# SPEC-DSN-HIERARCHY: Scene Designer Hierarchy Tree View and Entity Organization

## Context

### Scope & Boundaries
- **In Scope:** Scene hierarchy tree model (`SceneTreeModel`), tree view widget (`SceneTreeView`), tree nodes (`TreeNode`), structural entity categorization (scenery backgrounds/foregrounds/drawings, player navigation start points, entrances, walkboxes, and hotspots), bidirectional selection synchronization between the tree and canvas items, granular data update signaling, and layer visibility checkboxes.
- **Out of Scope:** Direct manipulation of geometry vertices (handled by `DSN-CANVAS`), property forms and numeric editors (handled by `DSN-INSPECTOR`), undo history recording and command execution (handled by `DSN-COMMAND-UNDO`), and window dock management (handled by `DSN-SHELL`).

### Narrative Story
> **As a** game designer managing complex scenes with numerous overlapping objects,
> **I want to** view and navigate all scene items in a structured hierarchy tree,
> **So that** I can easily find, select, hide, or organize entities, walkboxes, and hotspots regardless of canvas zoom or stacking order.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Tree selection synchronously highlights items on the canvas, and vice versa.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Node reordering or deletion dispatches through undo commands.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Tree selection changes drive which inspector panel is displayed.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Hosts the hierarchy dock panel within the application shell layout.

---

## Features

### F-DSN-HIERARCHY-001: Scene Element Hierarchy Tree Navigation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `af015`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides the hierarchical scene tree model and view displaying all elements in the active scene with selection synchronization driving the active canvas edit plane.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-001-C-001` | Tree view categorizes loaded scene elements under three structured groups: Environment (Background, Foreground, Audio, Scenery Hotspots), Player & Navigation (Player, Entrances, Walkbox, Static Obstacles), and Drawings. | `IMPLEMENTED` | `true` | `235c3` |
| `F-DSN-HIERARCHY-001-C-002` | Selecting a tree node sets the single active document selection, displaying its properties in inspector and activating its interactive handles on canvas Edit Plane. | `IMPLEMENTED` | `true` | `cbe72` |
| `F-DSN-HIERARCHY-001-C-003` | Entity selection occurs strictly via the tree view, with canvas clicks over passive items never stealing or mutating tree selection. | `IMPLEMENTED` | `true` | `3f66d` |
| `F-DSN-HIERARCHY-001-C-004` | Tree view enforces strict SingleSelection mode where selecting an entity activates its interactive handles on the canvas Edit Plane. | `IMPLEMENTED` | `true` | `05088` |
| `F-DSN-HIERARCHY-001-C-005` | Entity selection is cleared strictly by clicking empty space in the hierarchy tree view; clicks on empty canvas areas never deselect. | `IMPLEMENTED` | `true` | `5467e` |
| `F-DSN-HIERARCHY-001-C-006` | Drawings in tree view are structured as composite entity nodes displaying defined component child nodes only (Visual, optional dynamic Movement, optional Hotspot, optional Obstacle, optional Perspective Scaling, optional Audio). | `IMPLEMENTED` | `true` | `145ec` |
| `F-DSN-HIERARCHY-001-C-007` | Player node in tree view represents initial placement (edited in inspector) and provides optional individual Perspective Scaling child item. | `IMPLEMENTED` | `true` | `a8da3` |
| `F-DSN-HIERARCHY-001-C-008` | Tree node labels display clean identifiers and category names without file paths, start coordinates, vertex counts, obstacle dimensions, or redundant item count badges. | `IMPLEMENTED` | `true` | `8ecdb` |
| `F-DSN-HIERARCHY-001-C-009` | Drawing and entrance tree nodes display bare identifiers without redundant Drawing: or Entrance: title prefixes. | `IMPLEMENTED` | `true` | `dcb67` |
| `F-DSN-HIERARCHY-001-C-010` | Tree view context menu on scenery hotspots category node provides an action to create a new hotspot entity in the active scene. | `IMPLEMENTED` | `true` | `bf730` |
| `F-DSN-HIERARCHY-001-C-011` | Context menu creation action dispatches a command that registers the new hotspot and immediately selects it in the hierarchy tree. | `IMPLEMENTED` | `true` | `f1088` |
| `F-DSN-HIERARCHY-001-C-012` | Tree view context menu creation generates a default unique hotspot identifier, rectangular 4-vertex geometry centered in viewport, and default walk-to coordinate. | `IMPLEMENTED` | `true` | `fc70f` |


### F-DSN-HIERARCHY-002: Granular Model Updates and Document Synchronization
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `46129`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides granular update handling for modified scene entities without resetting the complete tree model.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-002-C-001` | Modifying entity properties emits targeted dataChanged signals without triggering full tree model resets. | `IMPLEMENTED` | `true` | `bf813` |
| `F-DSN-HIERARCHY-002-C-002` | Undoing or redoing scene modifications reflects updated titles and entity counts in the hierarchy tree. | `IMPLEMENTED` | `true` | `5d473` |

### F-DSN-HIERARCHY-003: Layer and Entity Visibility Toggles in Hierarchy
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `ba61a`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides dual-column visibility toggles in the hierarchy tree for GamePane (visual graphics) and GuidePane (wireframes, trajectories, and gizmos) with parent master toggles and component-specific leaf controls.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-003-C-001` | SceneTreeView provides two dedicated visibility toggle columns: GamePane (visual presentation) and GuidePane (reference wireframes, trajectories, and gizmos). | `IMPLEMENTED` | `true` | `c8e03` |
| `F-DSN-HIERARCHY-003-C-002` | Composite Drawing parent nodes provide master toggles for both GamePane (toggling entity visual rendering) and GuidePane (toggling all entity gizmos and outlines). | `IMPLEMENTED` | `true` | `f70ca` |
| `F-DSN-HIERARCHY-003-C-003` | Component sub-nodes show a toggle strictly in the column matching their target pane: Visual shows only GamePane toggle; Movement, Hotspot, Obstacle, Perspective, and Audio show only GuidePane toggle. | `IMPLEMENTED` | `true` | `09ea7` |
| `F-DSN-HIERARCHY-003-C-004` | Environment background and foreground items show only GamePane toggle, with foreground defaulting to unchecked (hidden) upon loading. | `IMPLEMENTED` | `true` | `5826f` |
| `F-DSN-HIERARCHY-003-C-005` | Navigation and environment wireframe nodes (Walkbox, Static Obstacles, Scenery Hotspots, Player start, Entrances) show only GuidePane toggle. | `IMPLEMENTED` | `true` | `98a01` |
| `F-DSN-HIERARCHY-003-C-006` | Selecting a hidden tree entity automatically enables its visibility so its visuals and edit handles become immediately visible on canvas. | `IMPLEMENTED` | `true` | `a3d36` |
| `F-DSN-HIERARCHY-003-C-007` | Tree items provide visual styling reflecting canvas visibility with dimmed text or status icons when unchecked. | `IMPLEMENTED` | `true` | `675d7` |
| `F-DSN-HIERARCHY-003-C-008` | Visibility toggle columns for GamePane and GuidePane enforce fixed minimal widths, with only the primary item column expanding on view resize. | `IMPLEMENTED` | `true` | `8b171` |
| `F-DSN-HIERARCHY-003-C-009` | Guide column checkboxes in SceneTreeView toggle corresponding element guide wireframes and gizmos on GuidePane independently of GamePane visual state. | `IMPLEMENTED` | `true` | `aa134` |
| `F-DSN-HIERARCHY-003-C-010` | SceneTreeModel guide checkbox modifications dispatch strictly to pane='guide' visibility in DocumentContext without mutating general entity_visibility or GamePane state. | `IMPLEMENTED` | `true` | `92fa0` |



### F-DSN-HIERARCHY-005: Scene Entity Creation and Deletion Lifecycle
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `62a8b`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Provides scene tree context menus and toolbar actions to create, configure, and delete drawing entities.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-005-C-001` | Context menu on Drawings root provides actions to instantiate new drawings with type selection dialog. | `IMPLEMENTED` | `true` | `e00bf` |
| `F-DSN-HIERARCHY-005-C-002` | Context menu on drawing items provides delete action executing via QUndoCommand with atomic undo and redo. | `IMPLEMENTED` | `true` | `1a703` |
| `F-DSN-HIERARCHY-005-C-003` | `AddDrawingDialog` scopes `static_img_object` asset selection to `assets/objects/` via the expanded `ScopedAssetPicker` and initializes the created `StaticImageDrawingModel` with both `image` and optional `object_id`, using the cropped object pixel dimensions for default `drawbox` sizing. | `IMPLEMENTED` | `true` | `a78b7` |

---

### F-DSN-HIERARCHY-006: Parallax Scenery Layers Tree Integration
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `fc0ff`
- **Visual Reference:** ![Hierarchy Tree & 3-Pane Viewport](../../../IdeasGathering/assets/designer_3pane_viewport_clipping.svg)

Hierarchy Tree displays a `Layers` node alongside `Background` and `Foreground`, sorted by `z_index`, with per-layer visibility toggles and Add/Delete context actions.

| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-006-C-001` | `Layers` group node displays all `scenery.layers` sorted by `z_index` with individual `COL_GAME` visibility toggles. | `IMPLEMENTED` | `true` | `85662` |
| `F-DSN-HIERARCHY-006-C-002` | Users can add and delete parallax layers via Hierarchy Tree context menu and `Del` key with `QUndoCommand` undo/redo support. | `IMPLEMENTED` | `true` | `5a0ba` |

---

### F-DSN-HIERARCHY-007: Static Positional Audio Emitters under Environment Audio
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a21c1`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Displays static positional audio emitters (target_entity_id is None) as child nodes under Environment -> Audio with individual GuidePane visibility toggles and atomic Add/Delete lifecycle commands.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-007-C-001` | Environment -> Audio lists all scene.audio.emitters entries with target_entity_id is None as bare <emitter_id> child nodes while keeping entity-attached emitters strictly under their target Drawing node. | `IMPLEMENTED` | `true` | `03ca0` |
| `F-DSN-HIERARCHY-007-C-002` | Environment -> Audio retains empty [-] toggles in both visibility columns, while each static <emitter_id> child node displays a toggle strictly in the GuidePane column (COL_GUIDE). | `IMPLEMENTED` | `true` | `3c3de` |
| `F-DSN-HIERARCHY-007-C-003` | Context menu on Environment -> Audio provides an Add Audio Emitter action dispatching an atomic QUndoCommand that creates a static emitter with a unique default ID (emitter_N), empty file (""), viewport-centered PixelPoint position, min_distance=100, max_distance=600, and bus=ambience, and immediately selects the new node. | `IMPLEMENTED` | `true` | `96baa` |
| `F-DSN-HIERARCHY-007-C-004` | Static <emitter_id> child nodes support deletion via tree context menu and Del key, dispatching an atomic QUndoCommand with full undo/redo restoration. | `IMPLEMENTED` | `true` | `978fa` |

---

### F-DSN-HIERARCHY-008: Multiple Walkboxes Group and Lifecycle in Hierarchy
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e4699`
- **References:** [Ref: Hierarchy Architecture](#ref-hierarchy-architecture)

Displays all `player.walkboxes` entries as child nodes under `Player & Navigation -> Walkboxes` with individual GuidePane visibility toggles and atomic Add/Delete lifecycle commands.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-HIERARCHY-008-C-001` | `Player & Navigation` displays a `Walkboxes` group node (replacing the legacy single `Walkbox` leaf, with empty `[-]` GamePane toggle and master GuidePane toggle `COL_GUIDE`) listing all `player.walkboxes` entries as bare `<walkbox_id>` child nodes, each displaying a toggle strictly in the GuidePane column (`COL_GUIDE`). | `IMPLEMENTED` | `true` | `d9224` |
| `F-DSN-HIERARCHY-008-C-002` | Context menu on `Walkboxes` provides an `Add Walkbox` action dispatching an atomic `QUndoCommand` (`AddWalkboxCommand`) that creates a new `WalkboxModel` with the lowest unused `walkbox_<N>` ID, a 4-vertex integer-snapped rectangular `PixelPolygon` (`DR-007`) centered on the current viewport, and `enabled_if=None`, immediately selecting the new node. | `IMPLEMENTED` | `true` | `a33ab` |
| `F-DSN-HIERARCHY-008-C-003` | `<walkbox_id>` child nodes support deletion via tree context menu and `Del` key dispatching an atomic `QUndoCommand` (`DeleteWalkboxCommand`) that clears any dangling selection on delete and restores the walkbox at its original index with exact `id`, `polygon`, and `enabled_if` on undo; deletion is disabled when only one walkbox remains in `player.walkboxes`. | `IMPLEMENTED` | `true` | `b33e0` |

---

## References

### Ref: Hierarchy Architecture
- Architecture reference: `src/pacdesigner/hierarchy/`.
- Technical implementation: `SceneTreeModel` in `src/pacdesigner/hierarchy/scene_tree_model.py` and `SceneTreeView` in `src/pacdesigner/hierarchy/scene_tree_view.py`.

#### Canonical Scene Tree Taxonomy & Column Layout:
```text
Tree Nodes & Components                                     [🎮 Game]  [🧭 Guide]
Scene: <scene_name>
├── 🌍 Environment
│   ├── 🖼️ Background                                          [👁️]        [-]
│   ├── 🖼️ Foreground                                          [ ]         [-]
│   ├── 🔊 Audio                                               [-]         [-]
│   │   └── 📡 <emitter_id>                                    [-]         [👁️]
│   └── 🎯 Scenery Hotspots                                    [-]         [-]
│       ├── <hotspot_id>                                       [-]         [👁️]
│       └── <exit_id>                                          [-]         [👁️]
│
├── 🚶 Player & Navigation
│   ├── 👤 Player                                              [-]         [👁️]
│   │   └── 📈 Perspective Scaling                             [-]         [👁️]
│   ├── 🚪 Entrances                                           [-]         [👁️]
│   │   ├── <entrance_id>                                      [-]         [👁️]
│   ├── 📐 Walkboxes                                           [-]         [👁️]
│   │   └── <walkbox_id>                                       [-]         [👁️]
│   └── 🚧 Static Obstacles                                    [-]         [👁️]
│
└── 🎨 Drawings
    ├── 📦 <drawing_id>                                        [👁️]        [👁️]
    │   ├── 🖼️ Visual                                          [👁️]        [-]
    │   ├── 🚶 Movement (omitted if stationary)                [-]         [👁️]
    │   ├── 🎯 Hotspot                                         [-]         [👁️]
    │   ├── 🚧 Obstacle                                        [-]         [👁️]
    │   ├── 📈 Perspective Scaling                             [-]         [👁️]
    │   └── 🔊 Audio                                           [-]         [👁️]
    └── 📦 <stationary_drawing_id>                             [👁️]        [👁️]
        └── 🖼️ Visual                                          [👁️]        [-]
```


