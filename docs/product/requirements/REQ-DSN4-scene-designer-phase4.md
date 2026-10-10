---
id: REQ-DSN4-SCENE-DESIGNER-PHASE4
title: "Technical Requirements: Standalone Scene Designer (Phase 4 Creation, Mutation & Undo/Redo)"
type: requirement
status: approved
description: Technical requirements specification for the Standalone PySide6 Scene Designer Phase 4, covering native QUndoStack architecture, discrete mouse gesture commits, bi-directional canvas/inspector synchronization, and dirty state tracking.
tags: [requirement, technical, designer, scene-editor, pyside6, undo-redo, qundostack, commands]
prefix: REQ-DSN4
---

# Technical Requirements: Standalone Scene Designer (Phase 4 Creation, Mutation & Undo/Redo)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - PRD: [PRD: Standalone Visual Scene Editor (docs/product/prd/scene-editor.md)](../prd/scene-editor.md) (`PRD-EDT-008`)
  - Architectural Decision Record: [ADR-009: Standalone PySide6 Scene Editor Architecture (docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)](../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md) (`Room / Scene`, `Walkbox`, `Hotspot`)

---

## REQ-DSN4-001: Multi-Level Undo/Redo Command Architecture & Discrete Gesture Commit
* **Status:** In Progress
* **Type:** Functional / Architecture
* **References:** `PRD-EDT-008`, `ADR-009`
* **Technical Description:**
  The `pacdesigner` suite must integrate a centralized `PySide6.QtGui.QUndoStack` instance within `DocumentContext` to record all scene-mutating operations through subclassed `PySide6.QtGui.QUndoCommand` objects:
  1. **Discrete Drag Commit:** When dragging polygon vertices (walkbox, hotspot) or translating whole entities, real-time coordinate updates provide continuous visual feedback on the canvas, but only a single discrete command is registered onto `QUndoStack` upon mouse button release (`mouseReleaseEvent`), preventing intermediate drag coordinates from polluting the undo history.
  2. **Bi-Directional Synchrony:** All mutations initiated from either presentation surface—the 2D interactive canvas or the Property Inspector (e.g. hotspot name, walk-to coordinate spinners)—must execute as reversible commands. Executing `undo()` or `redo()` applies state changes to `DocumentContext` and emits fine-grained Qt signals (`walkbox_changed`, `hotspot_changed`), guaranteeing that both the canvas items/handles and inspector widgets stay in full synchronization.
  3. **Dirty State Alignment:** Document dirty tracking must bind to `QUndoStack.cleanChanged`, automatically marking the document clean when reaching the save/load index and dirty otherwise.
  4. **Standard Shortcuts & Menus:** `MainWindow` provides standard "Undo" (`Ctrl+Z`) and "Redo" (`Ctrl+Y` / `Ctrl+Shift+Z`) actions in the Edit menu and toolbar with dynamic descriptive labels (e.g. "Undo Move Walkbox Vertex").
* **Technical Acceptance Criteria:**
  * [ ] AC-1: `QUndoStack` is hosted in `DocumentContext` and exposed to designer components.
  * [ ] AC-2: Dragging a vertex node from start to finish pushes exactly 1 command onto the undo stack when the mouse button is released.
  * [ ] AC-3: Invoking `undo()` restores the previous vertex coordinates, repositioning the canvas handle and updating the inspector spinners without requiring reselection.
  * [ ] AC-4: Editing a property in `HotspotInspector` or `WalkboxInspector` pushes an undoable command that properly reverts both canvas and inspector fields on `undo()`.
  * [ ] AC-5: File dirty status updates automatically when stepping past or back to the clean index.

---

## REQ-DSN4-002: Universal PolygonDetailWidget & Geometry Inspection Parity
* **Status:** In Progress
* **Type:** Functional / UI
* **References:** `PRD-EDT-003`, `PRD-EDT-008`, `ADR-009`
* **Technical Description:**
  The `pacdesigner.inspector` package must provide a reusable, universal `PolygonDetailWidget` implementing a decoupled adapter protocol (`PolygonAdapterProtocol`). The component serves as the standard vertex table editor for all scene geometries:
  1. **Geometry Support:** Applicable to Walkboxes, Hotspot polygons, static blocker regions, and extensible to movement waypoints / trajectory control points.
  2. **Bi-Directional Highlighting & Selection:** Selecting a row in the polygon table immediately highlights the corresponding vertex handle item on the canvas. Conversely, clicking or selecting a vertex handle on the canvas automatically selects and scrolls to the matching table row in the inspector.
  3. **Vertex Topology Operations:** The widget provides direct actions for Adding a new vertex, Deleting the selected vertex (preserving minimum 3 vertices for closed polygons), and Moving vertices Up/Down in sequence ordering, recording reversible `QUndoCommand` entries.
  4. **Keyboard Nudge for Vertices:** When one or more vertex handles are selected on the canvas, pressing keyboard arrow keys nudges vertex coordinates by 1.0 unit (or 10.0 units when holding `Shift`), with a reversible command committed on key release.
* **Technical Acceptance Criteria:**
  * [ ] AC-1: `PolygonDetailWidget` renders an ordered list of vertices with numeric X and Y coordinate controls.
  * [ ] AC-2: `HotspotInspector` embeds `PolygonDetailWidget`, establishing full geometry inspection parity with `WalkboxInspector`.
  * [ ] AC-3: Selecting a vertex in the inspector highlights the canvas handle; selecting on the canvas highlights the inspector row.
  * [ ] AC-4: Reordering, adding, or deleting a vertex pushes an undoable command and immediately updates the canvas geometry.
  * [ ] AC-5: Arrow keys nudge selected vertices with reversible undo support.

---

## REQ-DSN4-003: Multi-Vertex Translation & Two-Tier Responsive Undo Dispatch
* **Status:** In Progress
* **Type:** Functional / Architecture
* **References:** `PRD-EDT-008`, `ADR-009`
* **Technical Description:**
  The canvas interaction layer and inspector property spinners must implement robust multi-selection and two-tier event dispatch:
  1. **Composite Multi-Vertex Undo (`MoveMultipleVerticesCommand`):** When multiple vertices are selected and translated across the canvas simultaneously, `QUndoStack` records a composite command capturing all displaced vertex indices and coordinates. Invoking `undo()` restores all displaced vertices simultaneously.
  2. **Two-Tier Spinner Dispatch (`LL-IMP-009`):** Coordinate spinners in `PolygonDetailWidget` must connect `valueChanged` to immediate visual canvas updates (ensuring real-time feedback while clicking spinner up/down buttons or typing) and `editingFinished` to pushing a single atomic `QUndoCommand`, preventing undo history flooding while avoiding sluggish focus-loss requirements.
* **Technical Acceptance Criteria:**
  * [ ] AC-1: Moving multiple selected vertices on canvas records a single composite command on mouse release.
  * [ ] AC-2: Executing `undo()` after a multi-vertex translation restores all displaced vertices atomically.
  * [ ] AC-3: Adjusting spinners produces real-time canvas updates on `valueChanged` before losing focus.
  * [ ] AC-4: Spinner adjustments push exactly one `QUndoCommand` onto `QUndoStack` upon `editingFinished`.

