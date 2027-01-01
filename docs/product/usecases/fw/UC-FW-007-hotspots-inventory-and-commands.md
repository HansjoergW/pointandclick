---
id: UC-FW-007
title: Hotspot Priority, Inventory Pickup, Item-On-Hotspot & Built-In Commands
type: usecase
status: approved
description: "Player picks up a conditional collectible item, uses both an incorrect and a matching inventory item on a locked door hotspot (verifying selection reset), and dispatches built-in presentation commands."
subsystem: pacframework
category: INTERACTION_AND_INVENTORY
actor: Player
tags: [usecase, pacframework, e2e, player, hotspot, inventory, commands]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py
  test_marker: UC-FW-007
---

# UC-FW-007: Hotspot Priority, Inventory Pickup, Item-On-Hotspot & Built-In Commands

## Metadata
- **Category:** `INTERACTION_AND_INVENTORY`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox loaded at `scene_primary` with `initial_items=["key_secondary"]`, `pickup_hotspot` (`visible_if: "!has_item_collectible"`), and `door_primary` (`use_item_key_primary`).
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Wrong Item vs. Matching Item on Hotspot & Selection Reset

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_inventory_item` | `item_id=key_secondary` | `DefaultInventoryUI` marks `key_secondary` as selected. |
| 2 | `click_hotspot` | `hotspot_id=door_primary` | Player walks to `door_primary`, refusal dialogue activates, and active item selection clears automatically (`ClearSelectedItemRequestedEvent`). |
| 3 | `dismiss_dialog` | — | Modal dialogue closes and gameplay input resumes. |
| 4 | `click_hotspot` | `hotspot_id=pickup_hotspot` | Player collects item, inventory updates, and `pickup_hotspot` becomes invisible (`visible_if` flips to `False`). |

### Scenario B: Built-In Command Dispatch

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `dispatch_command` | `TogglePauseCommand` | Gameplay pause state toggles cleanly without mutating scene state. |

### Scenario C: Inventory Item-on-Item UI Combining & Fallback Feedback

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `select_inventory_item` | `item_id=key_primary` then `item_id=item.token` | `DefaultInventoryUI` publishes `ItemCombinedEvent`, `InteractionCoordinator` dispatches matched `combinations` payload via `HotspotActionRegistry`, and selection resets (`ClearSelectedItemRequestedEvent`). |
| 2 | `select_inventory_item` | `item_id=item.token` then `item_id=key_primary` | Order-independent lookup resolves the same combination symmetrically and clears selection. |
| 3 | `select_inventory_item` | `item_id=key_primary` then `item_id=key_secondary` | Unmatched pair clears selection, plays `action_failed_sound` if configured, and triggers fallback combine/use dialog. |

### Scenario D: Two-Button Interaction Mode & Inventory Item Examine

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `right_click_hotspot` | `hotspot_id=two_btn_desk` (`walk_to_on_look=False`) | Dispatches `verb="look"` immediately without walking to `walk_to`; shows look dialogue. |
| 2 | `right_click_hotspot` | `hotspot_id=no_look_crate` | Missing `look` action falls back to `GameplayConfig.fallback_look_payload`. |
| 3 | `click_hotspot` | `hotspot_id=two_btn_desk` | Left-click walks and dispatches primary verb (`use`). |
| 4 | `select_inventory_item` / `right_click_hotspot` | `item_id=key_primary` | Right-click clears active item selection without triggering any hotspot action. |
| 5 | `ui.right_click_inventory_item` | `item_id=item.magnifier`, `key_primary` | Publishes `ItemExaminedEvent`; dispatches `ItemModel.look_action` or localized `description`. |
| 6 | `right_click_hotspot` (`single_click` mode) | `hotspot_id=two_btn_desk` | Retains legacy RMB deselect-only behavior without triggering `look`. |

---

## 3. Boundary & Error Scenarios
- Attempting to add a duplicate or unknown item ID to inventory returns `False` without corrupting inventory state.
- Disabled hotspots (`enabled: false`) or hidden hotspots (`visible_if` false) are skipped during hit-testing even when overlapping active hotspots.
