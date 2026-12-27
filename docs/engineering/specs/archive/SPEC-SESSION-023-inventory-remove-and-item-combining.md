---
id: SPEC-SESSION-023
title: "Inventory REMOVE_ITEM Ink Event & Item-on-Item UI Combining"
type: general
status: completed
created: 2026-12-27
conversation_id: c91837aa-6637-49ba-8157-8423414c438e
target_specs:
  - SPEC-FW-NARRATIVE-CUTSCENES
  - SPEC-FW-INTERACTION-INVENTORY
  - SPEC-FW-UI-HUD
  - SPEC-FW-TESTING
---

# SPEC-SESSION-023: Inventory REMOVE_ITEM Ink Event & Item-on-Item UI Combining

## 1. Session Goal
Specify built-in `REMOVE_ITEM` Ink event support and end-to-end runtime Inventory Item-on-Item UI combining across `SPEC-FW-NARRATIVE-CUTSCENES`, `SPEC-FW-INTERACTION-INVENTORY`, `SPEC-FW-UI-HUD`, and `SPEC-FW-TESTING`.

## 2. Baseline Context (Current Limitations)
- **`InkEventRegistry` (`src/pacframework/core/registries/ink_event.py`):**
  - Registers `ADD_ITEM` (`_handle_add_item`), which calls `InventoryManager.add_item` and sets `has_item_<id> = True` in `InkRunner`.
  - `InventoryManager.remove_item(item_id=...)` already exists, but no `REMOVE_ITEM` Ink event handler is registered.
- **Inventory Models (`src/pacframework/core/inventory/models.py`):**
  - `ItemModel` currently declares `combinable_with: list[str]`, which is unused at runtime and does not specify combination outcomes/actions.
- **Inventory UI & Coordination (`src/pacframework/presentation/ui/inventory_ui.py`, `src/pacframework/presentation/coordinators/interaction_coordinator.py`):**
  - `DefaultInventoryUI.on_mouse_press` switches selection when clicking a different item instead of emitting an item-on-item combine event.
  - `InteractionCoordinator` only handles `HotspotClickedEvent` (item-on-hotspot), not item-on-item combinations.

## 3. Captured Requirements & Decisions
- **`REMOVE_ITEM` Ink Event (`F-FW-NARRATIVE-CUTSCENES-003-C-003`):**
  - Calls `InventoryManager.remove_item(item_id=event_arg)`, synchronizes `has_item_<id> = False` via `item_id_to_var_name` in `InkRunner` (if declared), and publishes `ClearSelectedItemRequestedEvent`.
  - Idempotent no-op if the item is not currently owned (still syncs narrative variable to `False`).
- **Inventory Bar Combine UX (`F-FW-UI-HUD-004-C-004`):**
  - Classic point-and-click behavior: when Item A is selected and the player left-clicks Item B (`B != A`), `DefaultInventoryUI` always publishes `ItemCombinedEvent(source_item_id=A, target_item_id=B)` instead of switching selection.
  - Clicking Item A again, right-clicking, or clicking empty bar space deselects Item A.
- **Declarative Combination Schema (`F-FW-INTERACTION-INVENTORY-007-C-001`, `C-002`, `C-003`):**
  - Top-level `combinations: list[ItemCombinationModel]` in `items.yaml` (`items: tuple[str, str]`, `action: str`).
  - Order-independent lookup (`(a, b)` matches `(b, a)`), validated at load time (two distinct known item IDs, no duplicate unordered pairs).
  - Unused `ItemModel.combinable_with` is cleanly removed (no legacy shims); during implementation, `F-FW-INTERACTION-INVENTORY-004-C-005` will be updated in lockstep with `test_inventory_manager.py` and `e2e_coverage.yaml`.
  - Matched `action` payloads dispatch through `HotspotActionRegistry` (`ink:`, `cutscene:`, `change_scene:`, `audio:`, or default dialog fallback).
- **Fallback Feedback (`F-FW-INTERACTION-INVENTORY-007-C-004`):**
  - Optional `PACGameConfig.fallback_combine_item_payload: str | None = None` (falls back to `PACGameConfig.fallback_use_item_payload` when `None`), reusing `AudioConfig.action_failed_sound`.
- **Content Validator Integration (`F-FW-TESTING-002-C-005`):**
  - `validate_ink_knots` (`CDE-INK-003-C-01`) and `check_unreferenced_ink_knots` (`ADV-INK-001`) include `ink:<knot>` payloads from `InventoryDatabaseModel.combinations[*].action`.

## 4. Architecture & Documentation Impact Checklist (For Follow-Up Implementation Task)
- `src/pacframework/core/registries/ink_event.py` — add and register `_handle_remove_item` (`REMOVE_ITEM`).
- `src/pacframework/core/inventory/models.py` — add `ItemCombinationModel`, add `combinations` + validators to `InventoryDatabaseModel`, remove unused `ItemModel.combinable_with`.
- `src/pacframework/core/inventory/inventory_manager.py` — store combinations map and add `get_combination_action(item_a=..., item_b=...)`.
- `src/pacframework/core/events/inventory.py` & `__init__.py` — add `ItemCombinedEvent(source_item_id, target_item_id)`.
- `src/pacframework/core/engine/game_config.py` — add optional `fallback_combine_item_payload: str | None = None`.
- `src/pacframework/presentation/ui/inventory_ui.py` — emit `ItemCombinedEvent` when clicking a second item while one is selected.
- `src/pacframework/presentation/coordinators/interaction_coordinator.py` — subscribe to `ItemCombinedEvent`, resolve/dispatch combinations, clear selection, and trigger fallback feedback.
- `src/pacframework/testing/validators_story.py` & `validators_advisories.py` — collect `ink:<knot>` references from `items.yaml` `combinations[*].action`.
- `docs/user/framework/` — document `REMOVE_ITEM` and `items.yaml` `combinations:` syntax.

## 5. Progress Log
- **2026-12-27:** Initialized `SPEC-SESSION-023` on branch `docs/spec-session-023-inventory-remove-and-item-combining`.
- **2026-12-27:** Locked UX, schema, and fallback decisions with user; drafted constraints and feature `F-FW-INTERACTION-INVENTORY-007` across `FW-NARRATIVE-CUTSCENES.md`, `FW-INTERACTION-INVENTORY.md`, `FW-UI-HUD.md`, and `FW-TESTING.md`.
- **2026-12-27:** Completed `/review-spec`: verified `DR-006` and Ubiquitous Language compliance, tightened non-empty `action: str` and `speaker_name=None` contracts on `F-FW-INTERACTION-INVENTORY-007`, updated `last_updated` dates and cross-references, synchronized SHA-256 hashes, and verified 0 spec-compliance errors.
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-023`.
