---
id: ARC-SCENE-DESIGNER
title: Scene Designer Subsystem (pacdesigner)
type: architecture
status: approved
description: Architectural specification for the standalone pacdesigner visual editor, document model, canvas tool architecture, and preview execution.
tags: [architecture, subsystem, designer, pacdesigner, pyside6, tools, editor]
---

# Subsystem: Scene Designer (`pacdesigner`)

## 1. Overview & Motivation

`pacdesigner` is a standalone, desktop visual editor built with **PySide6 (Qt 6.8+)** for authoring and visually editing adventure game scenes, walkboxes, interactive hotspots, and scenery layers.

### Architectural Goals:
1. **Separation of Concerns:**
   - Lives outside `pacframework` under `src/pacdesigner/` to keep the runtime framework lightweight, 100% headless-friendly, and free of Qt dependencies.
   - Operates directly on the canonical scene JSON/YAML files conforming to the [Scene Data Model Specification](../scene_data_model.md) and `data/schemas/scene.schema.json`.
2. **Deterministic State Synchronization:**
   - Central `DocumentContext` acts as the single source of truth for the loaded scene, project paths, and dirty tracking.
   - Emits granular Qt signals (`document_changed`, `scene_modified`, `walkbox_modified`, `hotspot_modified`, `selection_changed`) to drive reactive UI updates without tight coupling.
3. **Dual Coordinate Space Mapping:**
   - Reconciles the impedance mismatch between **Game Space** (Arcade 2D: bottom-left origin `(0, 0)`, Y increasing upwards) and **Qt GraphicsView Space** (top-left origin `(0, 0)`, Y increasing downwards).
4. **Subprocess Preview Execution:**
   - Spawns isolated game previews as child processes using `QProcess`, preventing Arcade OpenGL contexts from conflicting with Qt GUI threads.

---

## 2. Architecture & Component Structure

```mermaid
graph TD
    App["pacdesigner.app (MainWindow, LayoutManager)"] --> DocCtx["pacdesigner.state (DocumentContext, SceneIO)"]
    App --> Hierarchy["pacdesigner.hierarchy (SceneTreeModel, SceneTreeView)"]
    App --> Canvas["pacdesigner.canvaspane (CanvasPaneWidget, Panes, Elements)"]
    App --> Inspector["pacdesigner.inspector (InspectorPanel, Property Inspectors)"]
    App --> Preview["pacdesigner.preview (SubprocessPreviewRunner)"]
    App --> SpriteCreator["pacdesigner.sprite_creator (LpcSpriteCreatorDialog)"]

    Canvas --> Panes["pacdesigner.canvaspane.panes (GamePane, GuidePane, EditorPane)"]
    Canvas --> Elements["pacdesigner.canvaspane.elements (WalkboxElement, HotspotElement, DrawableElement)"]

    DocCtx -.->|Qt Signals| Hierarchy
    DocCtx -.->|Qt Signals| Canvas
    DocCtx -.->|Qt Signals| Inspector
```

### Key Subpackages:
- **`pacdesigner.app`**: Application entry point, `MainWindow`, actions, and dockable 3-panel UI layout manager.
- **`pacdesigner.state`**: `DocumentContext`, `SceneIO` (YAML/JSON serialization with flow sequences for coordinates), and dirty-state tracking.
- **`pacdesigner.canvaspane`**: Autonomous 3-pane `QWidget` + `QPainter` canvas (`CanvasPaneWidget`, `GamePane`, `GuidePane`, `EditorPane`), `CanvasManipulator`, elements, projection, and registries (see [scene_designer_canvas.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_canvas.md)).
- **`pacdesigner.sprite_creator`**: `LpcSpriteCreatorDialog` for generating LPC spritesheets directly from the designer.
- **`pacdesigner.hierarchy`**: QAbstractItemModel tree view representing layers, walkboxes, and hotspots.
- **`pacdesigner.inspector`**: Tabbed and contextual attribute editors for selected scene entities.
- **`pacdesigner.preview`**: Subprocess runner configuring and launching Arcade previews (`run_preview_window`).
- **`pacdesigner.commands`**: `QUndoStack` Command pattern implementations for reversible vertex, property, and entity mutations.

