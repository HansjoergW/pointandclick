---
id: UG-DSN-INSPECTOR
title: Property Inspectors & Asset Pickers
type: userguide
status: active
description: Complete guide to Scene Designer context-sensitive property inspectors, polygon detail tables, component-composed drawing cards, movement registries, scoped asset pickers, and audio emitter inspectors.
tags: [userguide, designer, inspector, asset-pickers, properties]
---

# Property Inspectors & Asset Pickers

The **Property Inspector** dock (`InspectorPanel`) dynamically mounts the matching property form whenever you select an item in the Scene Hierarchy (`F-DSN-INSPECTOR-001`). When no editable item is selected, it displays an informative placeholder. External model changes — such as canvas drags or undo/redo — refresh active inspector fields in place without stealing keyboard focus.

---

## 1. Walkbox & Hotspot Inspectors

### Walkbox Inspector (`F-DSN-INSPECTOR-002`)
- Displays total vertex count and embeds the reusable polygon detail table bound to `WalkboxPolygonAdapter`.
- Editing any `(X, Y)` integer spinbox commits an atomic `QUndoCommand` and updates `EditorPane` and `GuidePane` live.

### Hotspot Inspector (`F-DSN-INSPECTOR-003`)
- Embeds the shared `HotspotPropertiesWidget` above the polygon boundary vertex table to edit:
  - **Metadata (`UpdateHotspotPropertyCommand`):** `Name` (`name`), `Name Key` (`name_key`), optional checkable `Walk To` (`walk_to` toggle + integer X/Y spinboxes; unchecking clears `walk_to` to `None`), `Enabled` (`enabled` checkbox, default `True`), and `Visible If` (`visible_if` Ink condition; empty input normalizes to `None`).
  - **Actions CRUD (`AddHotspotActionCommand`, `UpdateHotspotActionCommand`, `RemoveHotspotActionCommand`):** Displays all `(verb, payload)` rows with in-place payload editing, per-row `-` removal, and an `+ Add` row with an editable verb selector pre-populated with unused standard verbs (`look`, `use`, `talk`, `walk`) and discovered `use_item_<id>` inventory keys.
  - **Payload Autocomplete:** Each action payload input attaches a case-insensitive `QCompleter` suggesting `cutscene:<id>`, `change_scene:<scene_id>`, `audio:<relative_path>`, `ink:<knot>`, and canonical prefixes (`ink:`, `cutscene:`, `change_scene:`, `audio:`).

### Reusable Polygon Detail Table (`F-DSN-INSPECTOR-006`, `F-DSN-INSPECTOR-011`)
Shared across `Walkbox`, `Hotspot`, and patrol waypoint lists:
- Displays indexed rows with integer `QSpinBox` editors for `(X, Y)` virtual-pixel `PixelPoint` coordinates (`DR-007`).
- In-place refreshes preserve active spinbox instances whenever the vertex count is unchanged.
- Action buttons add points, delete points (enforcing minimum vertex count), and reorder vertices.
- **Bidirectional selection sync (`F-DSN-INSPECTOR-011`):** Clicking a vertex or handle on `EditorPane` automatically highlights and scrolls the matching row into view in `CoordinateListWidget`.

---

## 2. Unified Component-Composed Drawing Inspector

Selecting a drawing parent node or any of its component child nodes in the Hierarchy opens the unified card-based `DrawingInspector` (`F-DSN-INSPECTOR-004`). Selecting a specific child node (such as `Movement`, `Hotspot`, `Perspective Scaling`, or `Audio`) automatically scrolls and focuses that component card.

