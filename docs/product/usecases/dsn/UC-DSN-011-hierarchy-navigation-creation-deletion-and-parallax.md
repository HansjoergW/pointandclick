---
id: UC-DSN-011
title: hierarchy-navigation-creation-deletion-and-parallax
type: usecase
status: approved
description: "Verify SceneTreeView single-selection sync, composite component sub-nodes, dual-column visibility rules, granular updates, hotspot/drawing/layer creation & deletion, and parallax z-index sorting."
subsystem: pacdesigner
category: SCENE_HIERARCHY_TREE
actor: Game Designer
tags: [usecase, pacdesigner, e2e, hierarchy, tree, parallax]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py
  test_marker: UC-DSN-011
---

# UC-DSN-011: Hierarchy Tree Navigation, Creation, Deletion & Parallax Layers

## Metadata
- **Category:** `SCENE_HIERARCHY_TREE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/dsn/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial Document State:** Sandbox scene loaded with walkbox, hotspots, player, and drawings.
- **Active Selection:** None initially.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Selection Sync, Composite Taxonomy & Clean Labels

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_tree_item` | `item_id="walkbox"` | SingleSelection enforced; inspector displays walkbox; `EditorPane` activates `walkbox_main` handles |
| 2 | `click_empty_canvas_and_tree` | passive canvas then empty tree | Canvas click never steals/clears selection; clicking empty tree clears selection |
| 3 | `inspect_composite_nodes` | Drawing, Player, Entrance nodes | Composite drawing shows only defined component children; clean bare IDs without prefixes/paths |

### Scenario B: Dual-Column Visibility, Auto-Reveal & Granular Updates

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `verify_columns_and_toggles` | Background, Foreground, Drawing, Components | Fixed toggle column widths; Foreground defaults unchecked; component checkboxes match target pane |
| 2 | `toggle_and_select_hidden` | `item_id="walkbox"`, `guide=False` -> select | Unchecked node dims; selecting hidden node auto-enables visibility; Guide toggle leaves GamePane intact |
| 3 | `verify_granular_updates` | edit + undo/redo | `dataChanged` emits without `modelReset`; undo/redo updates tree titles & counts |

### Scenario C: Hotspot, Drawing & Parallax Layer Lifecycle

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `create_hotspot_via_tree_context_menu` | `scenery_hotspots` | Creates centered 4-vertex hotspot with `walk_to` and selects it immediately |
| 2 | `add_and_delete_drawing` | `drawings` context menu + Undo/Redo | `AddDrawingDialog` creates drawing; `Delete Drawing` removes via `QUndoCommand` |
| 3 | `add_sort_and_delete_parallax_layer` | `layers` context menu + `Del` key | `Layers` lists `scenery.layers` sorted by `z_index` with `COL_GAME` toggles; `Del` deletes with Undo/Redo |

---

## 3. Boundary & Error Scenarios
- Clicking empty canvas areas never clears active tree selection.
- Deleting a drawing or parallax layer is cleanly reversible via Undo/Redo.
