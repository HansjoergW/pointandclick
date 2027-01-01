---
id: UG-FW-AUTHOR-INTERACTIONS
title: Hotspots, Action Dispatch & Inventory Items
type: userguide
status: active
description: Authoring guide for static, dynamic, and embedded Hotspots, walk-to-interact routing, prefix action dispatch, Inventory Items, and item-on-hotspot puzzles.
tags: [userguide, framework, content-author, hotspots, inventory, puzzles]
---

# Hotspots, Action Dispatch & Inventory Items

Point-and-click gameplay in PACFramework connects interactive **Hotspot** regions with declarative action payloads and a globally tracked **Inventory Item** database.

---

## 1. Defining Hotspots & Conditional Interactivity

`HotspotModel` supports three placement forms:
1. **Static Polygon Hotspot:** Declared in `scene.hotspots` with a `polygon` (`PixelPolygon`).
2. **Entity-Attached Dynamic Hotspot:** References a moving or animated entity via `target_entity_id` so hit bounds follow the entity.
3. **Embedded Scenery Hotspot:** Declared directly inside a scenery drawable's `hotspot` field.

Key fields on `HotspotModel`:
- `id`: Unique identifier within the scene (invalid definitions raise `HotspotError`).
- `name` / `name_key`: Display label or localization key shown in tooltips.
- `walk_to`: Optional `PixelPoint` where the player walks before interacting.
- `actions`: Mapping of verb/item keys to action payload strings.
- `enabled`: Boolean toggle (defaults to `true`).
- `visible_if`: Optional Ink condition expression.

`SceneManager.get_hotspot_at` checks hotspots in **reverse definition order** (so later/topmost hotspots win) and skips any hotspot where `enabled: false` or `visible_if` evaluates to `false`.

---

## 2. Walk-to-Interact & Click Routing

When the player clicks the scene canvas, `SceneInteractionHandler` routes the click automatically:
- **Hotspot with `walk_to`:** Computes an obstacle-aware A* path to `walk_to` and publishes `HotspotClickedEvent` only when the player arrives (`on_arrival`).
- **Hotspot without `walk_to`:** Publishes `HotspotClickedEvent` immediately without walking.
- **Walkable ground (no hotspot):** Navigates the player directly to the clicked `Point`.

---

## 3. Hotspot Action Resolution & Prefix Dispatch

When no `Inventory Item` is selected, `InteractionCoordinator.resolve_hotspot_action_payload` picks the first matching verb key in priority order:

```text
talk  ->  use  ->  look  ->  walk  ->  (first declared key in hotspot.actions)
```

`HotspotActionRegistry.dispatch` then matches the payload string by **longest-registered prefix first**:

| Prefix | Built-In Behavior | Example |
| :--- | :--- | :--- |
| `cutscene:` | Triggers a declarative Cutscene `ActionList`. | `"cutscene:unlock_tavern_door"` |
| `ink:` | Triggers an Ink dialogue knot/stitch. | `"ink:old_man_talk"` |
| `change_scene:` | Transitions to another Scene (and optional entrance). | `"change_scene:room_tavern"` |
| `audio:` | Plays a sound effect or audio cue. | `"audio:sfx/door_creak.wav"` |
| *(no prefix)* | Falls back to the default dialog handler. | `"A heavy oak door."` |

Every executed action publishes `HotspotInteractedEvent(hotspot_id, action_name)`. Game developers can register custom prefixes via `register_hotspot_action`.

```yaml
hotspots:
  - id: "tavern_door"
    name_key: "hotspots.tavern_door"
    polygon:
      points:
        - [1520, 190]
        - [1680, 190]
        - [1680, 520]
        - [1520, 520]
    walk_to: [1600, 180]
    actions:
      look: "ink:tavern_door_look"
      use: "change_scene:room_tavern"
      use_item_rusty_key: "cutscene:unlock_tavern_door"
```

---

## 4. Inventory Database & Narrative Variable Mapping

Define all collectible **Inventory Items** in `items.yaml` (validated via `InventoryDatabaseModel` and `ItemModel`). Canonical IDs follow `item.<identifier>`:

```yaml
items:
  - id: "item.rusty_key"
    name_key: "items.rusty_key.name"
    description_key: "items.rusty_key.desc"
    icon: "icons/rusty_key.png"
  - id: "item.oil_can"
    name_key: "items.oil_can.name"
    description_key: "items.oil_can.desc"
    icon: "icons/oil_can.png"

combinations:
  - items: ["item.rusty_key", "item.oil_can"]
    action: "ink:oil_the_key"
```

`InventoryManager` guarantees:
- **Uniqueness & Membership:** `add_item` returns `False` for duplicates or unknown IDs; `remove_item`, `has_item`, and `set_items` manage runtime state cleanly. Invalid operations raise `InventoryError`.
- **Localized Metadata:** `get_item_info` resolves localized `name` and `description` via `LocalizationManager`, falling back to raw database strings if absent.
- **Bidirectional Ink Variable Mapping:** `item_id_to_var_name` and `var_name_to_item_id` convert seamlessly between canonical IDs and Ink booleans:
  - `item.rusty_key` ↔ `has_item_rusty_key`

