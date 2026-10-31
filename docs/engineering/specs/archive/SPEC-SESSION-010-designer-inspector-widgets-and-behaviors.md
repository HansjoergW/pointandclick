---
id: SPEC-SESSION-010
session_id: SPEC-SESSION-010
title: "Scene Designer Inspector Widgets, Asset Pickers, and Drawing Component Lifecycle"
type: specification
status: completed
description: "SpecSession defining the concrete property inspector forms, asset pickers with previews, audio players, entrance editors, unified drawing component views, and drawing lifecycle actions."
created_at: 2026-10-31
conversation_ids:
  - e062eb5b-0b1f-4cc7-8874-115e95c9b93b
tags: [spec_session, designer, inspector, asset_picker, audio_preview, drawings, components, perspective_scaling, entrances, hierarchy]
---

# SPEC-SESSION-010: Scene Designer Inspector Widgets, Asset Pickers, and Drawing Component Lifecycle

## Metadata
- **Session ID:** `SPEC-SESSION-010`
- **Status:** COMPLETED
- **Conversation ID:** `e062eb5b-0b1f-4cc7-8874-115e95c9b93b`
- **Related Tasks:**
  - `TASK-225`: Scene Designer Inspector Widgets, Asset Pickers, and Drawing Component Lifecycle (To be planned)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md)
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md)
- **Source Notes & Directives:**
  - [notes.txt](../../../notes.txt): Spec session definition for detailed tree structure, inspector widgets, asset pickers, and drawing lifecycle.

---

## I. Context & Motivation

While earlier sessions defined the 3-pillar hierarchy layout and basic inspector containers, several critical inspector workflows and editing capabilities remain unaddressed:
1. **Asset Selection & Preview Missing:** Background, foreground, audio, and drawing image fields do not provide scoped file selection dialogs or visual/audio previews.
2. **Missing Inspectors for Key Scene Nodes:**
   - **Environment:** Background and foreground images cannot be selected or swapped; Audio nodes (music, ambience) lack dedicated volume/fade controls and pre-play auditioning.
   - **Player & Navigation:** Player node lacks start point and perspective scaling controls; Entrances lack a dedicated table editor to add, edit, or remove scene transition doors/coordinates.
3. **Inconsistent & Fragmented Drawing Inspector:**
   - Selecting a drawing parent node currently displays only partial hotspot data instead of the full entity configuration.
   - Selecting child nodes (`Visual`, `Movement`, `Hotspot`) exhibits inconsistent behavior.
   - Static drawings lack explicit position/scaling controls (`drawbox` configuration).
   - Adding or removing components (`Movement`, `Hotspot`, `Obstacle`) dynamically on a drawing is not supported.
4. **Drawing Lifecycle in Hierarchy / Toolbar:** There is no UI workflow to instantiate new drawings, select their type, or delete drawings.
5. **Coverage of Scene Schema Fields:** Multiple scene YAML fields (`visible_if`, `ground_offset`, `draw_shadow`, `speed`, `fps`, audio volumes, fades, entrances) are not yet fully covered by interactive inspector widgets.
6. **Extensibility & Component Decoupling:** Adding new components or custom behaviors currently requires modifying central inspector classes. A generic registry with attribute metadata descriptors or sibling UI models is required to render any entity component model cleanly.

---

## II. Aligned Architectural Decisions & Inspector Specifications

### 1. Scoped Asset Pickers with Previews
- **Asset Scope Boundary:** File pickers are strictly restricted to relative paths within the project's `assets/` structure (specifically `assets/backgrounds/`, `assets/audio/`, `assets/objects/`, `assets/sprites/`).
- **Visual Thumbnail Picker:** Dialog displaying asset items with thumbnail previews, image dimensions, and relative file paths.
- **Audio Audition Picker:** Asset selection for `.wav`/`.ogg` audio files with embedded play/stop pre-play preview button.

### 2. Environment Pillar Inspectors
- **Background & Foreground Inspector (`EnvironmentInspector` / `BackgroundInspector`):**
  - Displays relative asset path, image dimensions, and thumbnail preview.
  - "Browse Asset..." button opening the scoped thumbnail picker.
- **Audio Inspector (`AudioInspector`):**
  - Divided into two collapsible sections: **Background Music** (`music`) and **Ambience** (`ambience`).
  - Fields per channel: `file` (with audio picker and play/stop preview), `volume` (0.0–1.0 slider and spinner), `loop` (checkbox), `fade_in_sec` (spinner).

### 3. Player & Navigation Pillar Inspectors
- **Player Inspector (`PlayerInspector`):**
  - `start_point`: Numeric double spinners for $X$ and $Y$ with atomic undo.
  - `initial_action`: Dropdown for initial state (e.g. `wait`, `idle`, `walk`).
  - `perspective_scaling`: Checkbox toggle to enable/disable scene-level player perspective scaling. When enabled, exposes $Y_{\text{near}}$, $\text{scale}_{\text{near}}$, $Y_{\text{far}}$, $\text{scale}_{\text{far}}$.
