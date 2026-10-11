---
id: UC-DSN-001
title: Multi-Vertex Selection, Move and Undo in Walkbox
type: usecase
status: approved
description: "End-to-End Use Case: Selecting multiple walkbox vertices, dragging them concurrently, and verifying atomic undo/redo behavior."
subsystem: pacdesigner
category: CANVAS_GEOMETRY_AND_TOOLS
actor: Game Designer
tags: [pacdesigner, canvas, walkbox, multi-selection, drag, undo, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py
  test_marker: UC-DSN-001
---

# UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox

## Metadata
- **Category:** `CANVAS_GEOMETRY_AND_TOOLS`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`

---

## 1. Context & Preconditions
- **Initial Document State:** Scene with an existing 4-point rectangular walkbox `[[10, 10], [100, 10], [100, 100], [10, 100]]` loaded in `DocumentContext`.
- **Active Canvas Tool:** `SelectTool`.
- **Canvas Zoom / Pan:** Default 1:1 view centered on scene.

---

## 2. Declarative Workflow Steps (Action-State DSL)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_walkbox` | None | Walkbox polygon outline is highlighted; vertex handles `[0, 1, 2, 3]` become visible on canvas. |
| 2 | `select_vertices` | `indices=[0, 1]` | Vertex handles 0 and 1 switch to selected visual state; PolygonDetail table highlights rows 0 and 1. |
| 3 | `drag_selection` | `delta_dx=20`, `delta_dy=-15` | Coordinates visually shift during mouse drag. On mouse release: exactly 1 atomic `QUndoCommand` is committed; dirty state becomes `True`. |
| 4 | `verify_geometry` | `points=[[30, 25], [120, 25], [100, 100], [10, 100]]` | `DocumentContext` and canvas polygon item reflect the translated vertices. |
| 5 | `trigger_undo` | `shortcut="Ctrl+Z"` | Vertices 0 and 1 revert to `[10, 10]` and `[100, 10]`; canvas handles and inspector table update cleanly. |
| 6 | `verify_geometry` | `points=[[10, 10], [100, 10], [100, 100], [10, 100]]` | Geometry matches the initial coordinates prior to the drag gesture. |
| 7 | `trigger_redo` | `shortcut="Ctrl+Shift+Z"` | Vertices 0 and 1 re-apply translation to `[30, 25]` and `[120, 25]`. |

---

## 3. Boundary & Error Scenarios
- Releasing the mouse without movement does not push empty commands onto the undo stack.
- Triggering undo while a drag is actively in flight is prevented or safely handled upon mouse release.
