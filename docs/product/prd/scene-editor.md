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
- **Phase 3 (In-Canvas Live Entity Animation, Trajectory Preview & Z-Order Parity):**
  - **Phase 3.1: Static & Stationary Drawables (Rendering, Z-Pivot & Blocking Gizmos)**
    - Render static scenery objects (`static_img_object`) and stationary animated sprites on the 2D canvas.
    - Display Ground Pivot Gizmo (`ground_offset`, anchor crosshair at base $(x, y)$ determining Z-order).
    - Display Blocking Area Gizmo (visual collision outline for `blocks_movement: true` / drawbox).
    - Add, delete, and inspect static drawable properties in Inspector and Scene Hierarchy Tree.
  - **Phase 3.2: Movement Trajectory Gizmo Registry & Visual Path Guides**
    - Extensible `pacdesigner` Movement Gizmo Registry mapping movement controller types to canvas vector gizmos.
    - Specialized gizmo for `patrol` movement (connected waypoint paths, loop/pingpong directional indicators).
    - Specialized gizmo for `ellipse` movement (ground orbital ellipse, vertical flight offset stem for `render_y_offset`, drift bands).
    - Draggable canvas gizmo handles for direct visual manipulation of center, radii, and waypoints.
    - Safe fallback gizmo for custom/third-party movement patterns registered in engine `movement_registry`.
  - **Phase 3.3: In-Canvas Live Animation & Entity-Isolated Playback**
    - Transport control toolbar (Play, Pause, Reset, Speed/Scrub) driving `QGraphicsScene` via lightweight `QTimer`.
    - Real-time sprite-sheet frame advancement and trajectory coordinate evaluation.
    - Entity-isolated "Solo Preview" toggle (run animation for selected bat/NPC while rest of canvas remains static and editable).
  - **Phase 3.4: Shared Depth / Z-Sorting Parity Engine**
    - Shared mathematical depth calculation (`get_ground_pivot()` / `ground_offset` / `z_index`) unified between `pacframework` and `pacdesigner`.
    - Dynamic `zValue` updates on canvas during live entity movement and interactive dragging.
    - Automated parity test suite verifying identical render order between `pacdesigner` and `pacframework.presentation.ui.scene_section`.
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
│   │   ├── waypoint_item.py    # Waypoint node & path connector
│   │   ├── drawable_item.py    # Static/animated scene scenery & characters (textures, sprites)
│   │   └── gizmos/             # Movement and spatial anchor visual gizmos
│   │       ├── __init__.py
│   │       ├── base_gizmo.py   # Base gizmo and Ground Pivot / Blocking Area markers
│   │       ├── registry.py     # Movement Gizmo Registry (mapping movement types to gizmos)
│   │       ├── ellipse_gizmo.py# Ellipse orbit guide, altitude stem & drift band
│   │       └── patrol_gizmo.py # Patrol waypoint lines and directional arrows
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

## PRD-EDT-005A: Static & Stationary Drawables, Ground Pivots & Obstacle Gizmos
* **Status:** Implemented
* **Business Goal:** Enable scene authors to visualize, position, and inspect static and stationary scenery elements (e.g., street lanterns, background props, chimney smoke) directly on the 2D canvas, clearly visualizing their logical ground-level anchor point ("Nullpunkt") and any movement-blocking collision footprints.
* **Acceptance Criteria:**
  * [x] **Canvas Drawable Rendering:** The canvas loads and renders static image scenery (`static_img_object` with `drawbox`/image) and stationary sprites with accurate scaling, opacity, and coordinate positioning.
  * [x] **Ground Pivot Gizmo ("Nullpunkt"):** Renders a distinct interactive visual anchor crosshair/marker at the entity's logical base coordinate `[x, y]` (derived from `ground_offset`). This pivot represents the exact simulation origin used for depth sorting.
  * [x] **Blocking Area Gizmo ("Blockierender Bereich"):** If an object has `blocks_movement: true` (e.g. street lantern base), the editor renders a distinct colored/hatched obstacle outline indicating the area that blocks player pathfinding.
  * [x] **Hierarchy & Inspector Integration:** Drawables appear in the Scene Hierarchy Tree under a dedicated `Drawables / Scenery` branch. Selecting a drawable highlights it on the canvas and populates the Property Inspector (with image path, scale, `ground_offset`, `blocks_movement`, and coordinates).
  * [x] **Canvas Repositioning:** Authors can select and drag the drawable or its ground pivot to reposition it, with numeric coordinates updating in real time.