- **Visual & Geometry Card:** Displays drawing ID, type discriminator, scoped asset path, optional `Object ID` (when referencing an `Object-Sheet Manifest`), load-time **Mirror** toggles (`Flip Horizontal` / `flip_x` and `Flip Vertical` / `flip_y` for `static_img_object` and `moving_image` drawings, committed via atomic `QUndoCommand` with 1:1 `GamePane` parity), a **`Render drop shadow`** (`draw_shadow`) checkbox for `animated_sprite` and `moving_image` drawings, **`Anchor Offset Y`** (`anchor_offset_y`, vertical padding compensation to ground contact) and **`Elevation`** (`elevation`, hover height above the ground plane) spinboxes using two-tier spinner dispatch and atomic undo/redo, and the unified **Transform & Size** widget (`Position X/Y` for `static_img_object`, exact integer `Width (px)` / `Height (px)` primary controls, synchronized convenience `Scale X` / `Scale Y` spinboxes computed against native asset/region/frame dimensions, `Lock Aspect Ratio` toggle, and `Reset 1:1 Native` button clearing `width`/`height` to `None`, all committed via atomic `UpdateDrawingPositionCommand` / `UpdateDrawingSizeCommand`). For `animated_sprite` drawings (`F-DSN-INSPECTOR-004`), `draw_shadow`, `anchor_offset_y`, and `elevation` display effective inherited values from the assigned `Sprite-Sheet Manifest` `defaults:` block with an `(Inherited)` indicator when unset (`None`) in the scene, switch to `(Override)` with a Reset (`↺`) button when overridden, restore `None` atomically on Reset, and omit inherited (`None`) fields when saving `scene.yaml`. Switching between standalone images and `Object-Sheet Manifest` items commits `(image, object_id)` atomically in a single undo step.
- **Dynamic Component Lifecycle (`+ Add Component` / Remove):** Attach or detach `Movement`, `Hotspot`, `Obstacle`, `Perspective Scaling`, and `Audio` components atomically with undo/redo.
- **Collision / Obstacle Controls:** Toggle `blocks_movement` and configure vertical obstacle depth (`Depth (Y)`) and optional explicit obstacle width (`Width (X)`). Both spinboxes use two-tier spinner dispatch (`valueChanged` live-previews the hatched obstacle footprint on the canvas without pushing intermediate commands; `editingFinished` commits a single atomic `UpdateDrawingObstacleCommand` with undo/redo), and toggling `blocks_movement` commits atomically via the same command.
- **Embedded Drawing Hotspot:** Composes the same shared `HotspotPropertiesWidget` (`name`, `name_key`, optional checkable `walk_to`, `enabled`, `visible_if`, full `Actions` CRUD with `+ Add`/`-` controls and `QCompleter` payload autocomplete, all backed by atomic `QUndoStack` undo/redo) directly on the drawing without requiring a separate polygon boundary.
- **Drawing Perspective Scaling (`F-DSN-INSPECTOR-011`):** 3-mode selector (`Inherit (Scene Default)`, `Custom Override`, `Disabled`) configuring entity-level `y_near`, `scale_near`, `y_far`, and `scale_far` with two-tier spinner commits and atomic undo/redo. In `Inherit` mode, displays active scene global values read-only; when overriding or disabling a configured scene global perspective scaling, displays a non-blocking informational notice.
- **Drawing Audio Emitter (`F-DSN-INSPECTOR-013`):** Collapsible `DrawingAudioSection` bound to `scene.audio.emitters` where `target_entity_id == drawing.id`. Edits `id`, `file` (via `AudioPreviewPicker` scoped to `assets/audio/`), `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, and `enable_panning` using two-tier spinner commits and atomic undo/redo.

### Extensible Movement & Component Registries (`F-DSN-INSPECTOR-005`, `F-DSN-INSPECTOR-010`)
- **`MovementInspectorRegistry` (`F-DSN-INSPECTOR-005`):** Dynamically registers movement forms by discriminator string without coupling core engine models to Qt:
  - **Patrol Movement:** Waypoint coordinate table and traversal mode selector.
  - **Ellipse Movement:** Center coordinates, horizontal/vertical radii (`radius_x`, `radius_y`), and **`Elevation Drift ±`** (`elevation_drift`, oscillating around the drawing's `elevation`).
- **Component Section Registry & Metadata Pipeline (`F-DSN-INSPECTOR-010`):** Mounts registered component cards in priority order, honors UI metadata hints (asset pickers, range sliders), and falls back to schema-driven controls automatically for unregistered or custom component models.

---

## 3. Environment, Parallax, Audio & Player Inspectors

- **World Bounds, Global Perspective Scaling & Parallax Layers (`F-DSN-INSPECTOR-012`):**
  - Selecting the **Environment** node mounts the dedicated Scene Environment Inspector with:
    - **Use Custom World Bounds** toggle and **World Width** / **World Height** spinboxes (defaulting to the project's configured virtual viewport from `game_config.json`, fallback `1280x720`). Toggling or editing immediately updates canvas parallax scrollbars, `GamePane` clipping, and layer sizing with atomic undo/redo.
    - **Scene Global Perspective Scaling** checkable card (`y_near`, `scale_near`, `y_far`, `scale_far`) bound to `scene.scenery.perspective_scaling` with two-tier spinner commits and atomic undo/redo. Immediately refreshes `GamePane` entity scales and `GuidePane` dashed horizon reference lines.
  - Selecting a layer under **Environment → Layers** opens the Layer Inspector for `image`, `z_index`, `scroll_factor_x`, `scroll_factor_y`, `offset_x`, `offset_y`, `scale_x` / `scale_y` (with a non-persisted **Keep Aspect Ratio** lock preserving the active ratio in a single atomic undo step), `repeat_x`, and `repeat_y`.
- **Background, Foreground & Scene Audio (`F-DSN-INSPECTOR-008`):**
  - Background and Foreground inspectors display image dimensions and let you swap art via the scoped image picker.
  - Scene Audio inspector configures independent background music and ambience channels (track, volume, loop, fade-in).
- **Static Positional Audio Emitter Inspector (`F-DSN-INSPECTOR-014`):**
  - Selecting a static `<emitter_id>` under **Environment → Audio** mounts a dedicated form exposing integer `(x, y)` position spinners alongside `id`, `file` (`AudioPreviewPicker`), `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, `enable_panning`, and a **Remove** button (atomic undo/redo).
  - Enforces unique non-empty emitter IDs across `scene.audio.emitters` (preserving tree selection and `GuidePane` visibility on valid rename) and clamps `min_distance >= 0` and `max_distance >= max(1, min_distance)`.
