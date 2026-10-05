---
id: ARC-ADR-009-PYSIDE6-SCENE-EDITOR-ARCHITECTURE
title: "ADR-009: Standalone PySide6 Scene Editor Architecture with QGraphicsView and Subprocess Game Preview"
type: architecture
status: approved
description: Architectural Decision Record establishing a standalone PySide6 desktop application for the Visual Scene Editor using QGraphicsView for 2D scene authoring and a subprocess launcher for engine gameplay preview, replacing the in-game Arcade GUI editor.
date: 2026-10-05
tags: [adr, architecture, editor, pyside6, qgraphicsview, authoring-tool, scene-editor, decoupling]
---

# ADR-009: Standalone PySide6 Scene Editor Architecture with QGraphicsView and Subprocess Game Preview

## Context & Problem Statement

Authoring Point & Click scenes (`room_*.yaml` / `*.json`) requires complex productivity UI capabilities:
1. **Hierarchical Scene Component Tree:** Deeply nested navigation across Scenery, Entities, Hotspots, Audio, and Actions.
2. **Property Inspectors:** Dynamic forms with foldout sections, spinners, coordinate pairs, drop-down menus, and context menus.
3. **Interactive 2D Viewport Canvas:** Visual placement and manipulation of Walkbox polygon vertices, Hotspot bounding polygons/rectangles, Entrance vectors, and Waypoint paths over layered backgrounds.
4. **Resilient Authoring & Fast Iteration:** High-frequency undo/redo, file save/load, and rapid gameplay validation.

In initial explorations (Phase 1–4 of the scene editor concept, implemented in `src/pacframework/editor/`), the editor UI was attempted directly inside the Python Arcade runtime (`arcade.gui`).
However, Arcade's GUI library is primarily designed for game HUDs (buttons, simple dialogue choices, title screens). Attempting to build high-density desktop tooling inside Arcade introduces severe friction:
- Lack of native advanced desktop widgets (no out-of-the-box `TreeView`, `DockWidget`, `PropertyGrid`, context menus, or multi-window splitters).
- Every complex widget must be custom-rendered, hit-tested, styled, and managed manually against the Arcade game loop.
- Any runtime exception or assertion crash in game logic crashes the entire authoring session, posing an immediate risk of data loss for unsaved scene modifications.

---

## Decision Drivers

- **Rich Desktop Tooling & Ergonomics:** Fast navigation, native tree views, collapsible property forms, context menus, and keyboard shortcuts.
- **Robust 2D Canvas Interaction:** Draggable polygon vertices, bounding box manipulation, layer toggling, panning, and zooming without reinventing scene-graph hit-testing.
- **Fail-Safe Decoupling & Stability:** Game runtime bugs or preview crashes must never terminate or corrupt the authoring tool or its in-memory scene state.
- **Clean Architecture & Packaging:** Clean separation between the core runtime engine (`pacframework`) and authoring tools.
- **Phased Parallel Migration:** Develop the new PySide6 tool in a separate package (`src/pactools/` or parallel package structure) without breaking the existing codebase, allowing reuse of serialization/data models, followed by full deprecation and removal of `pacframework.editor`.

---

## Decision Outcome

We adopt a **Standalone PySide6 Desktop Application** architecture utilizing `QGraphicsView` for visual scene manipulation and a **Subprocess Preview Launcher** for live game testing:

```mermaid
graph TD
    subgraph AuthoringSuite["Desktop Authoring Suite (PySide6 Tool)"]
        MainWindow["Editor MainWindow (PySide6)"]
        Tree["Scene Component Tree (QTreeView)"]
        Canvas["Interactive 2D Canvas (QGraphicsView)"]
        Inspector["Property Inspector (QFormLayout / QWidget)"]
        IO["Pydantic Scene Model / YAML Serializer"]
        
        MainWindow --> Tree
        MainWindow --> Canvas
        MainWindow --> Inspector
        MainWindow --> IO
        Tree <-->|bi-directional selection| Canvas
        Canvas <-->|updates properties| Inspector
    end

    IO -->|reads / writes| SceneData["Scene YAML / JSON (room_*.yaml)"]
    
    MainWindow -->|F5 / Run Preview| Launcher["Preview Launcher (Subprocess)"]
    Launcher -->|spawns process| Engine["Engine Runtime Window (pacframework / Arcade)"]
    Engine -->|loads saved scene| SceneData
```

### Key Architectural Pillars:

1. **New Package Isolation:**
   - The new PySide6 editor will be developed in a new, independent top-level package (`src/pacdesigner/`).
   - It depends on the framework's canonical data models (`pacframework.core.scene.models`, schema validators, and YAML serializers).
   - The game runtime engine (`pacframework.core`, `presentation`, `rendering`) remains 100% free of Qt dependencies.
   - `PySide6` will be added as a dependency in a dedicated poetry group (`[tool.poetry.group.tools.dependencies]`), keeping deployment packages light.

2. **`QGraphicsView` & `QGraphicsScene` for Viewport Manipulation:**
   - Background and parallax layers rendered as `QGraphicsPixmapItem`.
   - Walkbox polygons rendered with interactive vertex handles (`QGraphicsEllipseItem` handles on `QGraphicsPolygonItem`), providing native dragging, vertex addition, and deletion.
   - Hotspots rendered with interactive bounding boxes and vector arrows.
   - Native panning, zooming, and coordinate transformation between screen pixels and adventure world coordinates.

3. **Subprocess Engine Preview (Fail-Safe Decoupling):**
   - Pressing **F5 (Play / Preview Scene)** or clicking the preview button saves or serializes a temporary scene state and invokes the game engine in a separate child process via CLI (e.g. `pac run --scene <path> --debug`).
   - If the game script encounters an Ink error or engine crash, the Qt editor remains completely unaffected.

4. **Deprecation & Removal of `pacframework.editor`:**
   - The legacy Arcade-native editor package (`src/pacframework/editor/`) will remain in place temporarily during the transition to allow code reuse (e.g., coordinate conversion rules, gizmo logic, state structures).
   - Once the PySide6 editor reaches feature parity for scene authoring (MVP Milestone), `pacframework.editor` and its related Arcade GUI views will be completely removed from `src/pacframework/`.

---

## Consequences

### Positive:
- **Massive UI Productivity:** Immediate access to standard, mature desktop controls (`QTreeView`, `QDockWidget`, `QSplitter`, `QMenu`, `QKeySequence`).
- **Zero Event-Loop Friction:** No fighting between Pyglet OpenGL contexts and Qt event loops.
- **Maximum Stability:** The authoring tool and engine runtime are isolated processes; unsaved work cannot be lost due to gameplay script errors.
- **Clean Framework Core:** Keeps `pacframework` focused purely on point & click adventure runtime and rendering.

### Negative / Trade-Offs:
- **Dependency Footprint:** Introduces `PySide6` to the developer/tooling toolchain (managed cleanly via Poetry tool group).
- **Dual Visual Presentation:** Visualizing custom runtime shaders or animated sprite frames in the editor requires lightweight Qt emulation (pixmap frames / timer) rather than direct Arcade sprite batch rendering.