### Detailed Package Layout:

```
src/pacdesigner/
├── __init__.py
├── main.py                             # Application entry point (QApplication setup, theme, CLI args)
├── app/                                # Main Window & Application Shell
│   ├── __init__.py
│   ├── layout_manager.py               # Docking & layout state persistence (QDockWidget / QSplitter)
│   ├── main_window.py                  # QMainWindow hosting Tree, Canvas, Inspector, Menus
│   └── preview_actions_coordinator.py  # Coordinates preview actions and run dialog dispatch
├── canvaspane/                         # 2D Visual Scene Viewport (See dedicated: docs/product/architecture/subsystems/scene_designer_canvas.md)
│   ├── __init__.py
│   ├── canvas_pane_widget.py           # QWidget + QPainter 3-pane viewport (pan, zoom, hit-testing)
│   ├── manipulator.py                  # Interactive vertex/gizmo drag & creation manipulator
│   ├── movement_gizmos.py              # Movement trajectory gizmo projections
│   ├── drawing/                        # Concrete visual drawing strategies (StaticDrawing, AnimatedDrawing)
│   ├── elements/                       # Canvas elements (BackgroundElement, DrawableElement, HotspotElement, WalkboxElement)
│   ├── panes/                          # Autonomous panes (GamePane, GuidePane, EditorPane)
│   ├── projection/                     # Scene model -> CanvasElement projection builders
│   └── registries/                     # Extensible drawing & movement gizmo projector registries
├── commands/                           # Reversible Command History (QUndoCommand)
│   ├── __init__.py
│   ├── base_command.py                 # BaseCommand bound to DocumentContext
│   ├── drawing_commands.py             # Reversible static/stationary drawing mutations
│   ├── hotspot_commands.py             # Hotspot property, add, remove commands
│   ├── movement_commands.py            # Movement parameter and waypoint modifications
│   └── vertex_commands.py              # Vertex move and polygon translation commands
├── hierarchy/                          # Scene Component Tree (QTreeView & Models)
│   ├── __init__.py
│   ├── scene_tree_model.py             # QAbstractItemModel mapping scene entities
│   └── scene_tree_view.py              # QTreeView with filtering & context menus
├── inspector/                          # Dynamic Property Inspector (Right Panel)
│   ├── __init__.py
│   ├── drawing_inspector.py            # Dedicated inspector for static/stationary drawables
│   ├── hotspot_inspector.py            # Dedicated inspector for hotspot actions, target, cursor
│   ├── inspector_panel.py              # Main container hosting dynamic forms based on selection
│   ├── polygon_adapters.py             # Polygon adapters bridging models to Qt forms
│   ├── polygon_detail_widget.py        # Coordinate table detail editor for vertices
│   ├── walkbox_inspector.py            # Dedicated editor for walkbox vertices & properties
│   └── movement/                       # Movement trajectory attribute sections
│       ├── __init__.py
│       ├── ellipse_section.py          # Ellipse center, radii, and drift editors
│       ├── patrol_section.py           # Waypoints table and loop/pingpong options
│       └── registry.py                 # Movement inspector section registry
├── preview/                            # In-Engine Game Simulation Launcher
│   ├── __init__.py
│   ├── models.py                       # Preview configuration data models
│   ├── run_dialog.py                   # Modal dialog for preview and state injection setup
│   ├── state_builder.py                # Builds temporary save state payloads for launch
│   ├── subprocess_runner.py            # Spawns game preview child process (F5)
│   └── variable_extractor.py           # Extracts Ink narrative variables and inventory
├── sprite_creator/                     # LPC Sprite Creator Dialog
│   └── ...                             # LpcSpriteCreatorDialog & asset generation UI
└── state/                              # In-Memory Document State, IO & History
    ├── __init__.py
    ├── disk_watcher.py                 # External file change detection
    ├── document_context.py             # Active Scene document, dirty flags, selection model
    ├── drawing_mutator.py              # Drawing property & transform mutations
    ├── geometry_mutator.py             # Walkbox/hotspot vertex & polygon mutations
    ├── project_resolver.py             # Project root and asset path discovery
    ├── scene_io.py                     # Load/Save YAML/JSON using pacframework Pydantic schemas
    ├── scene_settings_manager.py       # Scene-level settings & camera config management
    ├── staging_manager.py              # Ephemeral preview/staging state management
    ├── visibility_manager.py           # Per-entity visibility & guide toggle state
    ├── workspace_manager.py            # Workspace lifecycle & recent projects
    └── workspace_models.py             # Workspace configuration & metadata models
```

