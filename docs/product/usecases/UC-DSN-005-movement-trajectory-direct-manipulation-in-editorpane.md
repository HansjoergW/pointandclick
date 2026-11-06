---
id: UC-DSN-005
title: Movement Trajectory Direct Manipulation and Wireframe Editing in EditorPane
type: usecase
status: approved
description: "End-to-End Use Case: Direct manipulation of movement trajectories via EditorPane, covering movement subnode selection, waypoint handle interaction, trajectory wireframe rendering, drag-and-drop, keyboard nudging with Shift modifier, and undo/redo selection preservation."
subsystem: pacdesigner
category: CANVAS_GEOMETRY_AND_TOOLS
actor: Game Designer
tags: [pacdesigner, editorpane, movement, patrol, ellipse, trajectory, waypoints, drag, nudge, undo, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py
  test_marker: UC-DSN-005
---

# UC-DSN-005: Movement Trajectory Direct Manipulation and Wireframe Editing in EditorPane

## Metadata
- **Category:** `CANVAS_GEOMETRY_AND_TOOLS`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`

---

## 1. Context & Preconditions
- **Initial Document State:** Scene with a drawing defining dynamic movement (e.g. patrol movement with multiple waypoints or ellipse movement) loaded into `DocumentContext`.
- **Scene Hierarchy Tree:** Scene tree displays the drawing entity node (`<drawing_id>`) with its child component nodes, including `Movement` (`<drawing_id>:movement`).
- **Active Canvas State:** `EditorPane` is active with selection-exclusive overlay enabled (Z=3).

---

## 2. Declarative Workflow Steps (Action-State DSL)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_tree_node` | `node_id="<drawing_id>"` | Parent drawing entity is selected; EditorPane renders solely the ground anchor crosshair; no waypoint editing handles are shown. |
| 2 | `select_tree_node` | `node_id="<drawing_id>:movement"` | Movement child node is selected; EditorPane renders interactive waypoint handles and connecting trajectory wireframe path. |
| 3 | `select_movement_waypoint` | `waypoint_index=0` | Waypoint 0 switches to active/selected handle styling in EditorPane. |
| 4 | `nudge_waypoint_with_keyboard` | `key="Right", count=3` | Waypoint 0 shifts 3px right (1px per keystroke); trajectory wireframe updates synchronously; waypoint 0 remains selected in EditorPane. |
| 5 | `nudge_waypoint_with_keyboard` | `key="Up", shift=True, count=2` | Waypoint 0 shifts 10px up (5px per keystroke with Shift held); waypoint 0 remains selected in EditorPane. |
| 6 | `drag_movement_waypoint` | `waypoint_index=1, delta=(20, -15)` | Waypoint 1 translates by drag delta; upon release, a single atomic QUndoCommand is pushed, trajectory path updates, and waypoint 1 remains selected in EditorPane. |
| 7 | `click_canvas_outside` | `position=(5, 5)` | Waypoint selection is cleared; movement trajectory and drawing remain intact in the scene projection. |
| 8 | `select_tree_node` | `node_id="<drawing_id>:movement"` | Movement node is re-selected; waypoint handles and connecting trajectory wireframe reappear. |
| 9 | `trigger_undo` | `shortcut="Ctrl+Z"` | Waypoint drag move is reverted; waypoint coordinates restore; active selection is preserved in EditorPane and tree. |
| 10 | `trigger_redo` | `shortcut="Ctrl+Shift+Z"` | Waypoint drag move is reapplied; coordinates update; active selection remains intact in EditorPane. |

---

## 3. Boundary & Error Scenarios
- Selecting the parent drawing entity node must never clutter the canvas with waypoint handles or intercept mouse drags intended for entity positioning.
- Movement trajectory wireframes (connecting lines between patrol waypoints and orbital ellipse curve) are rendered directly on EditorPane regardless of whether the passive GuidePane toggle is active.
- Keyboard arrow nudges and mouse drag releases dispatch atomic commands without losing active handle focus or deselecting vertices across CanvasSceneModel projection rebuilds.

