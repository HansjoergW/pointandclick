---
id: SPEC-DSN-INSPECTOR
context_id: DSN-INSPECTOR
title: "Scene Designer Property Inspectors and Contextual Panels"
type: specification
status: ACTIVE
description: "Context-sensitive property inspectors for modifying selected scene entities, hotspots, walkboxes, and movement trajectories."
last_updated: 2027-01-02
tags: [specification, designer, inspector, properties, panels]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-SHELL
---

# SPEC-DSN-INSPECTOR: Scene Designer Property Inspectors and Contextual Panels

## Context

### Scope & Boundaries
- **In Scope:** Property inspector panel framework (`InspectorPanel`), specialized property sections (`DrawingInspector`, `HotspotInspector`, `WalkboxInspector`, `MovementInspectorRegistry`, `EllipseMovementSection`, `PatrolMovementSection`), two-tier coordinate spinners with atomic undo integration, polygon coordinate detail tables, and bidirectional synchronization with active canvas selections.
- **Out of Scope:** Direct rendering of gizmos on the canvas (handled by `DSN-CANVAS`), undo stack lifecycle (handled by `DSN-COMMAND-UNDO`), dock window management (handled by `DSN-SHELL`), and tree view hierarchy rendering (handled by `DSN-HIERARCHY`).

### Narrative Story
> **As a** game designer configuring scene objects,
> **I want to** select any entity, hotspot, walkbox, or movement path and inspect or fine-tune its properties in an organized panel,
> **So that** I can adjust coordinates, IDs, interaction verbs, and movement patrol points with numeric precision.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Property adjustments in inspector panels update visual canvas items in-place.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Inspector property edits create atomic commands on the shared undo stack.
- [SPEC-DSN-HIERARCHY](./DSN-HIERARCHY.md) — Selection events in the tree hierarchy populate the active inspector.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Hosts the inspector dock panel within the application window layout.

---

## Features