### Architectural Dependency Rules:
1. **One-Way Core Framework Dependency:** `pacdesigner` may import canonical data models, schemas, and serialization utilities from `pacframework.core.scene.models`.
2. **Strict Prohibition of Reverse Imports (`DES-ARC-001`):** `pacframework` and `demo_game` must NEVER import anything from `pacdesigner`. Automatically enforced by `tests/compliance/architecture/test_designer_layer_isolation.py`.
3. **Headless & Tool Isolation:** `PySide6` dependencies are strictly confined to the tooling group in `pyproject.toml` and never leak into engine runtime distributions or headless testing.

---

## 3. Coordinate System Inversion

Arcade and Qt GraphicsView operate with inverted Y-axes. `pacdesigner` converts coordinates explicitly at the view/item boundaries:

$$\begin{aligned}
y_{\text{qt}} &= H_{\text{scene}} - y_{\text{game}} \\
y_{\text{game}} &= H_{\text{scene}} - y_{\text{qt}}
\end{aligned}$$

```python
def to_qt_coords(x: float, y: float, scene_height: float) -> tuple[float, float]:
    """Convert Arcade bottom-left game coords to Qt top-left canvas coords."""
    return (x, scene_height - y)

def to_game_coords(x: float, y: float, scene_height: float) -> tuple[float, float]:
    """Convert Qt top-left canvas coords to Arcade bottom-left game coords."""
    return (x, scene_height - y)
```

Interactive canvas items maintain their `pos()` anchored at scene origin `(0, 0)`. Vertices and polygon coordinates are translated directly in scene coordinates (`CDE-QT6-002`), eliminating coordinate accumulation bugs during drag operations.

---

## 3.1 Three-Pane Canvas Architecture (`ADR-012` / `DSN-CANVAS`)

To eliminate hit-testing conflicts, visual occlusion, and unwanted event fall-through during scene authoring, `pacdesigner` organizes `CanvasPaneWidget` into three autonomous, decoupled panes rendered in order:

| Pane | Interactivity | Description & Responsibilities |
| :--- | :--- | :--- |
| **`GamePane`** | Passive | Renders the static background, depth-sorted scenery drawables, and foreground layers. |
| **`GuidePane`** | Passive | Renders neutral visual guides (walkbox outlines, hotspot bounds, trajectory curves, ground pivot crosshairs). |
| **`EditorPane`** | **Active / Interactive** | Hosts the active `CanvasManipulator` handles, polygon vertex handles, and gizmos **strictly for the single entity currently selected in the hierarchy tree**. |

---

## 3.2 Tree-Driven Selection & Visibility Architecture (`DSN-HIERARCHY`)

To keep authoring reliable and predictable:
1. **Tree-Exclusive Selection (`F-DSN-HIERARCHY-001-C-004`):**
   - Entity selection occurs strictly through the Scene Tree Hierarchy view (`SingleSelection` mode).
   - Direct canvas clicking over passive objects does not mutate selection.
   - Clicking empty space in `SceneTreeView` clears selection (`selected_item_id = None`), which cleanly clears all handles from the active Edit Plane.