- **Entrances Inspector (`EntrancesInspector`):**
  - Embedded table displaying all scene entrances: columns for `Entrance ID`, `Position X`, `Position Y`, `Direction` (dropdown: `left`, `right`, `up`, `down`).
  - Action buttons: `Add Entrance`, `Remove Entrance`.
- **Walkbox Inspector (`WalkboxInspector`):**
  - Preserves existing polygon detail table (`Add Point`, `Delete Point`, `Move Up`, `Move Down`, and vertex coordinate spinboxes).

### 4. Scenery Hotspots Inspector (`HotspotInspector`)
- Displays `ID` and `Localized Name Key`.
- `walk_to`: $X, Y$ coordinate spinners with atomic undo and interactive guide handle.
- `Action Handlers`: Verbs (`look`, `use`, `talk`, `walk`) mapping to text keys or `cutscene:<id>`.
- `Polygon Boundary Table`: Multi-vertex table with row reordering and dynamic point insertion/deletion.

### 5. Unified Component-Composed Drawing Inspector (`DrawingInspector`)
- **Single Source of Truth & Unified Display (Unified with Focus Anchor):**
  - Selecting either the drawing parent node (e.g. `old_man`) OR any of its child component nodes (`Visual`, `Movement`, `Hotspot`, `Obstacle`) **always displays the complete unified Drawing Inspector** for that drawing entity.
  - When clicking the **parent node**: Displays all active component sections with full contextual visibility.
  - When clicking a **child subnode** (e.g. `Movement`): Keeps the complete entity inspector open, ensures the corresponding component card is expanded, smoothly scrolls it to the top of the viewport, and applies an active focus accent styling (preventing form reloads and zero context loss).
- **Pluggable & Extensible Architecture (Registry & Attribute Metadata):**
  - Uses an `EntityInspectorSectionRegistry` instead of hardcoded widget assembly.
  - Custom or external components register their inspector section factories dynamically.
  - **Attribute Metadata & Sibling UI Models:**
    - To keep core data models game-agnostic and free of GUI dependencies, UI hints (`InspectorAttributeType`: e.g. `asset_picker(scope='audio')`, `color_picker`, `slider(min=0, max=1)`, `coordinate_xy`) are defined either via Pydantic `Field(json_schema_extra={...})` or via a dedicated sibling metadata descriptor class (`<Model>UIInspectorMeta`).
    - An automatic fallback section renderer interprets these metadata hints to generate appropriate Qt input controls without requiring custom widget code for every third-party component.
- **Card-Based Section Layout:**
  1. **Entity Header:** `ID` (editable with validation), `Type` (`static_img_object` vs `animated_sprite`), `visible_if` flag expression.
  2. **Visual Component Section:**
     - Asset path with scoped asset picker and thumbnail.
     - For `static_img_object`: `drawbox` double spinners ($X_1, Y_1, X_2, Y_2$) with auto-aspect calculation and canvas gizmo sync.
     - For `animated_sprite`: `scale` factor, `speed`, `fps`, `ground_offset` (Z-sorting depth pivot), `draw_shadow` boolean toggle.
     - Optional entity-level `perspective_scaling` override toggle and parameters.
  3. **Movement Component Section:**
     - Header toggle or `Add Movement` / `Remove Movement` button.
     - Movement strategy selector: `Stationary`, `Patrol`, `Ellipse` (extensible via `MovementInspectorRegistry`).
     - Subforms:
       - `Stationary`: position ($X, Y$), action (`loop`, `idle`), `fps`.
       - `Patrol`: waypoints table, traversal mode (`pingpong`, `loop`, `once`).
       - `Ellipse`: center ($X, Y$), radii ($X, Y$), render $Y$-offset, drift limits.
  4. **Hotspot Component Section:**
     - `Add Hotspot` / `Remove Hotspot` button.
     - Hotspot attributes: localized `name` key, `visible_if` condition, verb action dictionary (`look`, `use`, `talk`, `walk`).
     - *Note on Bounds:* Drawings do not require polygon tables; the visual sprite bounds / drawbox define interaction bounds.
  5. **Obstacle Component Section:**
     - `blocks_movement` boolean toggle.
     - `obstacle_depth_y` and optional `obstacle_width` spinboxes.
  6. **Dynamic / External Component Sections:**
     - Any external component attached to the entity is mounted as a card using registered factories or the metadata-driven generic section.

### 6. Drawing Lifecycle (Creation & Deletion)
- **Adding Drawings:** Context menu on the `Drawings` root node in the SceneTree and toolbar action ("Add Drawing...").
  - Prompts a creation dialog with fields: `ID`, `Type` (`static_img_object` or `animated_sprite`), and initial asset selection.
- **Deleting Drawings:** Context menu item ("Delete Drawing") and keyboard shortcut (`Delete`) on any drawing node, dispatched through `DeleteDrawingCommand` on the undo stack.