- **Player & Scene Entrances (`F-DSN-INSPECTOR-009`):**
  - **Player Inspector:** Edits `start_point` coordinates, `initial_action`, `initial_cutscene`, **`Render drop shadow`** (`player.draw_shadow`), **`Anchor Offset Y`** (`player.anchor_offset_y`), and **`Elevation`** (`player.elevation`) with two-tier spinner dispatch and atomic `UpdatePlayerPropertyCommand` undo/redo (`F-DSN-INSPECTOR-009`). When unset (`None`) in `scene.player`, all three controls display effective inherited values from the player `Sprite-Sheet Manifest` `defaults:` block with an `(Inherited)` hint; editing creates an explicit `(Override)` with a Reset (`↺`) button that restores `None` atomically, and `SceneIO.save_scene` omits inherited (`None`) fields from `scene.yaml`. Also provides 3-mode `Perspective Scaling` (`Inherit (Scene Default)`, `Custom Override`, `Disabled` with inherited scene readout and override/disabled informational notices).
  - **Entrances Table Inspector:** Lists all Scene entrances with add, modify, and delete controls (atomic undo).
  - **Individual Entrance Inspector:** Selecting a specific `<entrance_id>` child node mounts a focused form displaying the read-only entrance ID (`QLabel`) and editable `x`, `y`, and facing direction fields.

---

## 4. Scoped Asset Pickers & Previews (`F-DSN-INSPECTOR-007`)

All asset pickers restrict browsing strictly to canonical project subdirectories so Scene files never store stray external paths:

| Picker | Scoped Directory | Built-In Preview Features |
| :--- | :--- | :--- |
| **Image / Object-Sheet Picker** | `assets/objects/` (drawings) & `assets/backgrounds/` (environment) | Thumbnail previews, search bar (filename, `object_id`, `sheet_id`), inline expansion of `Object-Sheet Manifest`s (`*.yaml`/`*.yml`) into cropped object tiles with `(width x height)` metadata, automatic suppression of backing sheet PNGs, and `(asset_path, object_id)` pre-selection. |
| **Sprite Manifest Picker** | `assets/sprites/` (strictly `*.yaml` `Sprite-Sheet Manifest`s) | First-frame list thumbnails, interactive animation preview pane with clip dropdown, `QTimer`-driven loop playback, play/pause toggle, frame/FPS metadata (default clip priority: `loop` → `*south` → first available), plus a **`Create Sprite`** button that opens [LPC Sprite Creator](./lpc-sprite-creator.md) and auto-assigns the exported `<id>.yaml`. |
| **Audio Preview Picker** | `assets/audio/` | Built-in pre-play auditioning controls to listen to music, ambience, or emitter clips before assignment. |

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-INSPECTOR-001` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Context-sensitive inspector container, empty placeholder, and focus-safe in-place refresh |
| `F-DSN-INSPECTOR-002` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | `Walkbox` polygon inspector and undo-backed vertex editing |
| `F-DSN-INSPECTOR-003` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | `Hotspot` property, localized name, `walk_to`, and polygon boundary inspector |
| `F-DSN-INSPECTOR-004` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Unified component-composed `DrawingInspector` with auto-scroll and dynamic component lifecycle |
| `F-DSN-INSPECTOR-005` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Extensible `MovementInspectorRegistry` (patrol and ellipse sections) |
| `F-DSN-INSPECTOR-006` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Reusable polygon detail table (`QSpinBox` integer coordinates, add/delete/reorder) |
| `F-DSN-INSPECTOR-007` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Scoped image, animated sprite manifest (`Create Sprite`), and audio auditioning pickers |
| `F-DSN-INSPECTOR-008` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Scene environment background, foreground, and music/ambience audio inspectors |
| `F-DSN-INSPECTOR-009` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Player start, Scene perspective scaling, Entrances table, and individual Entrance inspectors |
| `F-DSN-INSPECTOR-010` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Extensible component section registry, UI metadata hints, and schema-driven fallback |
| `F-DSN-INSPECTOR-011` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Drawing `Perspective Scaling` card and bidirectional canvas-to-table vertex selection sync |
| `F-DSN-INSPECTOR-012` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | `world_bounds` and parallax layer (`scenery.layers`) inspectors |
| `F-DSN-INSPECTOR-013` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Collapsible `DrawingAudioSection` component card for entity-attached audio emitters |
| `F-DSN-INSPECTOR-014` | [DSN-INSPECTOR](../../product/specs/dsn/DSN-INSPECTOR.md) | Dedicated static positional audio emitter inspector with ID/distance validation |
