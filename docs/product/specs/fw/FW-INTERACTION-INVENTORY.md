---
id: SPEC-FW-INTERACTION-INVENTORY
context_id: FW-INTERACTION-INVENTORY
title: "Framework Interactions, Hotspots, Inventory & Command Dispatch"
type: specification
status: ACTIVE
description: "Defines scene hotspot detection and conditional visibility, walk-to-interact execution, prefix-based hotspot action dispatch, inventory item management and narrative synchronization, item-on-hotspot workflows, and presentation command dispatch."
last_updated: 2027-01-02
tags: [specification, framework, interactions, hotspots, inventory, commands]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-NAVIGATION-MOVEMENT
  - SPEC-FW-NARRATIVE-CUTSCENES
  - SPEC-FW-UI-HUD
---

# SPEC-FW-INTERACTION-INVENTORY: Framework Interactions, Hotspots, Inventory & Command Dispatch

## Context

### Scope & Boundaries
- **In Scope:** Declarative `HotspotModel` definitions (static polygon, entity-attached dynamic, and embedded scenery hotspots), conditional interactivity (`enabled`, `visible_if`), walk-to-interact routing (`SceneInteractionHandler`), `two_button` and `single_click` interaction modes with explicit verb dispatch (`HotspotClickedEvent.verb`), action payload resolution and prefix-based `HotspotActionRegistry` dispatching (`InteractionCoordinator`), inventory database and runtime state (`InventoryManager`, `ItemModel`, `InventoryStateModel`), canonical `item.<id>` to narrative variable naming, event-driven item selection, item-on-hotspot, item-on-item combination, and inventory item examine (`ItemExaminedEvent`) workflows, and presentation `CommandDispatcher` with built-in `GameCommand` implementations.
- **Out of Scope:** Ink dialogue evaluation and Cutscene ActionList sequencing (`SPEC-FW-NARRATIVE-CUTSCENES`), visual HUD bars, tooltips, and modal dialog rendering (`SPEC-FW-UI-HUD`), walkbox A* pathfinding algorithms (`SPEC-FW-NAVIGATION-MOVEMENT`), and scene asset rendering (`SPEC-FW-SCENE-RENDERING`).

### Narrative Story
> **As a** player exploring a scene and a game developer authoring point-and-click puzzles,
> **I want to** click hotspots to walk and interact, collect and apply Inventory Items to scene objects, and dispatch structured gameplay actions via extensible registries and commands,
> **So that** classic adventure interactions work declaratively with clean feedback and minimal glue code.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Registers `HotspotActionRegistry` and `EventBus` via `GameContextBuilder` and loads item databases via universal YAML/JSON loaders.
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Hosts scenery drawings that carry embedded hotspots and provides active scene entities for dynamic hotspot bounds.
- [SPEC-FW-NAVIGATION-MOVEMENT](./FW-NAVIGATION-MOVEMENT.md) — Executes walk-to-interact pathfinding and obstacle avoidance before invoking arrival callbacks.
- [SPEC-FW-NARRATIVE-CUTSCENES](./FW-NARRATIVE-CUTSCENES.md) — Evaluates `visible_if` story conditions and consumes `TriggerDialogRequestedEvent` and cutscene triggers emitted by hotspot actions.
- [SPEC-FW-UI-HUD](./FW-UI-HUD.md) — Renders inventory slots, hover tooltips, and publishes `ItemSelectedEvent` when players select an Inventory Item.

---

## Features

### F-FW-INTERACTION-INVENTORY-001: Hotspot Detection & Conditional Interactivity
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `b4356`

