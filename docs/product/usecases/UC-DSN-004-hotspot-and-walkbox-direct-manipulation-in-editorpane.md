---
id: UC-DSN-004
title: Hotspot and Walkbox Direct Manipulation in EditorPane
type: usecase
status: approved
description: "End-to-End Use Case: Direct manipulation of hotspot and walkbox polygons via EditorPane, covering vertex selection, dragging, keyboard nudging, outside-click deselect without label corruption, and undo/redo selection preservation."
subsystem: pacdesigner
category: CANVAS_GEOMETRY_AND_TOOLS
actor: Game Designer
tags: [pacdesigner, editorpane, hotspot, walkbox, direct-manipulation, drag, nudge, undo, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py
  test_marker: UC-DSN-004
---

# UC-DSN-004: Hotspot and Walkbox Direct Manipulation in EditorPane

## Metadata
- **Category:** `CANVAS_GEOMETRY_AND_TOOLS`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`

---

## 1. Context & Preconditions
- **Initial Document State:** Scene with an existing walkbox and at least one polygonal hotspot (`"door"`) loaded in `DocumentContext`.
- **Scene Hierarchy Tree:** Scene tree displays nodes for Walkbox, Hotspots, and Drawings without corrupted or duplicated key postfixes.
- **Active Canvas State:** `EditorPane` is active with selection-exclusive overlay enabled (Z=3).

---

## 2. Declarative Workflow Steps (Action-State DSL)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_tree_node` | `node_id="walkbox"` | Walkbox becomes active selection in EditorPane; polygon outline and vertex handles render visibly. |
| 2 | `select_tree_node` | `node_id="hotspots.door"` | Hotspot "door" is selected; walkbox editing handles disappear; door polygon handles render in EditorPane. |
| 3 | `select_canvas_vertex` | `vertex_index=0` | Vertex handle 0 switches to active/selected handle styling in EditorPane. |
| 4 | `nudge_vertex_with_keyboard` | `key="Right", count=5` | Vertex 0 shifts 5px right; hotspot and scene remain visible; tree label remains clean without duplicate postfixes. |
| 5 | `drag_canvas_vertex` | `vertex_index=1, delta=(10, -10)` | Vertex 1 translates; upon drop, handles remain visible, and vertex 1 remains selected in EditorPane. |
| 6 | `click_canvas_outside` | `position=(5, 5)` | Selection is cleared; hotspot elements remain intact and visible in GuidePane; tree node labels remain uncorrupted. |
| 7 | `select_tree_node` | `node_id="hotspots.door"` | Door hotspot is re-selected; handles reappear. |
| 8 | `trigger_undo` | `shortcut="Ctrl+Z"` | Vertex move is reverted; active selection is preserved in tree and EditorPane. |
| 9 | `trigger_redo` | `shortcut="Ctrl+Shift+Z"` | Vertex move is reapplied; selection remains intact in tree and EditorPane. |

---

## 3. Boundary & Error Scenarios
- Clicking empty canvas space outside any interactive item deselects cleanly without clearing other scene elements from the projection.
- Rapid arrow-key nudging executes commands atomically without dropping EditorPane focus or clearing handles.
- Tree node labels are never formatted multiple times with appended keys or IDs (e.g. `Door (door) (door)`).