### F-DSN-INSPECTOR-001: Context-Sensitive Property Inspector Container
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `15287`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a context-sensitive inspector container that dynamically switches between property forms based on active document selection.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-001-C-001` | Selection changes in DocumentContext dynamically mount the matching inspector form for Walkbox, Hotspot, or Drawing. | `IMPLEMENTED` | `true` | `64185` |
| `F-DSN-INSPECTOR-001-C-002` | Displays an informative empty placeholder when no editable element is selected. | `IMPLEMENTED` | `true` | `60eff` |
| `F-DSN-INSPECTOR-001-C-003` | External document modifications refresh the active inspector form in-place without losing focus. | `IMPLEMENTED` | `true` | `e0f4e` |

### F-DSN-INSPECTOR-002: Walkbox Polygon Inspector and Detail Editing
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e7010`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a specialized property editor for walkbox polygon metadata and vertex coordinate inspection.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-002-C-001` | Displays total vertex count and embeds a polygon detail widget bound to WalkboxPolygonAdapter. | `IMPLEMENTED` | `true` | `a9db5` |
| `F-DSN-INSPECTOR-002-C-002` | Numeric vertex coordinates update the active walkbox model dynamically via undo commands. | `IMPLEMENTED` | `true` | `7ce80` |
| `F-DSN-INSPECTOR-002-C-003` | Selecting a `<walkbox_id>` child node mounts `WalkboxInspector` bound to that specific `WalkboxModel` (selecting the `Walkboxes` group node mounts the empty placeholder), exposing an editable `ID` field (rejecting empty, whitespace-only, or duplicate IDs without mutating the model, and preserving tree selection and visibility state on rename), an optional `Enabled If` Ink condition field (trimming empty input to `None`), total vertex count, and the `CoordinateListWidget` bound to the selected walkbox's polygon, committing all property and vertex edits via atomic `QUndoCommand`s. | `IMPLEMENTED` | `true` | `a5b86` |

### F-DSN-INSPECTOR-003: Hotspot Property and Interaction Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `69b12`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a dedicated property editor for hotspot identifiers, localized names, walk-to positions, and custom boundaries.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-003-C-001` | Editing hotspot name or localized string key dispatches UpdateHotspotPropertyCommand on commit. | `IMPLEMENTED` | `true` | `a1eda` |
| `F-DSN-INSPECTOR-003-C-002` | Editing walk-to coordinate spinners updates the hotspot target point with atomic undo support. | `IMPLEMENTED` | `true` | `55db1` |
| `F-DSN-INSPECTOR-003-C-003` | Embeds a polygon detail widget for inspecting and modifying custom polygon hotspot boundaries. | `IMPLEMENTED` | `true` | `aa0f1` |
| `F-DSN-INSPECTOR-003-C-004` | Both `HotspotInspector` (standalone Hotspots) and `EmbeddedHotspotSection` (embedded Drawing Hotspots) embed a shared `HotspotPropertiesWidget` exposing `name`, `name_key`, optional `walk_to` (checkable toggle enabling/disabling X/Y integer `QSpinBox` coordinates, clearing to `None` when unchecked), `enabled` (`QCheckBox`, default `True`), and `visible_if` (`QLineEdit`, trimming empty input to `None`), committing every change via atomic `UpdateHotspotPropertyCommand` with full Undo/Redo and live in-place refresh. | `IMPLEMENTED` | `true` | `46ff9` |
| `F-DSN-INSPECTOR-003-C-005` | `HotspotPropertiesWidget` provides a full `Actions` editor displaying existing `(verb, payload)` rows with in-place payload editing (updating unchanged keys in-place without tearing down focused widgets), per-row `-` removal, and an `+ Add Action` control (editable verb selector pre-populated with unused standard verbs `look`, `use`, `talk`, `walk` and discovered `use_item_<id>` keys from the project's inventory database, rejecting empty or duplicate verb keys), committing all add, edit, and remove mutations via atomic `QUndoCommand`s (`AddHotspotActionCommand`, `UpdateHotspotActionCommand`, `RemoveHotspotActionCommand`). | `IMPLEMENTED` | `true` | `91210` |
| `F-DSN-INSPECTOR-003-C-006` | Action payload fields in `HotspotPropertiesWidget` provide case-insensitive `QCompleter` autocomplete suggestions aggregated from the active scene and project: `cutscene:<id>` (scene cutscenes), `change_scene:<scene_id>` (discovered project Scene Bundles), `audio:<relative_path>` (project/scene audio files), `ink:<knot>` (discovered `.ink` knot headers), and canonical action prefixes (`ink:`, `cutscene:`, `change_scene:`, `audio:`). | `IMPLEMENTED` | `true` | `d7742` |
| `F-DSN-INSPECTOR-003-C-007` | `HotspotPropertiesWidget` includes `get` in standard verbs and supersedes the flat payload input of `C-006` with a Structured Action Editor per row: an Action Type selector (`Change Scene`, `Pickup Item`, `Ink Knot`, `Cutscene`, `Audio`, `Custom / Text`) dynamically switching context-aware target controls (`Change Scene`: Target Scene dropdown + Target Entrance dropdown populated from target scene `entrances`; `Pickup Item`: Inventory Item dropdown + optional `:i18n_key` field with i18n completer; `Ink Knot`: filterable knot dropdown; `Cutscene`: scene cutscene dropdown; `Audio`: filterable audio dropdown/picker; `Custom / Text`: text/i18n field with i18n completer and `⚡` auto-fill generating `hotspot.<scene_id>.<hotspot_id>.<verb>`), preserving unknown/in-progress raw targets non-destructively, defaulting new rows by verb (`get` → `Pickup Item`, `talk` → `Ink Knot`, `look` → `Custom / Text`), serializing transparently to canonical `scene.yaml` strings via atomic `QUndoCommand`s, and providing a 1-click `+ Add Scene Exit` preset (`walk` + `Change Scene`). | `DEFINED` | `false` | `e751e` |
| `F-DSN-INSPECTOR-003-C-008` | `HotspotPropertiesWidget` provides a 1-click auto-fill (`⚡`) button next to `name_key` that generates `hotspot.<scene_id>.<hotspot_id>.name` per `DR-008` (committing via `UpdateHotspotPropertyCommand`), paired with a case-insensitive `QCompleter` backed by `ProjectSymbolIndex` i18n keys. | `DEFINED` | `false` | `fdc0f` |

### F-DSN-INSPECTOR-004: Unified Component-Composed Drawing Property Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f7401`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a unified, card-based drawing inspector displaying all entity components regardless of whether parent or subnode is selected.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-004-C-001` | Displays drawing ID, type discriminator, asset image path, and game drawbox coordinates. | `IMPLEMENTED` | `true` | `b5eda` |
| `F-DSN-INSPECTOR-004-C-002` | `DrawingVisualSection` exposes `Anchor Offset Y` (`anchor_offset_y`) and `Elevation` (`elevation`) spinboxes with two-tier spinner dispatch (`P-CDE-QT6-013`) and atomic `QUndoCommand` commits for ground-contact compensation and hover height. | `IMPLEMENTED` | `true` | `fcbf6` |
| `F-DSN-INSPECTOR-004-C-003` | Provides collision toggles and spinboxes for vertical obstacle depth (`obstacle_depth_y`) and optional explicit obstacle width (`obstacle_width`) using two-tier spinner dispatch (`P-CDE-QT6-013`) with live canvas obstacle footprint preview on `valueChanged` and atomic `UpdateDrawingObstacleCommand` (`QUndoCommand`) commits on `editingFinished` and `blocks_movement` toggles. | `IMPLEMENTED` | `true` | `b0cfa` |
| `F-DSN-INSPECTOR-004-C-004` | Selecting either drawing parent or child component nodes in the hierarchy tree displays the complete composite drawing inspector. | `IMPLEMENTED` | `true` | `37f74` |
| `F-DSN-INSPECTOR-004-C-005` | Selecting a specific child node in the tree automatically scrolls and focuses the corresponding component section. | `IMPLEMENTED` | `true` | `ad331` |
| `F-DSN-INSPECTOR-004-C-006` | Provides interactive drawbox coordinate spinners with auto-calculated aspect ratio from image pixel dimensions. | `IMPLEMENTED` | `true` | `01b5d` |
| `F-DSN-INSPECTOR-004-C-007` | Provides explicit action controls to dynamically add or remove movement, hotspot, obstacle, and audio components on a drawing entity. | `IMPLEMENTED` | `true` | `b7d1a` |
| `F-DSN-INSPECTOR-004-C-008` | Hotspot component on drawings exposes localized name key and action verbs without requiring polygon boundary definition. | `IMPLEMENTED` | `true` | `4c83f` |
| `F-DSN-INSPECTOR-004-C-009` | For `static_img_object` and `moving_image` drawings, `DrawingInspector` displays both the asset path and optional `object_id` (when referencing an `Object-Sheet Manifest`), auto-computes aspect ratio from the cropped region dimensions (`width`, `height`) rather than the full sheet dimensions, and commits `(image, object_id)` transitions (including clearing `object_id` to `None` when switching from a sheet object to a standalone image, or setting both when switching to a sheet object) in a single atomic `QUndoCommand` without intermediate validation errors. | `IMPLEMENTED` | `true` | `3717f` |
| `F-DSN-INSPECTOR-004-C-010` | For `static_img_object` and `moving_image` drawings, `DrawingInspector` exposes `Flip Horizontal` (`flip_x`) and `Flip Vertical` (`flip_y`) checkboxes bound to the drawing model, committing each toggle via an atomic `QUndoCommand` and immediately refreshing the canvas drawing. | `IMPLEMENTED` | `true` | `d85ae` |
| `F-DSN-INSPECTOR-004-C-011` | For `animated_sprite` and `moving_image` drawings, `DrawingInspector` (`DrawingVisualSection`) exposes a `Render drop shadow` (`draw_shadow`) checkbox defaulting to `False` when unset, committing toggles via an atomic `QUndoCommand`. | `IMPLEMENTED` | `true` | `3e1d5` |
| `F-DSN-INSPECTOR-004-C-012` | For `animated_sprite` drawings, `DrawingVisualSection` displays effective inherited values from the assigned `Sprite-Sheet Manifest` `defaults` block for `draw_shadow`, `anchor_offset_y`, and `elevation` when unset (`None`) in the scene, provides explicit per-field reset-to-inherit controls that clear overrides back to `None` via atomic `QUndoCommand`s (`UpdateDrawingShadowCommand`, `UpdateDrawingVerticalOffsetsCommand`), and `SceneIO.save_scene` omits inherited (`None`) fields from `scene.yaml`. | `IMPLEMENTED` | `true` | `88d6f` |
| `F-DSN-INSPECTOR-004-C-013` | `DrawingVisualSection` (via a decomposed transform widget) replaces Drawbox coordinate inputs and uniform `Scale` with unified sizing controls for all three drawing types (`static_img_object`, `moving_image`, `animated_sprite`): ground anchor `Position X` / `Position Y` (`QSpinBox`, for `static_img_object`), exact integer virtual-pixel `Width (px)` and `Height (px)` (`QSpinBox`, `>= 1`, primary source of truth), synchronized convenience `Scale X` and `Scale Y` (`QDoubleSpinBox`, computed against native asset/region/frame dimensions), a `Lock Aspect Ratio` toggle (default ON when current aspect matches native, clamping paired axis via `max(1, round(...))`), and a `Reset 1:1 Native` button (clearing `width`/`height` to `None`, disabled when already native), using two-tier spinner dispatch (`P-CDE-QT6-013`) where changing `Width`/`Height` or `Scale X`/`Scale Y` keeps the bottom-center ground anchor fixed and commits a single atomic `QUndoCommand` (`UpdateDrawingSizeCommand` / `UpdateDrawingPositionCommand`). | `IMPLEMENTED` | `true` | `c8283` |

### F-DSN-INSPECTOR-005: Extensible Movement Trajectory Inspector Registry
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `0747d`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides an extensible registry decoupling movement trajectory inspector sub-widgets from the drawing inspector.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-005-C-001` | Movement trajectory sections register dynamically by discriminator string without coupling core engine to Qt. | `IMPLEMENTED` | `true` | `faf93` |
| `F-DSN-INSPECTOR-005-C-002` | Patrol movement section provides waypoint coordinate editing and traversal mode selection. | `IMPLEMENTED` | `true` | `be349` |
| `F-DSN-INSPECTOR-005-C-003` | Ellipse movement section provides numeric controls for center, horizontal/vertical radii, angular speed, and `elevation_drift` (without duplicating the drawing's `elevation` field). | `IMPLEMENTED` | `true` | `1be00` |

### F-DSN-INSPECTOR-006: Reusable Polygon Detail Table and Vertex Manipulation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `5214b`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a reusable polygon detail table and vertex manipulation widget bound via PolygonAdapterProtocol.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-006-C-001` | Displays vertices in a tabular format with indexed rows and integer spinboxes (`QSpinBox`) for X and Y virtual-pixel coordinates (per `DR-007`). | `IMPLEMENTED` | `true` | `1b1d8` |
| `F-DSN-INSPECTOR-006-C-002` | In-place coordinate updates preserve active spinbox instances when vertex count is unchanged. | `IMPLEMENTED` | `true` | `07c28` |
| `F-DSN-INSPECTOR-006-C-003` | Action buttons allow adding points, deleting points respecting minimum vertex count, and reordering vertex sequence. | `IMPLEMENTED` | `true` | `eec96` |
| `F-DSN-INSPECTOR-006-C-004` | Selecting a vertex on the canvas synchronizes and highlights the corresponding row in the detail table. | `IMPLEMENTED` | `true` | `14cf5` |

### F-DSN-INSPECTOR-007: Scoped Asset Pickers with Previews and Audio Auditioning
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e864e`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides scoped asset pickers restricted to project assets directories with thumbnail previews and audio auditioning.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-007-C-001` | Restricts asset browsing strictly within relative project asset paths such as assets/backgrounds/, assets/audio/, and assets/sprites/. | `IMPLEMENTED` | `true` | `87a0d` |
| `F-DSN-INSPECTOR-007-C-002` | Provides image preview thumbnails and dimension metadata within the image asset selection dialog. | `IMPLEMENTED` | `true` | `9702d` |
| `F-DSN-INSPECTOR-007-C-003` | Provides audio pre-play playback controls allowing preview auditioning before assigning audio files. | `IMPLEMENTED` | `true` | `a890f` |

### F-DSN-INSPECTOR-008: Project Symbol Index, Condition Autocomplete & Inline Reference Validation
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `1d27f`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a cached project-wide symbol index powering reusable condition autocomplete (`visible_if` / `enabled_if`) and non-blocking inline broken-reference warnings across property inspectors.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-008-C-001` | `ProjectSymbolIndex` (`pacdesigner.state`) caches project-wide authoring symbols — Scene Bundles with their `entrances` keys, Inventory Items (`item.<id>`), Ink Knots (`=== knot ===`), Ink `VAR` declarations + `has_item_<id>`, Audio relative paths, and scene-local/shared i18n keys — invalidating automatically on scene save and `DiskChangeWatcher` updates. | `DEFINED` | `false` | `b994c` |
| `F-DSN-INSPECTOR-008-C-002` | A reusable `ConditionLineEdit` widget combining a `!` (negate) toggle (adding/removing a leading `!` prefix on the trimmed expression, trimming empty input to `None`) with a case-insensitive `MatchContains` `QCompleter` fed by `ProjectSymbolIndex` (Ink `VAR`s, `has_item_<id>`, and active scene condition variables) is mounted for `visible_if` and `enabled_if` across `HotspotPropertiesWidget`, `DrawingInspector` / `DrawingVisualSection`, `WalkboxInspector`, and cutscene condition fields. | `DEFINED` | `false` | `d0282` |
| `F-DSN-INSPECTOR-008-C-003` | Inspector fields referencing project symbols display non-blocking inline warning badges (`⚠️` with descriptive tooltip) whenever the referenced target is absent from `ProjectSymbolIndex` (missing scene or entrance in `change_scene:`, missing item or i18n key in `pickup:`, missing Ink knot in `ink:`, undeclared Ink `VAR` in `visible_if`/`enabled_if`, or missing i18n key in `name_key`), without blocking editing or saving. | `DEFINED` | `false` | `02bd1` |
| `F-DSN-INSPECTOR-007-C-004` | Filters asset browsing strictly to YAML spritesheet manifests (*.yaml) within assets/sprites/ and its subdirectories. | `IMPLEMENTED` | `true` | `e1091` |
| `F-DSN-INSPECTOR-007-C-005` | Extracts the first frame of the primary animation clip from the companion texture and renders it as a scaled list item thumbnail icon. | `IMPLEMENTED` | `true` | `f21a2` |
| `F-DSN-INSPECTOR-007-C-006` | Renders an interactive animation preview pane with clip selection dropdown, QTimer-driven loop playback, play/pause toggle, and frame/fps metadata, prioritizing default animation selection by loop, then *south, then first available clip (case-insensitive). | `IMPLEMENTED` | `true` | `91bca` |
| `F-DSN-INSPECTOR-007-C-007` | Displays a `Create Sprite` button next to Open/Browse for animated drawables, launching `LpcSpriteCreatorDialog` (`DSN-LPC-SPRITE-CREATOR`) and auto-assigning the exported `<id>.yaml` path to the active entity. | `IMPLEMENTED` | `true` | `be2cf` |
| `F-DSN-INSPECTOR-007-C-008` | `ScopedAssetPicker` defaults to `assets/objects/` for `static_img_object` and `moving_image` assets, scanning for both standalone image files and `Object-Sheet Manifest` files (`*.yaml`/`*.yml`), expanding every valid manifest inline into individual selectable tiles displaying the cropped object thumbnail, `<object_id>` label, sheet subtitle/tooltip, and cropped `(width x height)` metadata, searchable by both `object_id` and `sheet_id`, while skipping malformed or unreadable YAML manifests with a logged warning. | `IMPLEMENTED` | `true` | `7ecb5` |
| `F-DSN-INSPECTOR-007-C-009` | Any image file referenced as the backing `image` of an `Object-Sheet Manifest` within the scanned directory is suppressed from the standalone image tile list to avoid clutter; re-opening the picker pre-selects the matching `(asset_path, object_id)` tile, and confirming a selection returns a typed `(asset_path, object_id)` result where `object_id` is `str` or `None`. | `IMPLEMENTED` | `true` | `fc4be` |

### F-DSN-INSPECTOR-008: Scene Environment and Audio Property Inspectors
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `b391b`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides dedicated inspector forms for scene environment background, foreground, and multi-channel audio configuration.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-008-C-001` | Background and foreground inspectors allow viewing dimensions and selecting replacement images via the scoped image picker. | `IMPLEMENTED` | `true` | `8ce9a` |
| `F-DSN-INSPECTOR-008-C-002` | Audio inspector provides independent configuration sections for background music and ambience with volume, loop, and fade-in parameters. | `IMPLEMENTED` | `true` | `2f5e7` |

### F-DSN-INSPECTOR-009: Player Start, Scaling, and Scene Entrances Inspectors
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `47946`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides dedicated property forms for player start configuration, individual scene entrance configuration, and numeric perspective scaling parameters.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-009-C-001` | Player inspector allows numeric editing of start position coordinates and optional scene-level perspective scaling planes. | `IMPLEMENTED` | `true` | `c1022` |
| `F-DSN-INSPECTOR-009-C-002` | Entrances inspector embeds a table widget to view, add, modify, and delete scene entrance positions and directions with atomic undo. | `IMPLEMENTED` | `true` | `bdafb` |
| `F-DSN-INSPECTOR-009-C-003` | Selecting an individual entrance child node mounts an individual entrance inspector form displaying read-only entrance identifier (`QLabel`) and editing x coordinate, y coordinate, and facing direction with atomic undo. | `IMPLEMENTED` | `true` | `bdb27` |
| `F-DSN-INSPECTOR-009-C-004` | `PlayerInspector` exposes a 3-mode perspective scaling selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) synchronized with `player.perspective_scaling` and `player.is_inheriting_perspective` via atomic `UpdatePlayerPropertyCommand`, displaying active inherited scene values in `Inherit` mode and a non-blocking informational notice when overriding or disabling a configured scene global perspective scaling. | `IMPLEMENTED` | `true` | `87759` |
| `F-DSN-INSPECTOR-009-C-005` | `PlayerInspector` exposes a `Render drop shadow` (`draw_shadow`) checkbox bound to `player.draw_shadow` (default `False`), committing toggles via an atomic `UpdatePlayerPropertyCommand` (`QUndoCommand`) and refreshing in-place on undo/redo. | `IMPLEMENTED` | `true` | `379ce` |
| `F-DSN-INSPECTOR-009-C-006` | `PlayerInspector` exposes `Anchor Offset Y` (`anchor_offset_y`, default `0`) and `Elevation` (`elevation`, default `0`) integer spinboxes using two-tier spinner dispatch (`P-CDE-QT6-013`), committing edits via an atomic `UpdatePlayerPropertyCommand` (`QUndoCommand`) and refreshing in-place on undo/redo. | `IMPLEMENTED` | `true` | `2c2fd` |
| `F-DSN-INSPECTOR-009-C-007` | `PlayerInspector` displays effective inherited values from the player `Sprite-Sheet Manifest` `defaults` block for `draw_shadow`, `anchor_offset_y`, and `elevation` when unset (`None`) in `scene.player`, provides explicit per-field reset-to-inherit controls that clear overrides back to `None` via atomic `UpdatePlayerPropertyCommand`s, and `SceneIO.save_scene` omits inherited (`None`) fields from `scene.yaml`. | `IMPLEMENTED` | `true` | `3e8f2` |

### F-DSN-INSPECTOR-010: Extensible Component Section Registry and Metadata Pipeline
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e5bcb`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides an extensible component inspector registry and dynamic metadata-driven attribute rendering pipeline.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-010-C-001` | Entity inspector dynamically queries registered component section providers to mount collapsible cards in priority order. | `IMPLEMENTED` | `true` | `1589d` |
| `F-DSN-INSPECTOR-010-C-002` | Supports UI attribute metadata descriptors or sibling metadata models specifying widget hints like asset pickers or range sliders. | `IMPLEMENTED` | `true` | `a8fb9` |
| `F-DSN-INSPECTOR-010-C-003` | Provides automated fallback inspection rendering schema-driven controls for external or unregistered component models. | `IMPLEMENTED` | `true` | `e90dd` |

### F-DSN-INSPECTOR-011: Drawing Perspective Scaling & Bidirectional Vertex Selection Sync
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `b647e`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Support for entity-level perspective scaling configuration in DrawingInspector and bidirectional synchronization between canvas vertex selection and CoordinateListWidget.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-011-C-001` | DrawingInspector incorporates an optional/checkable Perspective Scaling card allowing numeric configuration of entity y_near, scale_near, y_far, and scale_far with undo/redo. | `IMPLEMENTED` | `true` | `fb5af` |
| `F-DSN-INSPECTOR-011-C-002` | Selecting a vertex or handle on EditorPane automatically highlights the corresponding row in CoordinateListWidget and scrolls it into view. | `IMPLEMENTED` | `true` | `90f09` |
| `F-DSN-INSPECTOR-011-C-003` | `DrawingPerspectiveSection` exposes a 3-mode perspective scaling selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) synchronized with `drawing.perspective_scaling` and `drawing.is_inheriting_perspective` via atomic `UpdateDrawingPerspectiveScalingCommand`, displaying active inherited scene values in `Inherit` mode and a non-blocking informational notice when overriding or disabling a configured scene global perspective scaling. | `IMPLEMENTED` | `true` | `77c3f` |