Scenes expose interactive Hotspot regions defined as static polygons, entity-attached dynamic regions, or embedded scenery hotspots, filtered dynamically by enabled state and narrative conditions.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-001-C-001` | `HotspotModel` defines an interactive region with unique `id`, optional `polygon` (`PixelPolygon`), optional `target_entity_id`, display `name` / `name_key`, optional `walk_to` (`PixelPoint`), `actions` mapping, optional `visible_if` condition, and `enabled` flag (defaulting to `True`). | `IMPLEMENTED` | `true` | `5f134` |
| `F-FW-INTERACTION-INVENTORY-001-C-002` | `SceneManager.get_hotspot_at` evaluates scene hotspots in reverse definition order so topmost hotspots take priority, skipping hotspots where `enabled` is `False` or `visible_if` evaluates to `False`. | `IMPLEMENTED` | `true` | `06a9f` |
| `F-FW-INTERACTION-INVENTORY-001-C-003` | Hit detection supports static polygon hotspots, dynamic hotspots attached to a moving or scenery entity via `target_entity_id`, and embedded hotspots declared directly on scenery drawings. | `IMPLEMENTED` | `true` | `2ecb1` |
| `F-FW-INTERACTION-INVENTORY-001-C-004` | Invalid hotspot definitions or lookup errors raise `HotspotError(EngineError)`. | `IMPLEMENTED` | `true` | `d3bcd` |

---

### F-FW-INTERACTION-INVENTORY-002: Walk-to-Interact & Click Routing
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `2a85a`

Clicking a scene hotspot routes the player character to the hotspot's resolved walk-to target before triggering interaction, while clicking walkable ground outside hotspots moves the player directly.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-002-C-001` | When a clicked hotspot defines a resolved `walk_to` coordinate, `SceneInteractionHandler` navigates the player around active scene obstacles and publishes `HotspotClickedEvent` only via the `on_arrival` callback. | `IMPLEMENTED` | `true` | `b9a48` |
| `F-FW-INTERACTION-INVENTORY-002-C-002` | When a clicked hotspot has no `walk_to` target, `SceneInteractionHandler` publishes `HotspotClickedEvent` immediately without initiating player movement. | `IMPLEMENTED` | `true` | `2b2f6` |
| `F-FW-INTERACTION-INVENTORY-002-C-003` | Clicking a non-hotspot position inside the active scene's Walkbox dispatches player pathfinding toward the clicked `Point` while avoiding active obstacles. | `IMPLEMENTED` | `true` | `c78d2` |

---

### F-FW-INTERACTION-INVENTORY-003: Hotspot Action Resolution & Prefix Registry Dispatch
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `35794`

`InteractionCoordinator` resolves declarative hotspot action payloads and dispatches them through an extensible prefix-based `HotspotActionRegistry` to trigger dialogue, cutscenes, scene transitions, or audio.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-003-C-001` | Without a selected Inventory Item, `InteractionCoordinator.resolve_hotspot_action_payload` selects the first present verb key in priority order (`talk`, `use`, `look`, `walk`), falling back to the first declared entry in `hotspot.actions`. | `IMPLEMENTED` | `true` | `f2f4e` |
| `F-FW-INTERACTION-INVENTORY-003-C-002` | `HotspotActionRegistry.dispatch` matches payload strings by longest-registered prefix first (including built-in `cutscene:`, `ink:`, `change_scene:`, and `audio:` handlers) and falls back to the default dialog handler when no prefix matches. | `IMPLEMENTED` | `true` | `b4594` |
| `F-FW-INTERACTION-INVENTORY-003-C-003` | Game developers can register custom action prefixes via `register_hotspot_action` without modifying framework source code, and every executed hotspot action publishes `HotspotInteractedEvent(hotspot_id, action_name)`. | `IMPLEMENTED` | `true` | `d0632` |
| `F-FW-INTERACTION-INVENTORY-003-C-004` | `HotspotActionRegistry` registers a built-in `pickup:` handler accepting `pickup:item.<id>` or `pickup:item.<id>:<i18n_key>`: executing it calls `InventoryManager.add_item(item_id="item.<id>")`; only when newly added (respecting `DR-003` idempotency) does it synchronize `has_item_<id> = true` in the active Ink story when loaded (`DR-006`), play `AudioConfig.item_pickup_sound` if configured, and when `:<i18n_key>` is provided, publish `TriggerDialogRequestedEvent` with the localized string resolved via `LocalizationManager.t(key=...)`. | `DEFINED` | `false` | `118d2` |

---

### F-FW-INTERACTION-INVENTORY-004: Inventory Database, State & Narrative Variable Mapping
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `2e9fc`

`InventoryManager` loads declarative item definitions from YAML or JSON, tracks unique collected Inventory Items, resolves localized item metadata, and maps canonical item IDs to narrative variables.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-004-C-001` | `InventoryManager` loads and validates item catalogs via `InventoryDatabaseModel` and `ItemModel` from YAML or JSON files, storing item metadata keyed by canonical item ID (`item.<identifier>`). | `IMPLEMENTED` | `true` | `ddf73` |
| `F-FW-INTERACTION-INVENTORY-004-C-002` | `add_item` enforces uniqueness and database membership (returning `False` for duplicates or unknown IDs), `remove_item` removes owned items, `has_item` queries ownership, and `set_items` replaces current inventory state cleanly. | `IMPLEMENTED` | `true` | `df5f1` |
| `F-FW-INTERACTION-INVENTORY-004-C-003` | `get_item_info` returns item metadata with localized `name` and `description` resolved through `LocalizationManager` when configured, falling back to raw keys or database strings. | `IMPLEMENTED` | `true` | `35b45` |
| `F-FW-INTERACTION-INVENTORY-004-C-004` | Naming helpers (`item_id_to_var_name` and `var_name_to_item_id`) convert bidirectionally between canonical `item.<identifier>` IDs and Ink narrative variables (`has_item_<identifier>`). | `IMPLEMENTED` | `true` | `da5f3` |
| `F-FW-INTERACTION-INVENTORY-004-C-005` | `ItemModel` supports declarative `icon` and `name_key` fields, and invalid inventory operations raise `InventoryError(EngineError)`. | `IMPLEMENTED` | `true` | `76f69` |

