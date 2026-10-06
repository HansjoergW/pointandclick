---
id: REQ-DSN1-SCENE-DESIGNER-PHASE1
title: "Technical Requirements: Standalone Scene Designer (Phase 1 MVP)"
type: requirement
status: approved
description: Technical requirements specification for the Standalone PySide6 Scene Designer Phase 1 MVP, covering package isolation, desktop shell, QGraphicsView canvas, interactive walkbox and hotspot vertex manipulation, synchronized property inspector, and YAML serialization.
tags: [requirement, technical, designer, scene-editor, pyside6, qgraphicsview, walkbox, hotspots, pacdesigner]
prefix: REQ-DSN1
---

# Technical Requirements: Standalone Scene Designer (Phase 1 MVP)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - PRD: [PRD: Standalone Visual Scene Editor (docs/product/prd/scene-editor.md)](../prd/scene-editor.md) (`PRD-EDT-001`, `PRD-EDT-002`, `PRD-EDT-003`, `PRD-EDT-004`)
  - Architectural Decision Record: [ADR-009: Standalone PySide6 Scene Editor Architecture (docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)](../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md) (`Room / Scene`, `Walkbox`, `Hotspot`)
  - Domain Rules: [docs/domain/domain_rules.md](../../domain/domain_rules.md) (`DR-004`, `DR-005`)

---

## REQ-DSN1-001: Package Architecture, Isolation & Tooling Dependency
* **Status:** Implemented
* **Type:** Technical / Compliance
* **References:** `PRD-EDT-004`, `ADR-009`
* **Technical Description:**
  The new application must reside in a dedicated top-level package `src/pacdesigner/`. It is completely separated from the game engine runtime `src/pacframework/`.
  `PySide6` must be added as a dependency in `pyproject.toml` under a dedicated tooling/dev dependency group (or declared package) so that the engine runtime remains lightweight and free of Qt bindings.
  Static compliance checks must enforce that zero modules under `src/pacframework/` or `demo_game/` import from `pacdesigner`.
* **Technical Acceptance Criteria:**
  * [x] AC-1: All application code lives strictly under `src/pacdesigner/` (`app/`, `canvas/`, `canvas/items/`, `hierarchy/`, `inspector/`, `state/`, `preview/`).
  * [x] AC-2: `pyproject.toml` includes `pyside6` in a dedicated `[tool.poetry.group.tools.dependencies]` section and registers `pacdesigner` in `[tool.poetry.packages]`.
  * [x] AC-3: A console script `pac-designer` is declared pointing to `pacdesigner.main:main`.
  * [x] AC-4: An AST compliance test verifies that no module in `src/pacframework/` imports from `pacdesigner`.

---

