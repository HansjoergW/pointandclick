---
id: PRD-EDT
title: "PRD: Standalone Visual Scene Editor"
type: prd
status: approved
description: "Business and product requirements for the standalone PySide6-based Point & Click Visual Scene Editor"
tags: [prd, product, scene-editor, authoring-tool, pyside6, qgraphicsview, walkbox, hotspot]
prefix: PRD-EDT
---

# PRD: Standalone Visual Scene Editor

## Overview & Vision
The Visual Scene Editor provides game authors with an interactive desktop tool to create, configure, inspect, and fine-tune Point & Click Adventure scenes (`room_*.yaml` / `*.json`).

Following [ADR-009](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md), the editor is developed as a standalone desktop application based on **PySide6** and **`QGraphicsView`**. It replaces the legacy in-game Arcade GUI editor (`src/pacframework/editor/`), which will be completely removed once this tool reaches MVP feature parity.

---

## Phased Delivery Roadmap

```mermaid
graph TD
    P1["Phase 1 (MVP): Core Desktop Shell & Direct Visual Canvas Editing"]
    P2["Phase 2: Subprocess Game Preview & Simulation Context Launcher"]
    P3["Phase 3: In-Canvas Live Entity Animation, Trajectory Preview & Z-Order Parity"]
    P4["Phase 4: Scene Creation, Component Mutation & Dynamic Registries"]
    P5["Phase 5: Legacy Deprecation & Full Removal of pacframework.editor"]
    P6["Phase 6: LPC Sprite Creator Integration & Asset Browser"]

    P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

- **Phase 1 (MVP - Fast Value):**
  - Launchable PySide6 application shell in dedicated top-level package (`src/pacdesigner/`).
  - Three-panel layout: Scene Hierarchy Tree (`QTreeView`), Interactive 2D Canvas (`QGraphicsView`), and Property Inspector.
  - Project root management (`Open Project`, default scan of `<project_root>/assets/`) with toolbar scene selector dropdown.
  - 1:1 Coordinate alignment with engine (Y-axis inversion mapping between Arcade bottom-left and Qt top-left space).
  - Canvas navigation with right-click/middle-click panning, cursor-centered zooming, and Zoom to Fit (aspect-ratio preserved).
  - Load existing scene YAML/JSON.
  - Interactive mouse editing of existing **Walkboxes** (dragging polygon vertex nodes, moving points) and **Hotspots** (dragging bounding rectangles/polygons).
  - Synchronized selection between Tree, Canvas, and Inspector.
  - Save scene back to YAML preserving canonical coordinate flow format (`[<x>, <y>]`).
- **Phase 2 (Subprocess Game Preview):**
  - 1-Click Game Preview (`F5` / Play button) launching the actual game in a child process with temporary scene overrides.
  - State injection setup (initial Ink flags, inventory items).
- **Phase 3 (In-Canvas Live Animation, Trajectory Preview & Z-Order Parity):**
  - Live in-editor preview of character and animated scenery movement directly in the 2D canvas without launching a separate process or switching modes.
  - Entity-isolated playback (e.g. previewing a bat's elliptical flight path or a patrol walk sequence in a loop).
  - Trajectory and path visualization (rendering movement curves, ellipse guides, or waypoint paths as vector gizmos).
  - Shared domain z-sorting calculation ensuring 1:1 depth parity between `pacframework` rendering and `pacdesigner` canvas `zValue`.
- **Phase 4 (Creation & Mutation):**
  - Add/delete new Hotspots, Walkboxes, Entrances, Waypoints, and Scenery objects.
  - Dynamic registry component inspection.
  - Multi-level Undo/Redo stack.
- **Phase 5 (Legacy Deprecation & Cleanup):**
  - Verify complete feature parity against legacy editor.
  - Remove `src/pacframework/editor/` entirely from the framework core.
  - Update CLI (`pac editor scene`) to point directly to `pacdesigner`.
- **Phase 6 (Sprite Creator & Advanced Tooling):**
  - LPC character layer assembly and animation preview inside `pacdesigner.sprite_creator`.
  - Grid snap, audio emitter radius gizmos, and asset browser.

---

## Target Package Architecture (`src/pacdesigner/`)

The authoring suite lives in a new top-level package **`pacdesigner`**, completely decoupled from `pacframework`'s runtime display loop:

```
src/pacdesigner/
├── __init__.py
├── main.py                     # Application entry point (QApplication setup, theme, CLI args)
├── app/                        # Main Window & Application Shell
│   ├── __init__.py
│   ├── main_window.py          # QMainWindow hosting Tree, Canvas, Inspector, Menus
│   ├── actions.py              # Global actions (Save, Undo, Redo, Run Preview F5)
│   └── layout_manager.py       # Docking & layout state persistence (QDockWidget / QSplitter)
├── canvas/                     # 2D Visual Scene Viewport (QGraphicsView & Scene Graph)
│   ├── __init__.py
│   ├── scene_canvas_view.py    # Custom QGraphicsView (pan, zoom, coordinate mapping)
│   ├── scene_graphics_scene.py # QGraphicsScene managing layers, backgrounds & items
│   ├── items/                  # Visual QGraphicsItem representations
│   │   ├── __init__.py
│   │   ├── walkbox_item.py     # Interactive Walkbox polygon & vertex draggable handles
│   │   ├── hotspot_item.py     # Hotspot bounding polygon / rectangle item
│   │   ├── entrance_item.py    # Entrance marker with direction arrow
│   │   └── waypoint_item.py    # Waypoint node & path connector
│   └── overlays/               # Visual grid, guide lines & visibility toggles
│       ├── __init__.py
│       └── grid_overlay.py
├── hierarchy/                  # Scene Component Tree (QTreeView & Models)
│   ├── __init__.py
│   ├── scene_tree_view.py      # QTreeView with filtering & context menus
│   └── scene_tree_model.py     # QAbstractItemModel mapping scene entities
├── inspector/                  # Dynamic Property Inspector (Right Panel)
│   ├── __init__.py
│   ├── inspector_panel.py      # Main container hosting dynamic forms based on selection
│   ├── walkbox_inspector.py    # Dedicated editor for walkbox vertices & properties
│   ├── hotspot_inspector.py    # Dedicated editor for hotspot actions, target, cursor
│   └── widgets/                # Reusable form widgets (coordinate spinner, color picker, etc.)
├── state/                      # In-Memory Document State, IO & History
│   ├── __init__.py
│   ├── document_context.py     # Active Scene document, dirty flags, selection model
│   ├── scene_io.py             # Load/Save YAML/JSON using pacframework Pydantic schemas
│   └── undo_stack.py           # QUndoStack and QUndoCommand wrappers
└── preview/                    # In-Engine Game Simulation Launcher
    ├── __init__.py
    └── subprocess_runner.py    # Spawns game preview child process (F5) with state injection