---

### F-FW-INTERACTION-INVENTORY-005: Item-on-Hotspot Application & Fallback Feedback
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `32c8e`

Players combine a selected Inventory Item with any scene Hotspot through event-driven selection state, matching item-specific action keys or triggering configurable failure feedback.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-005-C-001` | When a hotspot is clicked while an Inventory Item is selected (`ItemSelectedEvent`), `InteractionCoordinator` resolves action keys in order: `use_item_<id>`, `use_<id>`, `use_item_<clean_id>`, and `use_<clean_id>` (replacing `.` with `_`). | `IMPLEMENTED` | `true` | `eb24a` |
| `F-FW-INTERACTION-INVENTORY-005-C-002` | Every item-on-hotspot attempt (whether matched or unmatched) publishes `ClearSelectedItemRequestedEvent` so UI components reset active item selection without direct coupling. | `IMPLEMENTED` | `true` | `18d40` |
| `F-FW-INTERACTION-INVENTORY-005-C-003` | When no item action key matches on the target hotspot, `InteractionCoordinator` plays `AudioConfig.action_failed_sound` if configured and publishes `TriggerDialogRequestedEvent` using `PACGameConfig.fallback_use_item_payload`. | `IMPLEMENTED` | `true` | `3852e` |

---

### F-FW-INTERACTION-INVENTORY-006: Presentation Command Dispatch
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `be9ac`

Presentation-layer actions such as scene changes, pause toggling, fullscreen switching, quitting, and save/load workflows are encapsulated as strongly-typed `GameCommand` objects executed through `CommandDispatcher`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-006-C-001` | `CommandDispatcher` executes any object conforming to the `GameCommand` protocol against a typed `CommandContext`, decoupling UI triggers and input shortcuts from view internals. | `IMPLEMENTED` | `true` | `de400` |
| `F-FW-INTERACTION-INVENTORY-006-C-002` | Built-in presentation commands provide scene navigation (`ChangeSceneCommand`), gameplay control (`TogglePauseCommand`, `ToggleFullscreenCommand`, `QuitGameCommand`), and persistence modal actions (`OpenSaveDialogCommand`, `OpenLoadDialogCommand`, `CloseModalDialogCommand`, `SaveGameCommand`, `LoadGameCommand`). | `IMPLEMENTED` | `true` | `04539` |

---

### F-FW-INTERACTION-INVENTORY-007: Item-on-Item Combination Resolution & Fallback Feedback
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3667e`

Players combine two owned Inventory Items directly in the inventory bar via `ItemCombinedEvent`, resolving order-independent declarative combination rules through `HotspotActionRegistry` or triggering configurable failure feedback.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-007-C-001` | `InventoryDatabaseModel` supports declarative `combinations: list[ItemCombinationModel]` (`items: tuple[str, str]`, non-empty `action: str`) enforcing two distinct known item IDs and unique unordered pairs, replacing the unused `ItemModel.combinable_with` field. | `IMPLEMENTED` | `true` | `77785` |
| `F-FW-INTERACTION-INVENTORY-007-C-002` | `InventoryManager.get_combination_action(item_a=..., item_b=...)` resolves order-independent `InventoryDatabaseModel.combinations` entries (`(a, b)` matches `(b, a)`), returning the configured `action` payload string or `None` when no rule matches. | `IMPLEMENTED` | `true` | `477f2` |
| `F-FW-INTERACTION-INVENTORY-007-C-003` | `InteractionCoordinator` subscribes to `ItemCombinedEvent(source_item_id, target_item_id)`, dispatches a matched combination payload through `HotspotActionRegistry` (`speaker_name=None`), and publishes `ClearSelectedItemRequestedEvent` on every attempt (matched or unmatched). | `IMPLEMENTED` | `true` | `534ac` |
| `F-FW-INTERACTION-INVENTORY-007-C-004` | When no combination rule matches `(source_item_id, target_item_id)`, `InteractionCoordinator` plays `AudioConfig.action_failed_sound` if configured and publishes `TriggerDialogRequestedEvent` (`speaker_name=None`) using `PACGameConfig.fallback_combine_item_payload` (falling back to `PACGameConfig.fallback_use_item_payload` when `None`). | `IMPLEMENTED` | `true` | `a068b` |

