---
id: SPEC-SESSION-002
session_id: SPEC-SESSION-002
title: "Scene Designer Specification Migration Group B: Canvas and Command History"
type: specification
status: completed
description: "SpecSession for Scene Designer Specification Migration Group B covering DSN-CANVAS and DSN-COMMAND-UNDO."
created_at: 2026-10-19
conversation_ids:
  - 096efff0-f8be-4dfc-bd73-5ba3ea289b8c
execution_logs_archive: [SPEC-SESSION-002-logs.zip](./SPEC-SESSION-002-logs.zip)
tags: [spec_session, designer, migration, canvas, command_history, undo_redo, viewport, gizmos]
---

# SPEC-SESSION-002: Scene Designer Specification Migration Group B

## Metadata
- **Session ID:** `SPEC-SESSION-002`
- **Status:** COMPLETED
- **Conversation ID:** `096efff0-f8be-4dfc-bd73-5ba3ea289b8c`
- **Backlog Reference:** [WP-7.3 in docs/engineering/backlogs/spec_process_introduction_backlog.md](../../backlogs/spec_process_introduction_backlog.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - [docs/product/specs/dsn/DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md)
- **Source Requirements:**
  - [docs/product/requirements/REQ-DSN1-scene-designer-phase1.md](../../../product/requirements/REQ-DSN1-scene-designer-phase1.md) (`REQ-DSN1-003`, `REQ-DSN1-004`, `REQ-DSN1-005`)
  - [docs/product/requirements/REQ-DSN3-scene-designer-phase3.md](../../../product/requirements/REQ-DSN3-scene-designer-phase3.md) (`REQ-DSN3-001`, `REQ-DSN3-002`, `REQ-DSN3-005`)
  - [notes.txt](../../../../notes.txt) (lines 8–17: foreground layer toggle & 3-tier guide visibility modes)
  - [TASK-198](../../tasks/planned/TASK-198-designer-canvas-guide-visibility-and-selection-editing-modes.md)

---

## I. Context & Objectives

The goal of this SpecSession is to execute **Work Package 7.3 (Specification Migration Group B)**:
1. Migrate and formalize specifications for **Canvas Viewport, Visual Tools, and Interactive Guides** (`DSN-CANVAS`).
2. Migrate and formalize specifications for **Command History, Atomic Undo/Redo, and Dirty Tracking** (`DSN-COMMAND-UNDO`).
3. Translate legacy acceptance criteria from `REQ-DSN1` (Phase 1 canvas navigation, walkbox/hotspot manipulation) and `REQ-DSN3` (Phase 3 drawables, ground pivots, obstacle gizmos, trajectory registry) into atomic, verifiable Features (`F-*`) and Constraints (`*-C-*`).
4. Integrate upcoming requirements from `notes.txt` and `TASK-198` (Foreground layer toggle & 3-tier canvas guide visibility modes: Off, Visible, Active) as planned `DEFINED` features.
5. Compute and pin 5-character SHA-256 hashes (`compute_spec_hash`) for all feature descriptions and constraint rows.
6. Manage this entire SpecSession inside a dedicated git branch (`feat/spec-session-002-migration-group-b`).
7. Validate all specification documents via `poetry run pytest -m spec_compliance`.

---

## II. Requirements & Features Delta

### 1. DSN-CANVAS (`docs/product/specs/dsn/DSN-CANVAS.md`)
- **`F-DSN-CANVAS-001`**: Interactive Scene Viewport and Layer Rendering (`SceneCanvasView`, background/foreground, walkboxes, hotspots, trajectories).
  - `F-DSN-CANVAS-001-C-001`: Continuous zoom and pan centered on cursor position without vertex handle offset drift.
  - `F-DSN-CANVAS-001-C-002`: Foreground layer visibility can be toggled or dimmed independently during editing.
- **`F-DSN-CANVAS-002`**: Y-Axis Inverted Coordinate Transformation (`SceneCanvasView`, coordinate mapping formula).
  - `F-DSN-CANVAS-002-C-001`: Visual items overlay background scenery in exact 1:1 orientation parity with in-game Arcade viewport.
- **`F-DSN-CANVAS-003`**: Direct Walkbox Polygon and Vertex Manipulation (`WalkboxGraphicsItem`, vertex handles, edge split).
  - `F-DSN-CANVAS-003-C-001`: Dragging vertex handles translates coordinates in real time and flags active document as dirty.
  - `F-DSN-CANVAS-003-C-002`: Double-clicking polygon edge inserts a new vertex; selecting a vertex and pressing Delete removes it.
- **`F-DSN-CANVAS-004`**: Interactive Hotspot Outlines and Bounding Box Manipulation (`HotspotGraphicsItem`).
  - `F-DSN-CANVAS-004-C-001`: Dragging body of hotspot moves all vertices and walk-to target synchronously.
  - `F-DSN-CANVAS-004-C-002`: Dragging bounding resize handles updates dimensions of hotspot.
- **`F-DSN-CANVAS-005`**: Static Scenery Drawables, Ground Pivots, and Obstacle Gizmos (`DrawableGraphicsItem`, ground pivot crosshair, obstacle outline).
  - `F-DSN-CANVAS-005-C-001`: Every drawing possesses a unique identifier, with stable default IDs auto-assigned upon loading legacy scenes.
  - `F-DSN-CANVAS-005-C-002`: When `blocks_movement` is true, a hatched obstacle footprint is rendered to visualize pathfinding collision.
- **`F-DSN-CANVAS-006`**: Movement Trajectory Gizmo Registry and Visual Guides (`MovementGizmoRegistry`, `PatrolGizmo`, `EllipseGizmo`, `DefaultSpawnGizmo`).
  - `F-DSN-CANVAS-006-C-001`: Patrol movements render numbered waypoint handles connected by directional line segments.
  - `F-DSN-CANVAS-006-C-002`: Ellipse movements render ground orbital ellipses, elevated orbit rings, and dashed altitude drift limits.
  - `F-DSN-CANVAS-006-C-003`: Unrecognized movement configurations render a safe fallback spawn point gizmo without canvas errors.
- **`F-DSN-CANVAS-007`**: Three-Mode Guide Visibility and Selection-Exclusive Editing (Derived from `notes.txt` and `TASK-198`).
  - `F-DSN-CANVAS-007-C-001`: Mode 1 Off renders pure scene art with zero guides or handles for clean in-game preview.
  - `F-DSN-CANVAS-007-C-002`: Mode 2 Visible renders thin, neutral guide lines without interactive handles or mouse interception.
  - `F-DSN-CANVAS-007-C-003`: Mode 3 Active renders full draggable handles exclusively on the currently selected entity, eliminating event fall-through.

### 2. DSN-COMMAND-UNDO (`docs/product/specs/dsn/DSN-COMMAND-UNDO.md`)
- **`F-DSN-COMMAND-UNDO-001`**: Atomic Command History and Undo/Redo Stack (`QUndoStack`, `DocumentContext`).
  - `F-DSN-COMMAND-UNDO-001-C-001`: Dragging multiple selected vertices must commit exactly one atomic undo command upon mouse release.
  - `F-DSN-COMMAND-UNDO-001-C-002`: Clean undo stack state must synchronize with DocumentContext dirty flag.
- **`F-DSN-COMMAND-UNDO-002`**: Reversible Hotspot Lifecycle and Manipulation Commands (`AddHotspotCommand`, `DeleteHotspotCommand`, `ModifyHotspotCommand`).
  - `F-DSN-COMMAND-UNDO-002-C-001`: Undoing an added hotspot removes it cleanly from DocumentContext and canvas drawing manager.
  - `F-DSN-COMMAND-UNDO-002-C-002`: Redoing an added hotspot restores its exact geometry, actions, and metadata.
- **`F-DSN-COMMAND-UNDO-003`**: Atomic Walkbox Vertex Insertion and Deletion Commands (`InsertVertexCommand`, `DeleteVertexCommand`).
  - `F-DSN-COMMAND-UNDO-003-C-001`: Undoing a vertex deletion restores the vertex at its precise original index and coordinate.
  - `F-DSN-COMMAND-UNDO-003-C-002`: Deleting a vertex is rejected by the command if the resulting polygon would contain fewer than 3 vertices.

---

## III. Decisions & Architectural Alignment

1. **Status Alignment:** In accordance with `DOC-SPC-003-C-01` and `DOC-SPC-003-C-02`:
   - All features and constraints representing established capabilities (Canvas Viewport, Inverted Coordinates, Walkbox manipulation, Hotspot manipulation, Drawables, Gizmo Registry, Undo Stack) are categorized as `DEFINED` with `tested: false`. They will graduate to `IMPLEMENTED` (`tested: true`) in WP-7.5 when matching `@pytest.mark.feature(...)` and `@pytest.mark.constraint(...)` tags are linked to the existing tests.
   - Newly incorporated capabilities (`F-DSN-CANVAS-007` guide visibility modes) are categorized as `DEFINED` with `tested: false` ready for implementation in `TASK-198`.
2. **Deterministic Hashing:** All feature descriptions and constraint rows have their 5-character SHA-256 hashes generated via `scripts.spec_hash.compute_spec_hash`.
3. **Traceability:** Links to `UC-DSN-001`, `ADR-009`, and concrete implementation files are anchored in the document `# References` sections.
4. **Git Branch Discipline:** The session is conducted on dedicated branch `feat/spec-session-002-migration-group-b`.

---

## IV. Affected Specification Documents

- [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
- [docs/product/specs/dsn/DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md)