2. **Granular Per-Item Visibility (`F-DSN-HIERARCHY-003`):**
   - Every individual item node (each drawing, walkbox, hotspot, entrance, and player start) provides an independent checkbox (`Qt.ItemDataRole.CheckStateRole`).
   - Group headers provide tri-state batch toggling.
   - Unchecked items are visually dimmed in the tree view (`F-DSN-HIERARCHY-003-C-005`).
   - Selecting an unchecked entity in the tree automatically re-enables its visibility checkbox (`F-DSN-HIERARCHY-003-C-004`) so its visuals and edit handles become immediately visible.

---

## 4. Canvas Interaction Architecture (`pacdesigner.canvaspane`)

Canvas interactions are handled by `CanvasPaneWidget` (`QWidget` + `QPainter`) dispatching `CanvasMouseEvent`s to `CanvasManipulator` in `EditorPane` (see [scene_designer_canvas.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_canvas.md)).

---

## 5. Subprocess Preview Architecture

To test scene configurations without running the entire game or risking OpenGL context corruption within the PySide6 Qt event loop:
1. `SubprocessPreviewRunner` serializes the current unsaved or saved scene to a temporary or disk YAML/JSON file.
2. Spawns `python -m pacdesigner.preview.runner` in a decoupled `QProcess`.
3. Monitors the child process stdout/stderr and signals termination or exit code status back to `MainWindow`.

---

## 6. Undo / Redo Command Architecture (`pacdesigner.commands`)

To ensure robust history management, `pacdesigner` incorporates Qt's Command pattern through PySide6's `QUndoStack` and `QUndoCommand` ([SPEC-DSN-COMMAND-UNDO](../../specs/dsn/DSN-COMMAND-UNDO.md), `CDE-QT6-007`):

```mermaid
graph TD
    UI["Inspector / Canvas Drag"] -->|"Pushes Command"| Ctx["DocumentContext.push_command()"]
    Ctx --> Stack["QUndoStack"]
    Stack -->|"executes redo() / undo()"| Cmd["BaseCommand (QUndoCommand)"]
    Cmd -->|"updates"| Model["SceneModel / Entities"]
    Cmd -->|"emits"| Signals["Qt Signals (walkbox_changed, hotspot_changed)"]
    Stack -->|"cleanChanged"| DirtyState["DocumentContext.is_dirty"]
```

### Core Architecture Components:
- **`BaseCommand(QUndoCommand)`**: Abstract base command bound to `DocumentContext` defining standard `redo()` and `undo()` execution.
- **`pacdesigner.commands.vertex_commands`**:
  - `MoveWalkboxVertexCommand`: Modifies a specific walkbox vertex coordinate.
  - `MoveHotspotVertexCommand`: Modifies an individual hotspot vertex coordinate.
  - `MovePolygonCommand`: Moves an entire polygon (walkbox or hotspot) maintaining relative vertex offsets.
- **`pacdesigner.commands.hotspot_commands`**:
  - `UpdateHotspotPropertyCommand`: Reversible modifications to hotspot metadata (`name`, `walk_to`, `actions`).
  - `AddHotspotCommand`: Inserts a newly authored hotspot entity.
  - `RemoveHotspotCommand`: Deletes a hotspot entity, retaining state for restoration on undo.
- **Discrete Drag Commit Discipline:**
  - In canvas items (`WalkboxGraphicsItem`, `HotspotGraphicsItem`), dragging updates visual items and temporary polygon coordinates smoothly in real-time.
  - Exactly one `QUndoCommand` is constructed and pushed onto `DocumentContext.undo_stack` on mouse release (`mouseReleaseEvent`), preventing micro-movement command flooding.
- **Global Actions & Menus:**
  - `MainWindow` exposes an `Edit` menu binding `undo_stack.createUndoAction()` and `undo_stack.createRedoAction()` with standard shortcuts (`Ctrl+Z`, `Ctrl+Y`).