---

### F-FW-INTERACTION-INVENTORY-008: Two-Button Interaction Mode, Explicit Verb Dispatch & Inventory Item Examine
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e9005`

In `two_button` interaction mode, players invoke primary Hotspot interactions with Left-Click and examine Hotspots or owned Inventory Items with Right-Click, dispatching explicit verbs through `HotspotClickedEvent`, `ItemExaminedEvent`, and `InteractionCoordinator`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-INTERACTION-INVENTORY-008-C-001` | `HotspotClickedEvent` carries an optional `verb` field (string or `None`, defaulting to `None`); when `verb` is provided and no Inventory Item is selected, `InteractionCoordinator` resolves `hotspot.actions.get(verb)` directly instead of auto-selecting by default priority order, falling back to `GameplayConfig.fallback_look_payload` (or a no-op if `None`) when `verb == "look"` is absent. | `IMPLEMENTED` | `true` | `3da03` |
| `F-FW-INTERACTION-INVENTORY-008-C-002` | In `two_button` mode (`GameplayConfig.interaction_mode == "two_button"`), Left-Click on a Hotspot resolves the primary verb in priority order (`talk`, `use`, `walk`, falling back to `look` only if no higher-priority verb is declared, or the first non-item action key) when no Inventory Item is selected, and applies the selected Inventory Item when one is active. | `IMPLEMENTED` | `true` | `4ec24` |
| `F-FW-INTERACTION-INVENTORY-008-C-003` | In `two_button` mode, Right-Click while an Inventory Item is selected publishes `ClearSelectedItemRequestedEvent` without triggering any Hotspot action; when no Inventory Item is selected, Right-Click on a Hotspot dispatches `verb="look"` (respecting `GameplayConfig.walk_to_on_look`, defaulting to `False` so `look` executes immediately without walking to `hotspot.walk_to`). | `IMPLEMENTED` | `true` | `4440d` |
| `F-FW-INTERACTION-INVENTORY-008-C-004` | In `single_click` mode (`GameplayConfig.interaction_mode == "single_click"`), Left-Click retains legacy priority auto-resolution (`talk`, `use`, `look`, `walk`) with `verb=None` and Right-Click only clears an active Inventory Item selection. | `IMPLEMENTED` | `true` | `681aa` |
| `F-FW-INTERACTION-INVENTORY-008-C-005` | Right-clicking an Inventory Item in `DefaultInventoryUI` while no Inventory Item is selected publishes `ItemExaminedEvent(item_id=...)`; `InteractionCoordinator` handles `ItemExaminedEvent` by dispatching optional `ItemModel.look_action` via `HotspotActionRegistry` (`speaker_name=None`) or publishing `TriggerDialogRequestedEvent` with the localized `ItemModel.description` (or `fallback_look_payload` when description is empty). | `IMPLEMENTED` | `true` | `b06fb` |
| `F-FW-INTERACTION-INVENTORY-008-C-006` | `get` is a first-class standard Hotspot verb following `DR-002` walk-to-interact semantics: in `two_button` mode, Left-Click resolves primary verbs in priority order (`talk`, `get`, `use`, `walk`, falling back to `look` or the first non-item action key); in `single_click` mode, priority auto-resolution follows (`talk`, `get`, `use`, `look`, `walk`). | `DEFINED` | `false` | `07e55` |

---

## References

### Ref: Subsystem Architecture & Implementation
- [Interactions & Hotspots Subsystem](../../architecture/subsystems/interactions_and_hotspots.md)
- [UI & Inventory Subsystem](../../architecture/subsystems/ui_and_inventory.md)
- Implementation: `src/pacframework/core/interactions/models.py`, `src/pacframework/core/inventory/`, `src/pacframework/core/registries/hotspot_action.py`, `src/pacframework/presentation/interactions/scene_interaction_handler.py`, `src/pacframework/presentation/coordinators/interaction_coordinator.py`, `src/pacframework/presentation/commands/`
