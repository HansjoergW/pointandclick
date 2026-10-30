---
id: UC-DSN-002
title: Independent 3-Pane and Hierarchy Selective Visibility Toggles
type: usecase
status: approved
description: "End-to-End Use Case: Toggling main canvas panes (Game, Guide, Edit) and selective visibility via hierarchy checkboxes across environment, navigation, and drawings."
subsystem: pacdesigner
category: CANVAS_VIEWPORT_AND_HIERARCHY
actor: Game Designer
tags: [pacdesigner, canvas, panes, hierarchy, visibility, guide_pane, game_pane, edit_pane, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py
  test_marker: UC-DSN-002
---

# UC-DSN-002: Independent 3-Pane and Hierarchy Selective Visibility Toggles

## Metadata
- **Category:** `CANVAS_VIEWPORT_AND_HIERARCHY`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`

---

## 1. Context & Preconditions
- **Initial Document State:** Scene with background, foreground, scenery hotspot, player start, walkbox, static obstacle, and a composite drawing entity (with visual, movement, and hotspot aspects) loaded in `DocumentContext`.
- **Default Pane Visibility:** All three main panes (`GamePane`, `GuidePane`, `EditorPane`) are visible (`True`).
- **Hierarchy Columns:** Tree view displays `GamePane` and `GuidePane` checkbox columns alongside entity taxonomy nodes.

---

## 2. Declarative Workflow Steps (Action-State DSL)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `toggle_main_pane` | `pane="game"`, `visible=False` | GamePane items (background, drawings) are hidden; GuidePane wireframes and EditPane handles remain visible. |
| 2 | `toggle_main_pane` | `pane="game"`, `visible=True` | GamePane items are restored to visible state. |
| 3 | `toggle_main_pane` | `pane="guide"`, `visible=False` | GuidePane wireframes (walkbox, trajectories, hotspots) are hidden; GamePane and EditPane remain unaffected. |
| 4 | `toggle_main_pane` | `pane="guide"`, `visible=True` | GuidePane wireframes are restored. |
| 5 | `toggle_main_pane` | `pane="edit"`, `visible=False` | EditPane interactive vertex/drag handles are hidden; GamePane and GuidePane remain visible. |
| 6 | `toggle_main_pane` | `pane="edit"`, `visible=True` | EditPane handles are restored. |
| 7 | `toggle_hierarchy_visibility` | `node="Walkbox"`, `column="guide"`, `checked=False` | Walkbox polygon guide on GuidePane is hidden, while other guide elements remain visible. |
| 8 | `toggle_hierarchy_visibility` | `node="Walkbox"`, `column="guide"`, `checked=True` | Walkbox polygon guide on GuidePane becomes visible again. |
| 9 | `toggle_hierarchy_visibility` | `node="Background"`, `column="game"`, `checked=False` | Background graphics on GamePane are hidden; foreground and drawings remain visible. |
| 10 | `toggle_hierarchy_visibility` | `node="Background"`, `column="game"`, `checked=True` | Background graphics are restored. |
| 11 | `toggle_hierarchy_visibility` | `node="drawing:Visual"`, `column="game"`, `checked=False` | Specific drawing's visual sprite is hidden on GamePane, but its GuidePane movement trajectory remains visible. |
| 12 | `toggle_hierarchy_visibility` | `node="drawing:Movement"`, `column="guide"`, `checked=False` | Specific drawing's trajectory line is hidden on GuidePane, while its GamePane sprite remains visible. |

---

## 3. Boundary & Error Scenarios
- Toggling a pane does not lose or reset entity selection or camera viewport coordinates.
- Selective hierarchy check states persist when toggling the entire master pane off and on.

