---
id: ARC-EDITOR-UI-SUBSYSTEM
title: Visual Scene Editor UI Shell & Widget Architecture
type: architecture
status: approved
description: Architectural specification for the Visual Scene Editor UI shell, docking layouts, Arcade GUI widget hierarchy, style tokens, and bidirectional selection contracts.
tags: [architecture, subsystem, editor, editor-ui, arcade-gui, docking, widgets, styling]
---

# Architecture Specification: Visual Scene Editor UI Shell & Widget Architecture

## 1. Overview & Layout Geometry

The **Visual Scene Editor UI Shell** establishes a professional developer workspace using `arcade.gui` widgets. The interface is composed of four primary docked shells surrounding an active central viewport canvas.

### Layout Metrics & Anchors

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Top Action Toolbar (Height: 36px, Full Width: 100%)                                    │
├─────────────────────┬────────────────────────────────────────────┬─────────────────────┤
│ Left Dock:          │ Center Viewport Canvas                     │ Right Dock:         │
│ Scene Component Tree│ (Dynamic Width & Height: 100% - Docks)     │ Property Inspector  │
│ Width: 260px        │ Scissor-clipped interactive Arcade canvas  │ Width: 280px        │
│ [◀ Collapse Toggle] │ Gizmos, Panning, Zooming                   │ [▶ Collapse Toggle] │
├─────────────────────┴────────────────────────────────────────────┴─────────────────────┤
│ Bottom Status Bar (Height: 24px, Full Width: 100%)                                     │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

- **Top Action Toolbar:** Docked top, height $36\text{ px}$. Hosts actions (`Save`, `Undo`, `Redo`, `Run Debug`, `Open Scene`, Layer Toggles).
- **Bottom Status Bar:** Docked bottom, height $24\text{ px}$. Shows cursor world/screen coordinates, zoom, schema validation, and modified/dirty flag.
- **Left Dock (Component Tree):** Docked left, width $260\text{ px}$, vertical span between top and bottom bars. Includes a collapse toggle button (`◀` / `▶`) to hide the panel and maximize canvas width.
- **Right Dock (Property Inspector):** Docked right, width $280\text{ px}$, vertical span between top and bottom bars. Includes a collapse toggle button (`▶` / `◀`) to hide the panel and maximize canvas width.
- **Center Canvas Viewport:** Occupies remaining client rectangle:
  - $X_{\text{start}} = \text{Left Dock Width (0 if collapsed)}$
  - $Y_{\text{start}} = \text{Bottom Status Bar Height}$
  - $\text{Width} = \text{Window Width} - (\text{Left Dock Width} + \text{Right Dock Width})$
  - $\text{Height} = \text{Window Height} - (\text{Top Bar Height} + \text{Status Bar Height})$

---

## 2. Visual Design & Style Tokens

The UI shell uses the dark modern editor theme consistent with `ScenePickerDialog`:

| Token | Value | Description |
|---|---|---|
| `COLOR_UI_BG_DARK` | `Color(18, 22, 28, 250)` | Window background and outer frame |
| `COLOR_PANEL_BG` | `Color(24, 28, 36, 245)` | Docking panels and card backgrounds |
| `COLOR_PANEL_BORDER` | `Color(45, 55, 72, 255)` | Dock dividing lines and card borders |
| `COLOR_ACCENT_PRIMARY` | `Color(70, 130, 220, 255)` | Active item borders, focus highlights |
| `COLOR_BUTTON_BG` | `Color(34, 40, 52, 255)` | Action buttons resting background |
| `COLOR_BUTTON_HOVER` | `Color(48, 58, 76, 255)` | Action buttons hover state |
| `COLOR_TEXT_PRIMARY` | `Color(220, 225, 235, 255)` | Headings and primary labels |
| `COLOR_TEXT_MUTED` | `Color(140, 150, 165, 255)` | Sub-labels, coordinates, placeholders |
| `COLOR_TEXT_ACCENT` | `Color(100, 200, 255, 255)` | Node types, active values, highlights |

---

## 3. Component Tree Hierarchy Specification

The **Scene Component Tree** (`SceneTreeWidget`) displays a 3-level domain hierarchy:

```
Level 0: Scene Root (🏠 scene_id, audio)
 ├── Level 1: 🖼️ Scenery
 │    ├── Level 2: Static Scenery Objects (id, asset, z-order)
 │    └── Level 2: Moving/Animated Entities (id, controller, z-order)
 ├── Level 1: 🚶 Navigation & Player
 │    ├── Level 2: Start Point & Entrances
 │    └── Level 2: Walkbox Polygon (vertex count summary)
 └── Level 1: 📦 Hotspots
      └── Level 2: Hotspot Elements (id, active state)
           └── Level 3: Action Event Handlers (look, use, talk, items)
```

### Tree Node Behaviors
- **Expand / Collapse:** Nodes with children render a toggle icon (`▼` expanded, `►` collapsed). Clicking the icon or double-clicking the row toggles the expanded state without affecting node selection.
- **Selection:** Single-clicking a node row marks it as active in `EditorContext.selection` and triggers an update in the Property Inspector.

---

## 4. Property Inspector Specification

The **Property Inspector Panel** (`PropertyInspectorPanel`) renders read-only details of the active selection:

- **Empty Selection:** Displays a centered icon and placeholder text (`"No component selected\nSelect an object in the tree or canvas"`).
- **Hotspot Selection:**
  - Card 1: Identification (`ID`, `Type: Hotspot`, `Name / Localized Key`).
  - Card 2: Navigation Target (`Walk-To: [x, y]`, `Orientation: Face Target`).
  - Card 3: Boundary Polygon (`Vertices: N points`, list of `[x, y]` coordinates).
  - Card 4: Action Handlers (`look: ...`, `use: ...`, `talk: ...`, `use_item: ...`).
- **Walkbox Selection:**
  - Card 1: Navigation Boundary (`Type: Walkbox`, `Polygon: N vertices`).
  - Card 2: Vertices Table (Enumeration `#0: [x, y]`, `#1: [x, y]`, ...).
- **Entrance / Start Point Selection:**
  - Card 1: Navigation Entry (`ID: entrance_id`, `Start Point: [x, y]`, `Direction: DOWN`).
- **Scenery Selection:**
  - Card 1: Asset Information (`ID: name`, `Asset Path: ...`, `Z-Order: ...`, `Position: [x, y]`).

---

## 5. Bidirectional Selection Synchronization

Selection is centralized in `EditorContext.selection`:

1. **Canvas to UI:**
   - Clicking a hotspot, entrance, or walkbox in the canvas sets `context.selection = SelectionTarget(...)`.
   - The tree widget receives the selection notification, automatically expands ancestor branches (e.g. `Hotspots -> door`), and marks the corresponding row as active.
   - The property inspector immediately renders the updated entity details.
2. **UI to Canvas:**
   - Clicking a node row in the tree widget sets `context.selection`.
   - The canvas gizmos detect the selection and render highlight handles / selection rings around the active element.
   - Panning/Zooming remains unobstructed.
3. **Event Isolation:**
   - Mouse events within the bounding boxes of the Left Dock, Right Dock, and Top Toolbar are consumed by `arcade.gui.UIManager`.
   - Canvas panning (`drag`), box selection, and vertex dragging are suppressed whenever mouse clicks originate inside a docked UI widget.
