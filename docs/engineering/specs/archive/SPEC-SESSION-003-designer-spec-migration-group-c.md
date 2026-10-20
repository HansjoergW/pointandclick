---
id: SPEC-SESSION-003
session_id: SPEC-SESSION-003
title: "Scene Designer Specification Migration Group C: Hierarchy and Property Inspectors"
type: specification
status: completed
description: "SpecSession for Scene Designer Specification Migration Group C covering DSN-HIERARCHY and DSN-INSPECTOR."
created_at: 2026-10-20
conversation_ids:
  - e7bcd76d-1eb4-4bcd-83a0-9448829fda19
execution_logs_archive: [SPEC-SESSION-003-logs.zip](./SPEC-SESSION-003-logs.zip)
tags: [spec_session, designer, migration, hierarchy, tree_view, inspector, properties, polygon_detail, movement_registry]
---

# SPEC-SESSION-003: Scene Designer Specification Migration Group C

## Metadata
- **Session ID:** `SPEC-SESSION-003`
- **Status:** COMPLETED
- **Conversation ID:** `e7bcd76d-1eb4-4bcd-83a0-9448829fda19`
- **Backlog Reference:** [WP-7.4 in docs/engineering/backlogs/spec_process_introduction_backlog.md](../../backlogs/spec_process_introduction_backlog.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md)
  - [docs/product/specs/dsn/DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md)
- **Source Requirements:**
  - [docs/product/requirements/REQ-DSN1-scene-designer-phase1.md](../../../product/requirements/REQ-DSN1-scene-designer-phase1.md) (`REQ-DSN1-006`, `REQ-DSN1-007`)
  - [docs/product/requirements/REQ-DSN3-scene-designer-phase3.md](../../../product/requirements/REQ-DSN3-scene-designer-phase3.md) (`REQ-DSN3-002`, `REQ-DSN3-005`)
  - [docs/product/architecture/subsystems/scene_designer.md](../../../product/architecture/subsystems/scene_designer.md) (Hierarchy & Inspector architectures)

---

## I. Context & Objectives

The goal of this SpecSession is to execute **Work Package 7.4 (Specification Migration Group C)**:
1. Migrate and formalize specifications for **Scene Hierarchy Tree View and Entity Organization** (`DSN-HIERARCHY`).
2. Migrate and formalize specifications for **Scene Designer Property Inspectors and Contextual Panels** (`DSN-INSPECTOR`).
3. Translate legacy acceptance criteria from `REQ-DSN1` (SceneTreeModel, QTreeView, selection synchronization, basic walkbox/hotspot property inspection) and `REQ-DSN3` (Scenery drawings, ground pivot and obstacle configuration, movement inspector registry, ellipse/patrol sections, polygon detail editing) into atomic, verifiable Features (`F-*`) and Constraints (`*-C-*`).
4. Map planned capabilities (e.g. tree drag-and-drop reordering, individual entity canvas visibility toggles, trajectory display modes) as planned `DEFINED` features/constraints (`tested: false`).
5. Map established behavior to `DEFINED` features/constraints (`tested: false`) with calculated content hashes.
6. Manage this entire SpecSession inside a dedicated git branch (`feat/spec-session-003-migration-group-c`).
7. Validate all specification documents via `poetry run pytest -m spec_compliance`.

---

## II. Requirements & Features Delta

### 1. DSN-HIERARCHY (`docs/product/specs/dsn/DSN-HIERARCHY.md`)
- **`F-DSN-HIERARCHY-001`**: Scene Element Hierarchy Tree Navigation (`SceneTreeModel`, `SceneTreeView`, structural categories).
  - `F-DSN-HIERARCHY-001-C-001`: Tree view categorizes loaded scene elements under structured groups for Scenery, Player & Navigation, and Hotspots.
  - `F-DSN-HIERARCHY-001-C-002`: Selecting a tree node updates the active document selection and highlights the corresponding graphics item on canvas.
  - `F-DSN-HIERARCHY-001-C-003`: Changing selection on the canvas immediately updates and scrolls the current item in the tree view.
- **`F-DSN-HIERARCHY-002`**: Granular Model Updates and Document Synchronization (`_on_hotspot_changed`, `_on_drawing_changed`).
  - `F-DSN-HIERARCHY-002-C-001`: Modifying entity properties emits targeted dataChanged signals without triggering full tree model resets.
  - `F-DSN-HIERARCHY-002-C-002`: Undoing or redoing scene modifications reflects updated titles and entity counts in the hierarchy tree.
- **`F-DSN-HIERARCHY-003`**: Layer and Entity Visibility Toggles in Hierarchy (`Qt.ItemDataRole.CheckStateRole`, individual drawing visibility).
  - `F-DSN-HIERARCHY-003-C-001`: Background and foreground layer nodes provide checkboxes to toggle canvas visibility in real time.
  - `F-DSN-HIERARCHY-003-C-002`: Scenery drawing items support independent visibility toggling to hide or show individual drawables and gizmos.