## PRD-EDT-005B: Movement Trajectory Gizmo Registry & Visual Path Guides
* **Status:** Implemented
* **Business Goal:** Provide dedicated visual trajectory guides (orbits, waypoints, altitudes) for moving scene entities on the canvas via an extensible gizmo registry, allowing authors to understand and edit entity paths without guessing raw numerical parameters.
* **Acceptance Criteria:**
  * [x] **Movement Gizmo Registry:** An extensible editor registry (`MovementGizmoRegistry`) maps movement configuration types (`ellipse`, `patrol`, etc.) to dedicated `QGraphicsItem` gizmo renderers, completely decoupled from engine runtime controllers.
  * [x] **Patrol Path Gizmo:** Renders connected line paths between waypoints with directional flow arrows and numbered waypoint nodes for `patrol` movement. Authors can drag waypoint handles directly on the canvas.
  * [x] **Ellipse Orbit & Altitude Gizmo:** Renders the ground orbital ellipse (`center`, `radius_x`, `radius_y`) alongside a vertical altitude stem leading to the elevated flight orbit for flying entities (e.g. bat with `render_y_offset`), including visual guide bands for vertical drift (`render_y_offset_random`).
  * [x] **Extensible Fallback:** Custom movement types dynamically registered in `movement_registry` without a specialized editor gizmo automatically fall back to a safe generic trajectory/spawn gizmo querying `get_initial_spawn_position()`.
  * [x] **Inspector & Handle Bi-Directionality:** Editing radii, center, or waypoints in the Inspector immediately reshapes the canvas gizmos; dragging canvas handles immediately updates Inspector input fields.

## PRD-EDT-005C: In-Canvas Live Animation & Entity-Isolated Playback
* **Status:** Draft
* **Business Goal:** Allow authors to preview sprite animations and trajectory motions directly inside the editor canvas in real time—with global playback or isolated single-entity inspection—without starting the full game subprocess.
* **Acceptance Criteria:**
  * [ ] **Canvas Transport Controls:** A dedicated transport toolbar (Play, Pause, Reset, Scrub/Step) drives the active scene in `QGraphicsScene` using a lightweight `QTimer` tick.
  * [ ] **Sprite-Sheet Frame Advancement:** Animated sprites (`animated_sprite`, LPC characters) advance through their manifest animation frames in sync with elapsed time while playing.
  * [ ] **Entity-Isolated "Solo Preview":** Authors can activate live playback for a single selected entity (e.g., test only the bat's flight loop or NPC walk cycle) while all other entities remain static and interactive for editing.
  * [ ] **Trajectory Following:** Moving entities update their canvas position along their configured movement controller path during playback.
  * [ ] **Dynamic Perspective Scaling:** Moving entities configured with `perspective_scaling` dynamically scale on the canvas during playback based on their vertical depth ($y$-coordinate between $y_{near}$ and $y_{far}$, matching engine interpolation).

## PRD-EDT-005D: Engine-Parity Z-Order Depth Calculation
* **Status:** Draft
* **Business Goal:** Guarantee 100% visual depth parity between the editor canvas and the runtime game engine by sharing the exact ground-pivot depth sorting calculation, eliminating visual discrepancy between design time and game execution.
* **Acceptance Criteria:**
  * [ ] **Shared Ground-Pivot Formula:** Canvas items compute their `zValue` using the exact ground-pivot depth formula (`get_ground_pivot()` / `ground_offset` / `z_index`) shared with `pacframework.core.scene`.
  * [ ] **Dynamic Depth Re-Sorting:** As moving entities traverse paths during live preview or when authors drag entities interactively across the canvas, `zValue` updates dynamically, correctly weaving entities in front of or behind static scenery (e.g. walking behind a street lantern).
  * [ ] **Automated Parity Verification:** A dedicated automated test suite verifies that the stacking order (`zValue`) of all scene entities on the editor canvas matches the draw order produced by `pacframework.presentation.ui.scene_section` for identical scene definitions.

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