---

### F-DSN-INSPECTOR-012: World Bounds & Parallax Layer Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a8582`
- **Visual Reference:** ![Parallax Layer Stacking](../../../IdeasGathering/assets/parallax_layers_stacking.svg)

Scene and Layer Inspectors expose `world_bounds` (`width`, `height`) and `scenery.layers` properties (`image`, `z_index`, `scroll_factor_x/y`, `offset_x/y`, `repeat_x/y`) with undo/redo.

| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-012-C-001` | Environment/Scene Inspector exposes `world_bounds` `width` and `height` editing with `QUndoCommand` undo/redo. | `IMPLEMENTED` | `true` | `1ac16` |
| `F-DSN-INSPECTOR-012-C-002` | Selecting a layer in the Hierarchy Tree opens a Layer Inspector for `image`, `z_index`, `scroll_factor_x/y`, `offset_x/y`, and `repeat_x/y` with `QUndoCommand` undo/redo. | `IMPLEMENTED` | `true` | `e64cc` |
| `F-DSN-INSPECTOR-012-C-003` | Selecting the `Environment` node in the Hierarchy Tree mounts a dedicated `SceneEnvironmentInspector` for `world_bounds` (`width`, `height`), while `Background` and `Foreground` inspectors (`EnvironmentInspector`) remain strictly focused on their image assets without duplicating `world_bounds` controls. | `IMPLEMENTED` | `true` | `b7fb4` |
| `F-DSN-INSPECTOR-012-C-004` | `SceneEnvironmentInspector` provides a `Use Custom World Bounds` toggle alongside `World Width` and `World Height` spinboxes (`>= 1`): when `world_bounds` is unset (`None`), spinboxes are disabled and display the project's configured virtual viewport dimensions from `game_config.json` (fallback `1280x720`); checking initializes `world_bounds` to the resolved viewport dimensions and enables spinboxes, unchecking resets `world_bounds` to `None`, and every toggle or dimension edit dispatches an atomic `QUndoCommand` and immediately refreshes canvas parallax scrollbars, `GamePane` clipping, and `ParallaxLayerElement` sizing. | `IMPLEMENTED` | `true` | `1b02c` |
| `F-DSN-INSPECTOR-012-C-005` | `LayerInspector` exposes `Scale X` and `Scale Y` double spinboxes (`0.01..100.0`, default `1.0`) using two-tier spinner dispatch (`P-CDE-QT6-013`) and a non-persisted `Keep Aspect Ratio` checkbox (checked by default when `abs(scale_x - scale_y) < 1e-6`, unchecked otherwise); when checked, editing either axis proportionally scales the paired axis preserving the active `scale_x / scale_y` ratio (clamped to `[0.01, 100.0]`) and commits both values in a single atomic `QUndoCommand`. | `IMPLEMENTED` | `true` | `17a2f` |
| `F-DSN-INSPECTOR-012-C-006` | `SceneEnvironmentInspector` exposes a checkable Scene Global Perspective Scaling section (`y_near`, `scale_near`, `y_far`, `scale_far`) bound to `scene.scenery.perspective_scaling`, using two-tier spinner dispatch (`P-CDE-QT6-013`) and committing edits or enable/disable toggles via an atomic `UpdateScenePerspectiveScalingCommand` (`QUndoCommand`) that immediately refreshes `GamePane` entity scales and `GuidePane` horizon reference lines. | `IMPLEMENTED` | `true` | `ae7e6` |

---

### F-DSN-INSPECTOR-013: Drawing Audio Emitter Component Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `8dd01`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a collapsible Audio Emitter component card (`DrawingAudioSection`) within `DrawingInspector` bound to `scene.audio.emitters` via `target_entity_id == drawing.id` with atomic undo/redo.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-013-C-001` | `DrawingInspector` displays a collapsible Audio Emitter card when an `AudioEmitterModel` with `target_entity_id == drawing.id` exists in `scene.audio.emitters`, and supports attaching/detaching it via `+ Add Component` and Remove controls with atomic `QUndoCommand` undo/redo. | `IMPLEMENTED` | `true` | `0f19c` |
| `F-DSN-INSPECTOR-013-C-002` | `DrawingAudioSection` exposes editable fields for `id`, `file` (via `AudioPreviewPicker` scoped to `assets/audio`), `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, and `enable_panning` using two-tier spinner dispatch and atomic `QUndoCommand` commits. | `IMPLEMENTED` | `true` | `2467e` |
| `F-DSN-INSPECTOR-013-C-003` | Selecting the `<drawing_id>:audio` child node in the Hierarchy Tree mounts `DrawingInspector` and automatically scrolls and focuses the Audio Emitter section. | `IMPLEMENTED` | `true` | `2ea0c` |

---

### F-DSN-INSPECTOR-014: Static Positional Audio Emitter Property Inspector
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `aa5a2`
- **References:** [Ref: Inspector Architecture](#ref-inspector-architecture)

Provides a dedicated inspector form when a static positional audio emitter child node under Environment -> Audio is selected, editing world position and all spatial audio parameters with atomic undo/redo.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-INSPECTOR-014-C-001` | Selecting a static <emitter_id> child node under Environment -> Audio mounts a dedicated static audio emitter inspector form bound to the corresponding AudioEmitterModel in scene.audio.emitters. | `IMPLEMENTED` | `true` | `3c294` |
| `F-DSN-INSPECTOR-014-C-002` | Exposes integer QSpinBox controls for static position (x, y) alongside editable controls for id, file (via AudioPreviewPicker scoped to assets/audio), bus, volume, min_distance, max_distance, attenuation_model, loop, and enable_panning using two-tier spinner dispatch and atomic QUndoCommand commits. | `IMPLEMENTED` | `true` | `90053` |
| `F-DSN-INSPECTOR-014-C-003` | Provides a Remove button that deletes the static audio emitter from scene.audio.emitters via an atomic QUndoCommand, clearing selection cleanly and restoring the emitter on undo. | `IMPLEMENTED` | `true` | `f934c` |
| `F-DSN-INSPECTOR-014-C-004` | Rejects or reverts empty or duplicate emitter IDs across all entries in scene.audio.emitters, preserves active tree selection and GuidePane visibility state on valid rename, and clamps min_distance >= 0 and max_distance >= max(1, min_distance) on commit. | `IMPLEMENTED` | `true` | `5109c` |

---

## References

### Ref: Inspector Architecture
- Architecture reference: `src/pacdesigner/inspector/`.
- Dynamic Container: `InspectorPanel` in `src/pacdesigner/inspector/inspector_panel.py`.
- Form Inspectors: `DrawingInspector`, `HotspotInspector`, `WalkboxInspector`.
- Polygon Detail: `PolygonDetailWidget` and `PolygonAdapterProtocol` in `src/pacdesigner/inspector/polygon_detail_widget.py` and `polygon_adapters.py`.
- Movement Sections: `MovementInspectorRegistry`, `EllipseMovementSection`, `PatrolMovementSection` in `src/pacdesigner/inspector/movement/`.
