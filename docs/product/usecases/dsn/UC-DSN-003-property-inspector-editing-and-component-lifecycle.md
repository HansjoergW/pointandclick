---
id: UC-DSN-003
title: Property Inspector Editing, Component Lifecycle and Scoped Asset Selection
type: usecase
status: approved
description: "End-to-End Use Case: Configuring scene environment, player navigation, scoped visual/audio asset selection, unified drawing inspector with focus anchors, dynamic component lifecycle, and atomic undo."
subsystem: pacdesigner
category: PROPERTY_INSPECTORS_AND_LIFECYCLE
actor: Game Designer
tags: [pacdesigner, inspector, components, asset_picker, audio, drawing, lifecycle, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py
  test_marker: UC-DSN-003
---

# UC-DSN-003: Property Inspector Editing, Component Lifecycle and Scoped Asset Selection

## Metadata
- **Category:** `PROPERTY_INSPECTORS_AND_LIFECYCLE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped in `docs/product/usecases/dsn/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial Document State:** Active scene document loaded in `DocumentContext` with background, audio config, player start/entrances, and at least one animated drawing (`old_man`) with visual and movement aspects.
- **Inspector Dock Panel:** Visible and synchronized with `SceneTreeView`.
- **Undo Stack:** Empty and clean.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Environment, Asset Swapping & Audio Auditioning

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_tree_node` | `node_id="environment.background"` | `EnvironmentInspector` mounts in the inspector panel. |
| 2 | `browse_scoped_asset` | `scope="backgrounds"`, `asset="assets/backgrounds/street_bg.png"` | `SetBackgroundImageCommand` dispatched; canvas background redraws and undo stack increments. |
| 3 | `select_tree_node` | `node_id="environment.audio"` | `AudioInspector` mounts with scene BGM and ambient audio controls. |
| 4 | `audition_audio_track` | `channel="bgm"` | Audio preview playback triggers cleanly without mutating document dirty state. |

### Scenario B: Player Start, Perspective Scaling & Entrances

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_tree_node` | `node_id="player"` | `PlayerInspector` mounts showing start position and perspective scaling controls. |
| 2 | `edit_player_start` | `x=160`, `y=90`, `perspective_scaling=True` | Player start coordinates and scaling config update atomically on undo stack. |
| 3 | `add_scene_entrance` | `entrance_id="from_alley"`, `x=40`, `y=80` | New entrance row appears in `EntrancesInspector` and scene model. |

### Scenario C: Unified Drawing Inspector, Focus Anchor & Dynamic Component Lifecycle

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_tree_node` | `node_id="drawings.old_man:movement"` | Unified `DrawingInspector` mounts and scrolls to expanded `Movement` card with focus accent. |
| 2 | `adjust_movement_waypoint` | `waypoint_index=0`, `delta_y=10` | `UpdateDrawingPropertyCommand` updates patrol waypoint and `GuidePane` trajectory. |
| 3 | `attach_drawing_component` | `drawing_id="old_man"`, `component="hotspot"` | `AttachEntityComponentCommand` inserts `Hotspot` child node in tree and mounts Hotspot card in inspector. |
| 4 | `trigger_undo` | `shortcut="Ctrl+Z"` | Hotspot component card detaches cleanly and tree child node is removed. |

---

### Scenario D: Drawing Visual, Obstacle, Hotspot, and Perspective Scaling
- **ACTION**: Select a `static_image` or `animated_sprite` drawing, edit its visual geometry (position, drawbox, lock aspect ratio), attach/edit an obstacle footprint, edit its hotspot component, and toggle perspective scaling.
- **STATE**: `DrawingVisualSection`, `DrawingObstacleSection`, `DrawingHotspotSection`, and `DrawingPerspectiveSection` commit typed mutations to the scene model and undo stack.

### Scenario E: Drawing Audio Emitter Lifecycle and Movement Registry
- **ACTION**: Attach an audio emitter to a drawing, edit its clip/volume/loop/spatial properties, focus the `:audio` subnode, detach it (testing two-tier undo), and verify movement inspector registry factories.
- **STATE**: `DrawingAudioSection` supports two-tier undo on detachment, `:audio` subnode selection isolates audio properties, and `default_movement_inspector_registry` maps movement types to inspector sections.

### Scenario F: Scoped Asset, Audio, and SpriteSheet Pickers
- **ACTION**: Inspect `ScopedAssetPicker`, `AudioPreviewPicker`, and `SpriteSheetPicker` widgets on drawing/audio/sprite sections, including the Create Sprite button.
- **STATE**: Pickers populate scoped project assets, trigger audio preview/spritesheet selection, and expose the LPC Sprite Creator launch action.

### Scenario G: Embedded Hotspot Metadata, Actions CRUD, Autocomplete, and Undo/Redo
- **ACTION**: Attach an embedded Hotspot to a drawing, edit `name`, `name_key`, checkable `walk_to`, `enabled`, and `visible_if`, add/edit/remove verb actions (`look`, `use`, `use_item_<id>`) with `QCompleter` payload suggestions, save YAML, and trigger `Ctrl+Z` / `Ctrl+Y`.
- **STATE**: `EmbeddedHotspotSection` (via `HotspotPropertiesWidget`) persists all authored fields cleanly (omitting `None` fields) and reverses every metadata and action mutation atomically (`F-DSN-INSPECTOR-003-C-004..006`, `F-DSN-INSPECTOR-004-C-008`, `F-DSN-COMMAND-UNDO-002-C-003..004`).

## 3. Boundary & Error Scenarios
- Switching rapidly between tree subnodes does not leak or trigger deleted Qt child widget callbacks.
- Undoing component attachment restores both tree taxonomy and inspector card layout atomically.
- Toggling `Render drop shadow` in `DrawingInspector` defaults to `False` and supports atomic undo/redo (`F-DSN-INSPECTOR-004-C-011`).