---

## 5. Item-on-Hotspot Puzzles & Fallback Feedback

When the player selects an `Inventory Item` (`ItemSelectedEvent`) and clicks a `Hotspot`, `InteractionCoordinator` searches `hotspot.actions` in exact precedence order (replacing `.` with `_` for `<clean_id>`):

1. `use_item_<id>` (e.g., `use_item_item.rusty_key`)
2. `use_<id>` (e.g., `use_item.rusty_key`)
3. `use_item_<clean_id>` (e.g., `use_item_item_rusty_key`)
4. `use_<clean_id>` (e.g., `use_item_rusty_key`)

- After every attempt (matched or unmatched), `ClearSelectedItemRequestedEvent` is published so the HUD clears the active selection.
- If no key matches, `InteractionCoordinator` plays `AudioConfig.action_failed_sound` (if configured) and publishes `TriggerDialogRequestedEvent` with `PACGameConfig.fallback_use_item_payload`.

---

## 6. Item-on-Item UI Combining & Fallback Feedback

Declare item-on-item recipes under top-level `combinations:` in `items.yaml` (`ItemCombinationModel`: unordered pair of two distinct known item IDs + non-empty `action` payload):

- **Order-Independent Resolution:** `InventoryManager.get_combination_action(item_a=..., item_b=...)` matches `(A, B)` and `(B, A)` symmetrically without duplicate recipes.
- **Inventory Bar Interaction:** When Item `A` is selected in `DefaultInventoryUI`, left-clicking Item `B != A` publishes `ItemCombinedEvent(source_item_id=A, target_item_id=B)` instead of switching selection. Clicking `A` again, right-clicking, or clicking empty bar space deselects `A`.
- **Dispatch & Fallback:** `InteractionCoordinator` subscribes to `ItemCombinedEvent`, always publishes `ClearSelectedItemRequestedEvent`, and either dispatches the matched payload through `HotspotActionRegistry` (`speaker_name=None`) or plays `AudioConfig.action_failed_sound` (if configured) and publishes `TriggerDialogRequestedEvent` with `PACGameConfig.fallback_combine_item_payload` (falling back to `PACGameConfig.fallback_use_item_payload` when `None`).

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-001` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | `HotspotModel` forms, reverse-order hit detection, `enabled`/`visible_if`, and `HotspotError`. |
| `F-FW-INTERACTION-INVENTORY-002` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | Walk-to-interact pathfinding and ground click routing via `SceneInteractionHandler`. |
| `F-FW-INTERACTION-INVENTORY-003` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | Verb priority resolution, `HotspotActionRegistry` prefix dispatch, and `HotspotInteractedEvent`. |
| `F-FW-INTERACTION-INVENTORY-004` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | `InventoryManager`, `ItemModel`, localized metadata, and `item.*` ↔ `has_item_*` mapping. |
| `F-FW-INTERACTION-INVENTORY-005` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | Item-on-hotspot key resolution, selection clearing, and failure sound/dialog fallback. |
| `F-FW-INTERACTION-INVENTORY-007` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | Declarative `combinations:` validation, order-independent lookup, `ItemCombinedEvent` dispatch, and combine fallback feedback. |
| `F-FW-INTERACTION-INVENTORY-008` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | Two-Button LMB/RMB interaction routing, explicit `HotspotClickedEvent.verb` dispatch, and Inventory Item right-click examination (`ItemModel.look_action`). |

---

## Two-Button Interaction Mode & Inventory Item Examination

- **Left-Click (LMB) on a Hotspot:**
  - If an Inventory Item is selected, applies the item (`use_item_<id>` / `use_<id>`).
  - Otherwise in `two_button` mode (default), resolves the primary non-item verb in order `talk` → `use` → `walk` → `look` (fallback) → first remaining non-item key.
- **Right-Click (RMB):**
  - If an Inventory Item is selected, deselects it (`ClearSelectedItemRequestedEvent`) without triggering any Hotspot action.
  - On a Hotspot with no item selected (in `two_button` mode), dispatches `verb="look"` immediately without walking (`walk_to_on_look: false` by default). Missing `look` actions fall back to `gameplay.fallback_look_payload` (or no-op if `None`).
  - On an Inventory Item in `DefaultInventoryUI` with no item selected, dispatches optional `ItemModel.look_action` (e.g. `look_action: ink:inspect_key`) or shows the localized `ItemModel.description` (falling back to `gameplay.fallback_look_payload`).
- **Legacy `single_click` Mode:** Set `gameplay.interaction_mode: single_click` to retain single-button priority auto-resolution (`talk`, `use`, `look`, `walk`) on LMB and RMB deselect-only behavior.
