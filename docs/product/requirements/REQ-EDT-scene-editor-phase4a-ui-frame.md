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
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  The Visual Scene Editor must feature a top-docked toolbar built using `arcade.gui` (`UIBoxLayout`, `UIFlatButton`, `UIAnchorLayout`) spanning the full window width:
  - Height: 36px.
  - Actions grouped into functional sections (File/History, Session/Run, Overlays) separated by vertical dividers.
  - Action labels display keyboard shortcut cues: `Save (Ctrl+S)`, `Undo (Ctrl+Z)`, `Redo (Ctrl+Y)`, `Debug (F5)`, and `Open (Ctrl+O)`.
  - Overlay toggles for Walkbox, Hotspots, Grid, and Scenery layers.
  - Consistent modern dark styling compatible with the style tokens in `ARC-EDITOR-UI-SUBSYSTEM`.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Top toolbar renders at the top of the editor window without obstructing interactive canvas areas.
  * [x] AC-2: Buttons display action shortcut cues and trigger corresponding actions on `EditorContext` and `SceneEditorView` (`save`, `undo`, `redo`, `launch_debug_simulation`, `open_scene_switcher`).
  * [x] AC-3: Buttons are visually grouped with dividers separating File, Playback, and Overlay toggles.

---

## REQ-EDT4-002: Left Docked Scene Component Tree (`SceneTreeWidget`) with Collapse Toggle
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  A left-docked panel built using `arcade.gui` must render a 3-level hierarchical view of the active scene configuration:
  - Width: 260px (with a toggle button to collapse/expand the panel to 0px to maximize canvas space).
  - Level 0: Scene Root (ID, audio).
  - Level 1: Category Branches (Scenery, Navigation/Player, Hotspots).
  - Level 2: Concrete Elements (Hotspots, Scenery Objects, Start Point, Walkbox).
  - Level 3: Action Event Handlers under Hotspots (look, use, talk, items).
  - Visual affordances: distinct category icons (`🏠`, `🖼️`, `🚶`, `📦`, `⚡`), 16px level indentation, and row hover feedback.
  - Expand/collapse states (`►` collapsed, `▼` expanded) per branch node.
  - Clicking a node row sets `context.selection` and synchronizes the Property Inspector and canvas gizmos.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Tree panel renders on the left edge with 260px width, row hover feedback, and supports collapsing/expanding via toggle.
  * [x] AC-2: Expanding and collapsing nodes adjusts child visibility dynamically without altering selection.
  * [x] AC-3: Selecting a node updates `context.selection`, visually highlights the row, and scrolls into view if needed.

---

## REQ-EDT4-003: Right Docked Property Inspector (`PropertyInspectorPanel`) with Collapse Toggle
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  A right-docked panel built using `arcade.gui` must present the attributes of the currently selected element in read-only mode organized into distinct visual Cards:
  - Width: 280px (with a toggle button to collapse/expand the panel to 0px to maximize canvas space).
  - Empty state displays a formatted card with guide text: `No component selected. Click an object in the Scene Tree or canvas.`
  - When an element is selected, attributes are grouped into cards (Identification, Geometry/Vertices, Action Handlers, Asset Info) with subtle borders.
  - All coordinate tuples are rendered as compact flow sequences `[<x>, <y>]`.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Inspector panel docks on the right edge with 280px width, supports collapsing, and updates dynamically upon selection changes.
  * [x] AC-2: Displays a formatted empty-state card when selection is empty.
  * [x] AC-3: Groups properties into visual cards for Hotspot, Walkbox, Entrance, and Scenery selections without throwing errors.

---

## REQ-EDT4-004: Responsive Viewport Canvas Scissor Clipping & Bidirectional Selection Sync
* **Status:** Implemented
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `ARC-EDITOR-UI-SUBSYSTEM`
* **Technical Description:**
  The interactive scene canvas (`EditorCamera`, scenery renderer, grid, and gizmos) must occupy the center region dynamically bounded by the active docks:
  - Center canvas uses an explicit OpenGL scissor box matching the active viewport rect ($[x_{\text{left}}, y_{\text{bottom}}, \text{width}, \text{height}]$) to prevent background artwork or gizmo handles from bleeding behind side docks.
  - Left bound adjusts when the Left Dock is collapsed or expanded.
  - Right bound adjusts when the Right Dock is collapsed or expanded.
  - Canvas clicks on gizmos automatically select the corresponding node in the tree and update the inspector.
  - Clicks within docked UI panels do not trigger canvas panning or gizmo dragging.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Central canvas renders with scissor clipping, preventing draw bleed behind the left and right docking panels.
  * [x] AC-2: Clicks and drags on UI buttons or tree nodes do not trigger canvas panning or gizmo vertex moves.
  * [x] AC-3: Resizing the window recalculates panel layouts and canvas viewport dimensions accurately.
