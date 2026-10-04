---
id: REQ-SCENE-EDITOR-PHASE4A-UI
title: "Technical Requirements: Visual Scene Editor (Phase 4A: Main UI Frame, Component Tree & Inspector Layout)"
type: requirement
status: approved
description: Technical requirements specification for the Visual Scene Editor Phase 4A UI Frame, including arcade.gui top toolbar, docked left Scene Component Tree with expandable nodes, docked right Property Inspector displaying selection details, and centered responsive canvas viewport.
tags: [requirement, technical, editor, scene-editor, arcade-gui, ui-layout, component-tree, property-inspector]
prefix: REQ-EDT4A
---

# Technical Requirements: Visual Scene Editor (Phase 4A: Main UI Frame, Component Tree & Inspector Layout)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - Architecture Specification: [docs/product/architecture/subsystems/editor_ui.md](../architecture/subsystems/editor_ui.md)
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md)
  - Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../architecture/subsystems/editor.md)
  - Phase 1 Requirements: [docs/product/requirements/REQ-EDT-scene-editor-phase1.md](./REQ-EDT-scene-editor-phase1.md)
  - Phase 2 Requirements: [docs/product/requirements/REQ-EDT-scene-editor-phase2.md](./REQ-EDT-scene-editor-phase2.md)
  - Phase 3 Requirements: [docs/product/requirements/REQ-EDT-scene-editor-phase3.md](./REQ-EDT-scene-editor-phase3.md)

---

## REQ-EDT4-001: Arcade GUI Top Toolbar & Application Shell
* **Status:** Draft
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  The Visual Scene Editor must feature a top-docked toolbar built using `arcade.gui` (`UIBoxLayout`, `UIFlatButton`, `UIAnchorLayout`) spanning the full window width:
  - Height: 36px.
  - Actions: `Save` (`Ctrl+S`), `Undo` (`Ctrl+Z`), `Redo` (`Ctrl+Y`), `Run Debug` (`F5`), and `Open Scene` (`Ctrl+O`).
  - Overlay toggles or filter triggers for Walkbox, Hotspots, Grid, and Scenery layers.
  - Consistent modern dark styling compatible with the style tokens in `ARC-EDITOR-UI-SUBSYSTEM`.
* **Technical Acceptance Criteria:**
  * [ ] AC-1: Top toolbar renders at the top of the editor window without obstructing interactive canvas areas.
  * [ ] AC-2: Buttons trigger corresponding actions on `EditorContext` and `SceneEditorView` (`save`, `undo`, `redo`, `launch_debug_simulation`, `open_scene_switcher`).
  * [ ] AC-3: Tooltips or descriptive button labels inform the developer of action shortcuts.

---

## REQ-EDT4-002: Left Docked Scene Component Tree (`SceneTreeWidget`) with Collapse Toggle
* **Status:** Draft
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  A left-docked panel built using `arcade.gui` must render a 3-level hierarchical view of the active scene configuration:
  - Width: 260px (with a toggle button to collapse/expand the panel to 0px to maximize canvas space).
  - Level 0: Scene Root (ID, audio).
  - Level 1: Category Branches (Scenery, Navigation/Player, Hotspots).
  - Level 2: Concrete Elements (Hotspots, Scenery Objects, Start Point, Walkbox).
  - Level 3: Action Event Handlers under Hotspots (look, use, talk, items).
  - Expand/collapse states (`►` collapsed, `▼` expanded) per branch node.
  - Clicking a node row sets `context.selection` and synchronizes the Property Inspector and canvas gizmos.
* **Technical Acceptance Criteria:**
  * [ ] AC-1: Tree panel renders on the left edge with 260px width and supports collapsing/expanding via toggle.
  * [ ] AC-2: Expanding and collapsing nodes adjusts child visibility dynamically without altering selection.
  * [ ] AC-3: Selecting a node updates `context.selection`, visually highlights the row, and scrolls into view if needed.

---

## REQ-EDT4-003: Right Docked Property Inspector (`PropertyInspectorPanel`) with Collapse Toggle
* **Status:** Draft
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  A right-docked panel built using `arcade.gui` must present the attributes of the currently selected element in read-only mode:
  - Width: 280px (with a toggle button to collapse/expand the panel to 0px to maximize canvas space).
  - When nothing is selected, displays a placeholder message ("No component selected").
  - When a Hotspot is selected: displays ID, type, walk_to coordinates, action list summaries, polygon vertex count.
  - When Walkbox is selected: displays polygon point count, bounding box dimensions, and list of vertex coordinates.
  - When Start Point / Entrance is selected: displays entrance ID, direction, and target point.
  - When Scenery is selected: displays asset path, z-order, position, and scale.
* **Technical Acceptance Criteria:**
  * [ ] AC-1: Inspector panel docks on the right edge with 280px width, supports collapsing, and updates dynamically upon selection changes.
  * [ ] AC-2: Accurately reflects details from `context.selected_element` without throwing errors when selections change.
  * [ ] AC-3: Cleanly formats coordinate tuples as compact flow sequences `[<x>, <y>]`.

---

## REQ-EDT4-004: Responsive Viewport Canvas Bounding & Bidirectional Selection Sync
* **Status:** Draft
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  The interactive scene canvas (`EditorCamera`, scenery renderer, grid, and gizmos) must occupy the center region dynamically bounded by the active docks:
  - Left bound adjusts when the Left Dock is collapsed or expanded.
  - Right bound adjusts when the Right Dock is collapsed or expanded.
  - Viewport camera and scissor test prevent canvas rendering behind side panels.
  - Canvas clicks on gizmos automatically select the corresponding node in the tree and update the inspector.
  - Clicks within docked UI panels do not trigger canvas panning or gizmo dragging.
* **Technical Acceptance Criteria:**
  * [ ] AC-1: Viewport canvas does not draw behind or overlap the left and right docking panels.
  * [ ] AC-2: Clicks and drags on UI buttons or tree nodes do not trigger canvas panning or gizmo vertex moves.
  * [ ] AC-3: Resizing the window recalculates panel layouts and canvas viewport dimensions accurately.