## REQ-DSN1-002: Standalone Three-Panel Desktop Application Shell & Project Management
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-001`, `ADR-009`
* **Technical Description:**
  `pacdesigner.app.main_window.MainWindow` (inheriting from `PySide6.QtWidgets.QMainWindow`) must provide the primary desktop workspace with a menu bar (`File` with Open Project, Open Scene, Save, Save As, Exit; `View` with Zoom In, Zoom Out, Zoom to Fit, Reset Zoom, Grid/Overlay toggles), a toolbar with primary actions (Open Project, Scene selector dropdown, Open Scene, Save, Zoom controls), a left-docked Scene Hierarchy Tree (`QTreeView`), a central interactive 2D Canvas (`QGraphicsView`), and a right-docked Property Inspector panel (`QWidget` / `QScrollArea`).
  The application must accept a `--project` / `-p` CLI argument (defaulting to current working directory or explicit project root) specifying the game project root.
  When a project root is set:
  1. The application scans `<project_root>/assets/` (or default scene paths `<project_root>/assets/data/scenes/*.yaml`) for available scene files.
  2. The toolbar scene dropdown combobox populates with all detected scenes, allowing 1-click scene switching.
  3. All relative asset paths (background and foreground images) resolve deterministically against `project_root`.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Launching `poetry run pac-designer` opens the PySide6 main window with the three-panel layout (`Hierarchy`, `Canvas`, `Inspector`) and menu/toolbars.
  * [x] AC-2: Launching with `--project <path_to_project_root>` sets the active project root and populates available scenes.
  * [x] AC-3: Selecting `File -> Open Project...` opens a folder selection dialog, updates the project root, resolves relative asset paths against it, and refreshes the scene selector dropdown.
  * [x] AC-4: Selecting a scene from the main toolbar scene combobox loads and displays that scene immediately.
  * [x] AC-5: Selecting `File -> Open Scene...` opens a native `QFileDialog` filtering for `*.yaml` and `*.json` scene files.
  * [x] AC-6: The bottom status bar displays current mouse coordinates in both Viewport pixels and Scene/World coordinates, along with current zoom level and dirty state (`*`).

---

## REQ-DSN1-003: Interactive 2D Canvas with Layer Rendering, Coordinate Mapping & Navigation
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-002`, `ADR-009`
* **Technical Description:**
  `pacdesigner.canvas.scene_canvas_view.SceneCanvasView` (subclassing `QGraphicsView`) and `SceneGraphicsScene` (subclassing `QGraphicsScene`) must render scene visual assets and geometry:
  1. **Y-Axis Inversion Mapping:** Correctly map between Point & Click engine coordinates (origin `(0, 0)` at bottom-left, Y increasing upwards) and Qt Canvas coordinates (origin `(0, 0)` at top-left, Y increasing downwards) based on background height $H$ ($y_{\text{qt}} = H - y_{\text{game}}$ and $y_{\text{game}} = H - y_{\text{qt}}$) so that walkboxes and hotspots visually overlay background elements accurately.
  2. **Background & Foreground Layer Rendering:** The scene's background image rendered at `(0, 0)` with foreground images optionally layered above walkboxes/hotspots.
  3. **Canvas Navigation:** Smooth viewport panning via right-mouse-button drag (or middle-mouse-button drag) without triggering unexpected context menus.
  4. **Cursor-Centered & Fit-To-View Zooming:** Mouse wheel zooms in and out centered on the cursor position (bounded between 25% and 1000%). A dedicated "Zoom to Fit" (Full Zoom) action scales the entire scene to maximize viewport utilization while strictly maintaining the scene's defined aspect ratio (letterboxing/pillarboxing with margins as needed).
* **Technical Acceptance Criteria:**
  * [x] AC-1: Canvas displays the scene background image loaded from relative paths resolved against the active `project_root`.
  * [x] AC-2: Walkbox and Hotspot polygons correctly overlay background graphics with 1:1 orientation parity with the in-game Arcade viewport (no upside-down vertical inversion).
  * [x] AC-3: Right-click dragging (and middle-click dragging) smoothly pans the viewport.
  * [x] AC-4: Mouse wheel zooms centered on cursor position without coordinate drift.
  * [x] AC-5: Triggering "Zoom to Fit" (via toolbar button, View menu, or shortcut) scales the scene to fully fit within the current canvas viewport while preserving the aspect ratio.
  * [x] AC-6: Panning and zooming accurately preserve alignment between background graphics and geometric items.

---

## REQ-DSN1-004: Interactive Walkbox Polygon & Vertex Node Manipulation
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-002`, `ADR-009`
* **Technical Description:**
  `pacdesigner.canvas.items.walkbox_item.WalkboxGraphicsItem` must render the scene's Walkbox polygon with semi-transparent fill and distinct colored boundary lines.
  Each vertex of the polygon must be represented by an interactive, draggable vertex handle (`QGraphicsEllipseItem`).
  Authors can click and drag any vertex handle to adjust the polygon shape in real time. Dragging a vertex updates the active document's Walkbox coordinates and flags the document as modified/dirty.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Walkbox polygon is rendered over the background using the coordinates defined in the loaded scene.
  * [x] AC-2: Every polygon vertex has an interactive, visual handle.
  * [x] AC-3: Dragging a vertex handle with the left mouse button updates the polygon geometry in real-time and reflects the new `(x, y)` coordinate.
  * [x] AC-4: Double-clicking an edge adds a new vertex at that position; selecting a vertex and pressing `Delete` removes the vertex (provided $\ge 3$ vertices remain).

---

## REQ-DSN1-005: Interactive Hotspot Outlines & Bounding Box Manipulation
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-002`, `ADR-009`
* **Technical Description:**
  `pacdesigner.canvas.items.hotspot_item.HotspotGraphicsItem` must render all hotspots defined in the scene. Each hotspot is rendered as an outline (polygon or bounding box) with a subtle text label displaying its ID.
  Clicking a hotspot selects it (rendering selection bounding handles). Authors can drag the hotspot to reposition it on the canvas, or drag its bounding handles to resize its interaction zone.
* **Technical Acceptance Criteria:**
  * [x] AC-1: All scene hotspots are rendered on the canvas with distinct color outlines and ID labels.
  * [x] AC-2: Clicking a hotspot selects it, showing resize/move bounding handles.
  * [x] AC-3: Dragging the body of the hotspot moves its entire position and updates all internal vertex/bounding coordinates.
  * [x] AC-4: Dragging boundary resize handles updates the dimensions of the hotspot.

---

## REQ-DSN1-006: Scene Hierarchy Tree & Bi-Directional Selection Synchronization
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-001`, `PRD-EDT-003`, `ADR-009`
* **Technical Description:**
  `pacdesigner.hierarchy.scene_tree_view.SceneTreeView` and its model (`SceneTreeModel`) must represent the structural components of the scene:
  - Root: Scene ID
    - Scenery (Background, Foreground layers, sprites)
    - Navigation (Walkbox)
    - Hotspots (List of hotspot IDs)
    - Player Setup (Start point, Entrances)
  Selection must be strictly bi-directional: selecting an item in the tree highlights and selects its item on the Canvas; clicking an item on the Canvas selects the corresponding node in the Tree.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Tree populates with all entities present in the loaded scene.
  * [x] AC-2: Selecting "Walkbox" in the tree selects the Walkbox item on the canvas and highlights its vertex handles.
  * [x] AC-3: Selecting a hotspot in the tree focuses and highlights that hotspot on the canvas.
  * [x] AC-4: Clicking a hotspot or walkbox on the canvas immediately updates the selected item in the Scene Tree.

---

## REQ-DSN1-007: Property Inspector Panel
* **Status:** Implemented
* **Type:** Functional
* **References:** `PRD-EDT-001`, `PRD-EDT-003`, `ADR-009`
* **Technical Description:**
  `pacdesigner.inspector.inspector_panel.InspectorPanel` dynamically displays and edits the properties of the currently selected scene entity:
  - **Walkbox Selected:** Shows name, vertex count, and a list of numeric coordinate pairs `[x, y]` with spinners. Editing a spinner updates the canvas vertex immediately.
  - **Hotspot Selected:** Shows ID, Name (localized string key), Walk-to point `[x, y]`, Cursor type (dropdown: `default`, `look`, `use`, `door`, `talk`), Target scene (if door), and Actions mapping.
  - **Scene Metadata Selected:** Shows scene ID, background image path, dimensions, audio tracks.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Selecting an entity populates the Property Inspector with its typed attributes.
  * [x] AC-2: Changing numeric values in the inspector immediately repositions the corresponding graphic element on the canvas.
  * [x] AC-3: Updating text fields (e.g. Hotspot ID or Name) updates the tree and label on the canvas.

---

## REQ-DSN1-008: Schema-Compliant YAML Load & Save Preservation
* **Status:** Implemented
* **Type:** Functional / Reliability
* **References:** `PRD-EDT-001`, `PRD-EDT-004`, `DR-005`
* **Technical Description:**
  `pacdesigner.state.scene_io.SceneIO` must handle loading and saving scene YAML/JSON using `pacframework`'s canonical schema definitions and PyYAML.
  Saving must strictly preserve:
  1. The canonical YAML structure conforming to `data/schemas/scene.schema.json`.
  2. The mandatory compact flow sequence format for all 2D coordinates (`[<x>, <y>]` or `- [<x>, <y>]`), strictly avoiding multi-line sequence syntax.
  3. Dirty flag clearing and visual update on save.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Saving a modified scene produces valid YAML matching `scene.schema.json`.
  * [x] AC-2: All coordinate pairs in the output file format as compact flow sequences `[<x>, <y>]`.
  * [x] AC-3: Saving clears the dirty flag `(*)` in the main window title and status bar.
  * [x] AC-4: Re-opening the saved YAML in `pacframework` or running the demo game loads the edited scene without schema or runtime validation errors.
