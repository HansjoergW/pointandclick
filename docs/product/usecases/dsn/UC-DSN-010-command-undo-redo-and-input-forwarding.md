---
id: UC-DSN-010
title: command-undo-redo-and-input-forwarding
type: usecase
status: approved
description: "Verify reversible hotspot add/undo/redo commands, atomic walkbox vertex deletion & minimum-3-vertex guard, and window-level Ctrl+Z/Ctrl+Y/Ctrl+Shift+Z shortcut forwarding from focused inspector fields."
subsystem: pacdesigner
category: UNDO_REDO_COMMANDS
actor: Game Designer
tags: [usecase, pacdesigner, e2e, undo, redo, commands, shortcuts]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_command_undo_and_forwarding.py
  test_marker: UC-DSN-010
---

# UC-DSN-010: Command Undo/Redo and Input Shortcut Forwarding

## Metadata
- **Category:** `UNDO_REDO_COMMANDS`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/dsn/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial Document State:** Sandbox scene (`room_test.yaml`) loaded with a 4-vertex walkbox and `MainWindow` holding `UndoRedoShortcutFilter`.
- **Active Selection:** None (Scenario A & B) or Walkbox selected with active `InspectorPanel` input field (Scenario C).

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Reversible Hotspot Lifecycle Commands

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `add_hotspot_via_command` | `hotspot_id="hs_cmd_test"` | Hotspot appears in `DocumentContext.scene.hotspots` and `CanvasSceneModel` |
| 2 | `undo` | `QUndoStack.undo()` | Hotspot is cleanly removed from both `DocumentContext` and `CanvasSceneModel` |
| 3 | `redo` | `QUndoStack.redo()` | Hotspot is restored with exact polygon geometry, actions, and metadata |

### Scenario B: Atomic Walkbox Vertex Deletion & Minimum Polygon Guard

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `delete_walkbox_vertex` | `index=1` (4 -> 3 vertices) | Vertex at index 1 is removed from walkbox |
| 2 | `undo` | `QUndoStack.undo()` | Deleted vertex is restored at exact original index 1 and coordinate |
| 3 | `delete_walkbox_vertex_below_min` | `index=1` then `index=0` (3 -> 2) | Deleting below 3 vertices is rejected; walkbox retains 3 vertices |

### Scenario C: Window-Level Undo/Redo Forwarding from Focused Inspector Editors

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_walkbox` & `drag_selection` | `dx=12` | Walkbox moves and `InspectorPanel` displays coordinate spinboxes |
| 2 | `trigger_undo_shortcut_in_inspector` | `Ctrl+Z` while spinbox focused | `DocumentContext` undo executes immediately without focus loss |
| 3 | `trigger_undo_shortcut_in_inspector` | `Ctrl+Y` / `Ctrl+Shift+Z` while spinbox focused | `DocumentContext` redo executes immediately without focus loss |

---

## 3. Boundary & Error Scenarios
- Attempting `DeleteVertexCommand` on a 3-vertex polygon does not corrupt polygon topology or leave less than 3 vertices.