- **`F-DSN-HIERARCHY-004`**: Scene Entity Hierarchy Drag-and-Drop Reordering (Planned tree reordering).
  - `F-DSN-HIERARCHY-004-C-001`: Dragging drawing or hotspot tree items reorders items in the underlying scene definition.
  - `F-DSN-HIERARCHY-004-C-002`: Reordering operations execute via QUndoCommand to support atomic undo and redo.

### 2. DSN-INSPECTOR (`docs/product/specs/dsn/DSN-INSPECTOR.md`)
- **`F-DSN-INSPECTOR-001`**: Context-Sensitive Property Inspector Container (`InspectorPanel`, dynamic widget switching).
  - `F-DSN-INSPECTOR-001-C-001`: Selection changes in DocumentContext dynamically mount the matching inspector form for Walkbox, Hotspot, or Drawing.
  - `F-DSN-INSPECTOR-001-C-002`: Displays an informative empty placeholder when no editable element is selected.
  - `F-DSN-INSPECTOR-001-C-003`: External document modifications refresh the active inspector form in-place without losing focus.
- **`F-DSN-INSPECTOR-002`**: Walkbox Polygon Inspector and Detail Editing (`WalkboxInspector`, vertex count, adapter binding).
  - `F-DSN-INSPECTOR-002-C-001`: Displays total vertex count and embeds a polygon detail widget bound to WalkboxPolygonAdapter.
  - `F-DSN-INSPECTOR-002-C-002`: Numeric vertex coordinates update the active walkbox model dynamically via undo commands.
- **`F-DSN-INSPECTOR-003`**: Hotspot Property and Interaction Inspector (`HotspotInspector`, name, walk-to, boundary).
  - `F-DSN-INSPECTOR-003-C-001`: Editing hotspot name or localized string key dispatches UpdateHotspotPropertyCommand on commit.
  - `F-DSN-INSPECTOR-003-C-002`: Editing walk-to coordinate spinners updates the hotspot target point with atomic undo support.
  - `F-DSN-INSPECTOR-003-C-003`: Embeds a polygon detail widget for inspecting and modifying custom polygon hotspot boundaries.
- **`F-DSN-INSPECTOR-004`**: Scenery Drawing Property Inspector (`DrawingInspector`, ground offset, obstacles).
  - `F-DSN-INSPECTOR-004-C-001`: Displays drawing ID, type discriminator, asset image path, and game drawbox coordinates.
  - `F-DSN-INSPECTOR-004-C-002`: Editing ground offset updates the visual Y draw offset for depth sorting and ground pivot alignment.
  - `F-DSN-INSPECTOR-004-C-003`: Provides collision toggles and spinboxes for vertical obstacle depth and optional explicit obstacle width.
- **`F-DSN-INSPECTOR-005`**: Extensible Movement Trajectory Inspector Registry (`MovementInspectorRegistry`, `EllipseMovementSection`, `PatrolMovementSection`).
  - `F-DSN-INSPECTOR-005-C-001`: Movement trajectory sections register dynamically by discriminator string without coupling core engine to Qt.
  - `F-DSN-INSPECTOR-005-C-002`: Patrol movement section provides waypoint coordinate editing and traversal mode selection.
  - `F-DSN-INSPECTOR-005-C-003`: Ellipse movement section provides numeric controls for center, horizontal/vertical radii, render offset, and drift limits.
- **`F-DSN-INSPECTOR-006`**: Reusable Polygon Detail Table and Vertex Manipulation (`PolygonDetailWidget`, `PolygonAdapterProtocol`).
  - `F-DSN-INSPECTOR-006-C-001`: Displays vertices in a tabular format with indexed rows and double spinboxes for X and Y coordinates.
  - `F-DSN-INSPECTOR-006-C-002`: In-place coordinate updates preserve active spinbox instances when vertex count is unchanged.
  - `F-DSN-INSPECTOR-006-C-003`: Action buttons allow adding points, deleting points (respecting minimum vertex count), and reordering vertex sequence.
  - `F-DSN-INSPECTOR-006-C-004`: Selecting a vertex on the canvas synchronizes and highlights the corresponding row in the detail table.

---

## III. Decisions & Architectural Alignment
1. **Decoupled Polygon Adapters:** `PolygonDetailWidget` does not interact with concrete `Walkbox` or `Hotspot` models directly. It interacts strictly through `PolygonAdapterProtocol`, allowing identical UI behavior, table editing, and undo command dispatch for both walkbox geometry and hotspot boundaries.
2. **Dynamic Movement Sections:** Inspector sections for movement trajectories are decoupled from `DrawingInspector` via `MovementInspectorRegistry`. Additional trajectory types can be registered without modifying the base inspector layout.
3. **Signal Blocking for Non-Looping Refresh:** All inspector forms utilize signal blocking during `refresh()` to prevent self-triggering command generation loops when external document events update the UI.

---

## IV. Affected Specification Documents
- `docs/product/specs/dsn/DSN-HIERARCHY.md`
- `docs/product/specs/dsn/DSN-INSPECTOR.md`
- `docs/engineering/backlogs/spec_process_introduction_backlog.md`
