---
id: SPEC-SESSION-004
session_id: SPEC-SESSION-004
title: "Scene Designer Specification Refinement: Canvas Guide Visibility and Hierarchy Synchronization"
type: specification
status: completed
description: "SpecSession for detailing and freezing features for DSN-CANVAS and DSN-HIERARCHY covering 3-mode guide visibility, foreground layer controls, and selection-exclusive editing."
created_at: 2026-10-20
conversation_ids:
  - 85a485a7-8eac-4963-ab2f-7ad5d2d130e4
execution_logs_archive: [SPEC-SESSION-004-logs.zip](./SPEC-SESSION-004-logs.zip)
tags: [spec_session, designer, canvas, hierarchy, visibility, guide_modes, foreground_toggle, selection_exclusive]
---

# SPEC-SESSION-004: Scene Designer Canvas Guide Visibility & Hierarchy Refinement

## Metadata
- **Session ID:** `SPEC-SESSION-004`
- **Status:** COMPLETED
- **Conversation ID:** `85a485a7-8eac-4963-ab2f-7ad5d2d130e4`
- **Task Reference:** [TASK-198: Designer Canvas Guide Visibility and Selection-Exclusive Editing Modes](../../tasks/planned/TASK-198-designer-canvas-guide-visibility-and-selection-editing-modes.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md)
- **Source Notes & Feedback:**
  - [notes.txt](../../../notes.txt#L8-L18) (Foreground visibility issues, guide line visibility, simplified passive representation, selection-exclusive editing modes).

---

## I. Context & Objectives

The goal of this SpecSession is to formalize, clarify, and freeze the functional and architectural specifications for **Scene Designer Canvas** (`DSN-CANVAS`) and **Scene Tree Hierarchy** (`DSN-HIERARCHY`) prior to implementing [TASK-198]:
1. **Foreground (FG) Layer Visibility & Dimming (`F-DSN-CANVAS-001`, `F-DSN-HIERARCHY-003`):**
   - Provide independent visibility/dimming control for the foreground layer on canvas.
   - Define default visibility for the foreground layer during scene loading/editing.
   - Detail hierarchy tree checkbox behavior for the foreground layer.
2. **Three-Tier Guide Visualization & Interaction Model (`F-DSN-CANVAS-007`):**
   - **Mode 1 (Off / Clean Preview):** Trajectory gizmos, vertex handles, and guide overlays are hidden completely for an authentic in-game look.
   - **Mode 2 (Visible / Passive Guides):** Neutral, thin visual guides (e.g. trajectory paths and walkbox outlines) are rendered passively without interactive handles, preventing accidental clicks and visual clutter.
   - **Mode 3 (Active / Selection-Exclusive Editing):** Full interactive handles (numbered waypoints, vertex handles, altitude/drift pins) appear and accept drag events **strictly for the currently selected entity**, completely eliminating event fall-through to background scenery items.
3. **Canvas & Hierarchy Selection Exclusivity:**
   - Entity selection occurs strictly through the Scene Tree Hierarchy view (eliminating complex canvas hit-testing heuristics).
   - Selection updates the single active document item, rendering its interactive handles on the topmost Edit Plane exclusively.
   - All other visible elements remain in their respective passive planes (Objects or Guide Lines).

---

## II. Requirements & Features Delta

### 1. DSN-CANVAS (`docs/product/specs/dsn/DSN-CANVAS.md`)
- **`F-DSN-CANVAS-001`**: Interactive Scene Viewport and Layer Rendering
  - `F-DSN-CANVAS-001-C-001`: Canvas supports continuous zoom and pan centered on mouse position without vertex handle offset drift.
  - `F-DSN-CANVAS-001-C-002`: Canvas strictly separates rendering into five stacking planes: Background (Z=0), Object plane sorted by anchor Y (Z=100-999), Foreground layer (Z=1000), Passive Guide Lines (Z=2000), and Edit Plane (Z=3000).
  - `F-DSN-CANVAS-001-C-003`: Foreground layer visibility is toggled independently and is disabled by default upon loading any scene.
- **`F-DSN-CANVAS-007`**: Dedicated passive guide lines layer and selection-exclusive interactive edit plane.
  - `F-DSN-CANVAS-007-C-001`: Global guide lines toggle in toolbar and menu switches passive guide visualization on and off for all scene objects simultaneously.
  - `F-DSN-CANVAS-007-C-002`: Guide lines layer renders neutral, non-interactive trajectory paths, walkbox boundaries, hotspot outlines, and ground pivots with zero mouse hit-testing.
  - `F-DSN-CANVAS-007-C-003`: Interactive manipulation handles are hosted exclusively on the top Edit Plane strictly for the single entity currently selected in the hierarchy tree.
  - `F-DSN-CANVAS-007-C-004`: Direct canvas selection is disabled; entity selection occurs strictly through the Scene Tree Hierarchy view.
  - `F-DSN-CANVAS-007-C-005`: Turning off the global guide lines toggle preserves interactive handles and trajectory guides for the currently selected entity on the Edit Plane.

### 2. DSN-HIERARCHY (`docs/product/specs/dsn/DSN-HIERARCHY.md`)
- **`F-DSN-HIERARCHY-001`**: Scene Element Hierarchy Tree Navigation
  - `F-DSN-HIERARCHY-001-C-001`: Tree view categorizes loaded scene elements under structured groups for Scenery, Player & Navigation, and Hotspots.
  - `F-DSN-HIERARCHY-001-C-002`: Selecting a tree node sets the single active document selection, displaying its properties in inspector and activating its interactive handles on canvas Edit Plane.
  - `F-DSN-HIERARCHY-001-C-003`: Entity selection occurs strictly via the tree view, with canvas clicks over passive items never stealing or mutating tree selection.
  - `F-DSN-HIERARCHY-001-C-004`: Tree view enforces strict SingleSelection mode where selecting an entity activates its interactive handles on the canvas Edit Plane.
  - `F-DSN-HIERARCHY-001-C-005`: Entity selection is cleared strictly by clicking empty space in the hierarchy tree view; clicks on empty canvas areas never deselect.
- **`F-DSN-HIERARCHY-003`**: Layer and Entity Visibility Toggles in Hierarchy
  - `F-DSN-HIERARCHY-003-C-001`: Every individual scene item (each drawing, walkbox, hotspot, entrance, and player start) provides an independent checkbox to toggle its canvas visibility.
  - `F-DSN-HIERARCHY-003-C-002`: Foreground layer tree item provides a visibility checkbox that defaults to unchecked (hidden) upon loading a scene.
  - `F-DSN-HIERARCHY-003-C-003`: Category header nodes provide tri-state checkboxes to toggle visibility for all child elements in batch.
  - `F-DSN-HIERARCHY-003-C-004`: Selecting a hidden tree entity automatically enables its visibility checkbox so its visuals and edit handles become immediately visible on canvas.
  - `F-DSN-HIERARCHY-003-C-005`: Tree items provide visual styling reflecting canvas visibility with dimmed text or status icons when unchecked.