```

### Architectural Dependency Rules:
1. **One-Way Dependency:** `pacdesigner` may import canonical data models, schemas, and serialization utilities from `pacframework.core.scene.models`.
2. **No Reverse Imports:** `pacframework` must NEVER import anything from `pacdesigner`.
3. **Legacy Isolation:** `pacdesigner` is completely independent of `src/pacframework/editor/`, allowing safe side-by-side execution until Phase 4 removal.

---

## PRD Entries

## PRD-EDT-001: Standalone Three-Panel Desktop Application Shell
* **Status:** Implemented
* **Business Goal:** Provide a desktop authoring interface that displays the entire scene state in a standard, dockable, three-panel layout (Hierarchy Tree, 2D Viewport Canvas, and Property Inspector) with file load/save capabilities.
* **Acceptance Criteria:**
  * [x] The editor launches as a standalone PySide6 desktop application via CLI or script.
  * [x] The layout contains a Menu/Toolbar at the top, a Scene Hierarchy Tree on the left, an interactive 2D Canvas in the center, and a Property Inspector on the right.
  * [x] The author can open any valid scene YAML/JSON file from the file system.
  * [x] The author can save modifications back to disk, strictly preserving schema validity and flow sequence coordinate formatting (`[<x>, <y>]`).

## PRD-EDT-002: Interactive 2D Scene Canvas for Walkboxes and Hotspots
* **Status:** Implemented
* **Business Goal:** Allow authors to visually inspect and manipulate scene spatial geometry directly in a 2D canvas with mouse drag-and-drop instead of manually editing raw numeric coordinates.
* **Acceptance Criteria:**
  * [x] The canvas renders the scene background image and parallax layers in correct Z-order.
  * [x] The canvas renders the active Walkbox polygon with distinct vertex nodes and boundary lines.
  * [x] Authors can click and drag individual Walkbox vertices using the mouse to reshape the walkable area in real time.
  * [x] The canvas renders all Hotspots as labeled outlines (polygons or bounding rectangles).
  * [x] Authors can select and drag Hotspot boundaries or reposition them on the canvas.
  * [x] Canvas supports smooth panning and zooming with mouse wheel / middle click.

## PRD-EDT-003: Bi-Directional Synchronized Selection & Property Inspector
* **Status:** Implemented
* **Business Goal:** Ensure immediate visual feedback and editing ergonomics by tightly synchronizing selection across the Hierarchy Tree, Canvas, and Property Inspector.
* **Acceptance Criteria:**
  * [x] Selecting an entity (Walkbox, Hotspot, Scenery) in the Scene Tree immediately highlights it on the Canvas and displays its attributes in the Property Inspector.
  * [x] Clicking an entity on the Canvas immediately highlights the corresponding node in the Scene Tree and updates the Property Inspector.
  * [x] Modifying coordinate values or names in the Property Inspector instantly updates the visual representation on the Canvas.
  * [x] Moving vertices on the Canvas instantly updates the numeric values in the Property Inspector.

## PRD-EDT-004: Independent Package Isolation and Legacy Deprecation Path
* **Status:** Implemented
* **Business Goal:** Build the new editor in an isolated authoring package (`src/pacdesigner/`) so it can be developed and validated in parallel with zero impact on runtime engine stability, followed by the complete removal of the legacy Arcade GUI editor package (`src/pacframework/editor/`).
* **Acceptance Criteria:**
  * [x] The new editor code resides outside `src/pacframework/` in `src/pacdesigner/`.
  * [x] PySide6 dependencies are isolated to a tooling dependency group in `pyproject.toml` and do not leak into engine runtime distributions.
  * [x] Existing serialization and geometric conversion utilities are cleanly reused.
  * [x] A defined milestone triggers the complete deletion of `src/pacframework/editor/` once the PySide6 MVP achieves parity for scene editing.

## PRD-EDT-005: In-Canvas Live Entity Animation, Trajectory Preview & Z-Order Parity
* **Status:** Draft
* **Business Goal:** Enable scene designers to preview and calibrate character movements, path trajectories, and sprite animation sequences directly in the 2D canvas without switching to a full game preview, while guaranteeing mathematical depth (Z-order) sorting parity with the engine.
* **Acceptance Criteria:**
  * [ ] **Direct Canvas Animation Playback:** The editor provides a transport control toolbar / button (Play, Pause, Scrub Timeline) allowing single-entity or scene-wide live animation loops directly in `QGraphicsScene` via a lightweight timer (`QTimer`), updating spritesheet frame coordinates and positions in real time.
  * [ ] **Isolated Entity Preview:** Authors can toggle live playback for an individual selected entity (e.g. an elliptical-flying bat or patrolling NPC) while the rest of the canvas remains completely static and editable.
  * [ ] **Trajectory & Path Vector Gizmos:** Path curves, elliptical flight bounding boxes, drift radii, and waypoint connector lines are rendered as interactive vector gizmos on the canvas, updating dynamically when parameters in the Inspector are adjusted.
  * [ ] **Shared Domain Z-Sorting Logic:** Canvas items set their `zValue` using the exact mathematical ground-pivot depth calculation (`get_ground_pivot()` / `ground_offset` / `z_index`) shared with `pacframework.core.scene`, eliminating any discrepancy between editor layering and runtime engine rendering.
  * [ ] **Automated Parity Verification:** A dedicated test suite validates that layering order for dynamic entities on the editor canvas matches the rendering order in `pacframework.presentation.ui.scene_section` for identical scene definitions.

## PRD-EDT-006: Subprocess Scene Preview Runner & Process Lifecycle
* **Status:** Implemented
* **Business Goal:** Enable game designers to execute the currently selected scene in an isolated, fail-safe engine subprocess with 1-click ergonomics, ensuring that engine errors or crashes do not impact the editor or cause data loss.
* **Acceptance Criteria:**
  * [x] **1-Click Launch & Hotkey:** The editor provides a "Run Preview" action in the toolbar and menu (bound to `F5`) that starts the currently active scene in an Arcade game engine process.
  * [x] **Process Isolation & Safety:** The engine runs as an independent child process (`QProcess`). Uncaught game exceptions, script failures, or asset loading errors never crash or freeze the editor.
  * [x] **Exit Hotspot Suppression / Boundary Override:** In preview mode, hotspots triggering scene transitions (`exit_to` / `change_scene`) can be suppressed or overridden so the player remains inside the previewed scene.
  * [x] **Headless & Chrome Deactivation Options:** Author can launch preview with standard in-game menus deactivated to focus testing purely on scene navigation, camera behavior, and hotspot mechanics.
  * [x] **Clean Termination:** Closing the editor, re-running preview, or pressing a Stop button terminates the running preview child process without orphaned lingering background tasks.

## PRD-EDT-007: Simulation Context & State Injection Dialog
* **Status:** Implemented
* **Business Goal:** Allow designers to calibrate and test complex scene conditions by injecting arbitrary simulation state (inventory items, Ink narrative variables, and player spawn point) into the scene launch configuration without manually playing through the rest of the game.
* **Acceptance Criteria:**
  * [x] **Run Configuration Dialog:** The editor provides a dedicated modal or popover configuration dialog accessible before launching preview (or configured via toolbar dropdown / settings).
  * [x] **Inventory Selection:** Designers can toggle and select items from the project's item database to populate the initial player inventory upon launch.
  * [x] **Narrative State & Variable Overrides:** Designers can define initial Ink state flags (boolean, integer, string story variables such as `gem_taken`, `talked_to_old_man`) to simulate specific story checkpoints.
  * [x] **Spawn Point & Player Facing:** Designers can choose between defined scene entrances or override the player's initial spawn coordinates `[x, y]` and facing direction.
  * [x] **Save State Pipeline Integration:** Simulation context is serialized into a standard `SaveGameDataModel` payload and injected at launch, seamlessly reusing the engine's battle-tested game load mechanisms.

## PRD-EDT-008: Multi-Level Undo/Redo Stack & Command Pattern
* **Status:** In Progress
* **Business Goal:** Provide resilient, multi-level undo/redo capabilities (`Ctrl+Z`, `Ctrl+Y`) for all scene mutations—including vertex manipulation, property changes in inspectors, and entity creation/deletion—guaranteeing discrete command generation per user gesture and synchronized state across canvas, inspector, and file dirty tracking.
* **Acceptance Criteria:**
  * [ ] **Native QUndoStack Integration:** A central `QUndoStack` manages reversible commands for walkbox/hotspot geometry, inspector property edits, and entity additions/removals.
  * [ ] **Discrete Gesture Commit:** Interactive drag-and-drop operations (e.g. moving a walkbox vertex or translating a hotspot) generate exactly one discrete command upon mouse button release, preventing intermediate drag coordinates from flooding the undo stack.
  * [ ] **Canvas and Inspector Bi-Directional Synchrony:** Undoing or redoing any command restores the scene model in `DocumentContext` and triggers granular Qt signals, automatically updating both the canvas geometry/handles and the inspector form fields.
  * [ ] **Dirty State Synchronization:** The document dirty flag automatically aligns with `QUndoStack.isClean()`, setting `cleanIndex` when saving or loading a scene.


