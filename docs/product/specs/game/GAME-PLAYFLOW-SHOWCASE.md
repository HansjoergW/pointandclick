---
id: SPEC-GAME-PLAYFLOW-SHOWCASE
context_id: GAME-PLAYFLOW-SHOWCASE
title: "Demo Game Interactions, Inventory, Narrative, Cutscenes, UI & i18n Showcase"
type: specification
status: ACTIVE
description: "Documents how demo_game showcases pacframework hotspots, inventory puzzles, Ink narrative progression, declarative Cutscene ActionLists, built-in HUD/modals, savegames, multilingual i18n, and compliance testing, alongside a summary of unshowcased FW-* capabilities."
last_updated: 2026-11-29
tags: [specification, game, showcase, interactions, inventory, narrative, cutscenes, ui, i18n, savegame]
related_specs:
  - SPEC-FW-INTERACTION-INVENTORY
  - SPEC-FW-NARRATIVE-CUTSCENES
  - SPEC-FW-UI-HUD
  - SPEC-FW-VIEWPORT-CAMERA
  - SPEC-FW-SAVEGAME
  - SPEC-FW-I18N
  - SPEC-GAME-WORLD-SHOWCASE
---

# SPEC-GAME-PLAYFLOW-SHOWCASE: Demo Game Interactions, Inventory, Narrative, Cutscenes, UI & i18n Showcase

## Context

### Scope & Boundaries
- **In Scope:** Observable gameplay-flow showcase capabilities demonstrated by `demo_game/` across scene hotspots (`room_*.yaml`), inventory items (`assets/data/items.yaml`), Ink narrative progression (`assets/story/main_story.ink`), declarative scene cutscenes (`room_street.yaml`), built-in HUD and modal workflows (`DefaultMenuUI`, `DefaultInventoryUI`, `DefaultDialogUI`, `PauseModalUI`, `SaveLoadModalUI`), savegame slots (`saves/`), 4-language i18n catalogs (`assets/data/i18n/`), and game compliance plugin integration (`demo_game/tests/compliance/`), plus an explicit gap summary of unshowcased `FW-*` features.
- **Out of Scope:** Application bootstrap, virtual viewport, parallax scrolling, walkbox geometry, autonomous movement controllers, and spatial audio emitters (`SPEC-GAME-WORLD-SHOWCASE`); generic engine implementation details (`SPEC-FW-*`).

### Narrative Story
> **As a** game developer or player exploring `demo_game`,
> **I want** a concise, playable end-to-end adventure loop demonstrating hotspot actions, inventory puzzles, Ink state/events, choreographed cutscenes, built-in HUD/save-load modals, and live multilingual switching,
> **So that** I can verify how framework gameplay systems compose in practice and immediately see which framework capabilities are not yet showcased.

### Related Specifications
- [SPEC-FW-INTERACTION-INVENTORY](../fw/FW-INTERACTION-INVENTORY.md) — Demonstrated via static and entity-attached hotspots, prefix action dispatch, inventory items, item-on-hotspot puzzle resolution, and fallback feedback.
- [SPEC-FW-NARRATIVE-CUTSCENES](../fw/FW-NARRATIVE-CUTSCENES.md) — Demonstrated via compiled Ink story knots, narrative variable state, `# EVENT:` tags, deferred scene transitions, localized dialogue, and declarative Cutscene ActionLists.
- [SPEC-FW-UI-HUD](../fw/FW-UI-HUD.md) — Demonstrated via edge-hover HUD bars, dialogue box overlay, modal pause, and 10-slot save/load modal wired by `GameEnvironmentBuilder.build_default`.
- [SPEC-FW-VIEWPORT-CAMERA](../fw/FW-VIEWPORT-CAMERA.md) — Demonstrated via cutscene `camera_zoom` and `camera_reset` steps during `talk_to_old_man`.
- [SPEC-FW-SAVEGAME](../fw/FW-SAVEGAME.md) — Demonstrated via quicksave and numbered save slots with thumbnail previews under `demo_game/saves/`.
- [SPEC-FW-I18N](../fw/FW-I18N.md) — Demonstrated via 4-language (`en`, `de`, `es`, `ja`) modular YAML catalogs and runtime language cycling.
- [SPEC-GAME-WORLD-SHOWCASE](./GAME-WORLD-SHOWCASE.md) — Companion showcase specification covering bootstrap, virtual viewport, scenes, parallax layers, walkbox navigation, and spatial audio.

---

## Features

### F-GAME-PLAYFLOW-SHOWCASE-001: Static & Entity-Attached Hotspots and Prefix Action Dispatch
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `fca67`

`demo_game` exercises both static polygon hotspots and drawable-attached hotspots with conditional visibility, routing player clicks through all built-in action prefix dispatchers (`change_scene:`, `ink:`, `cutscene:`, and direct/localized inspection text). Showcases `F-FW-INTERACTION-INVENTORY-001`, `F-FW-INTERACTION-INVENTORY-002`, and `F-FW-INTERACTION-INVENTORY-003`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-PLAYFLOW-SHOWCASE-001-C-001` | Static scene hotspots (`door`, `exit_to_alley`, `exit_to_wide_street`, `trash_can`, `exit_to_street`, `signpost_middle`, `bench_east`) declare explicit `PixelPolygon` hit areas and `walk_to` `PixelPoint` interaction targets. | `IMPLEMENTED` | `true` | `70872` |
| `F-GAME-PLAYFLOW-SHOWCASE-001-C-002` | `room_street` showcases entity-attached hotspots on both a patrolling actor (`old_man`) and a conditional stationary prop (`gem_ring`, gated by `visible_if: '!has_item_gem_ring'`). | `IMPLEMENTED` | `true` | `7b297` |
| `F-GAME-PLAYFLOW-SHOWCASE-001-C-003` | Hotspot actions demonstrate every built-in dispatch prefix: scene transitions (`change_scene:room_alley`, `change_scene:room_wide_street`, `change_scene:room_street`), Ink evaluation (`ink:enter_door`, `ink:unlock_door`, `ink:search_alley`), cutscene execution (`cutscene:talk_to_old_man`, `cutscene:pickup_ring`), and localized or inline `look` inspection text. | `IMPLEMENTED` | `true` | `fc064` |

---

### F-GAME-PLAYFLOW-SHOWCASE-002: Inventory Items, Narrative Synchronization & Item-on-Hotspot Puzzle
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `d8f3a`

The demo adventure implements a classic key-and-door inventory puzzle backed by declarative YAML items, bidirectional Ink ownership flags, targeted `use_item_<id>` matching, and global mismatch fallback feedback. Showcases `F-FW-INTERACTION-INVENTORY-004`, `F-FW-INTERACTION-INVENTORY-005`, and `F-FW-NARRATIVE-CUTSCENES-002`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-PLAYFLOW-SHOWCASE-002-C-001` | `assets/data/items.yaml` defines three canonical `Inventory Item` entries (`item.key`, `item.small_key`, `item.gem_ring`) with localized `name`/`description` keys and icon textures (`key.png`, `small_key.png`, `gem.png`). | `IMPLEMENTED` | `true` | `6ff18` |
| `F-GAME-PLAYFLOW-SHOWCASE-002-C-002` | `main_story.ink` initializes `has_item_small_key = true` (red-herring starting item) and tracks collectible ownership (`has_item_key`, `has_item_gem_ring`) synchronized via `# EVENT: ADD_ITEM(item.key)` and `# EVENT: ADD_ITEM(item.gem_ring)`. | `IMPLEMENTED` | `true` | `3b6ff` |
| `F-GAME-PLAYFLOW-SHOWCASE-002-C-003` | Applying `item.key` to `room_street`'s `door` triggers `use_item_key: ink:unlock_door`, whereas applying any non-matching item (such as `item.small_key` or `item.gem_ring`) falls back to `gameplay.fallback_use_item_payload` (`ink:fallback_use_item`) and plays `action_failed_sound`. | `IMPLEMENTED` | `true` | `359bd` |

---

### F-GAME-PLAYFLOW-SHOWCASE-003: Ink Story Progression, Story Events & Deferred Scene Transitions
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `fb7c5`

All puzzle state and branching dialogue reside in `assets/story/main_story.ink` (zero puzzle state in Python), showcasing conditional Ink knots, built-in `# EVENT:` tags, localized dialogue keys, and deferred room transitions after dialogue dismissal. Showcases `F-FW-NARRATIVE-CUTSCENES-001`, `F-FW-NARRATIVE-CUTSCENES-002`, `F-FW-NARRATIVE-CUTSCENES-003`, and `F-FW-NARRATIVE-CUTSCENES-004`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-PLAYFLOW-SHOWCASE-003-C-001` | `main_story.ink` (compiled to `main_story.json`) defines six knots (`npc_talk`, `search_alley`, `unlock_door`, `enter_door`, `pickup_ring`, `fallback_use_item`) gated by five Ink state variables (`knows_key_location`, `has_item_small_key`, `has_item_key`, `has_item_gem_ring`, `door_unlocked`). | `IMPLEMENTED` | `true` | `6524a` |
| `F-GAME-PLAYFLOW-SHOWCASE-003-C-002` | Story knots showcase three built-in Ink event tags: immediate item grants (`# EVENT: ADD_ITEM(...)`), audio jingle playback (`# EVENT: PLAY_JINGLE(puzzle_solved)`), and deferred scene transition (`# EVENT: CHANGE_SCENE(room_inside)` executed after dialogue dismissal). | `IMPLEMENTED` | `true` | `8bbd8` |
| `F-GAME-PLAYFLOW-SHOWCASE-003-C-003` | Every Ink dialogue output emits a canonical localization key (`dialogue.*`) resolved against `assets/data/i18n/<lang>/dialogues/main_story.yaml` instead of hardcoded prose. | `IMPLEMENTED` | `true` | `f3782` |

---

### F-GAME-PLAYFLOW-SHOWCASE-004: Declarative Cutscene ActionLists & Parallel Choreography
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `b1e39`

`room_street.yaml` showcases declarative `ActionList` cutscene sequences combining relative and absolute actor movement, parallel choreography blocks, synchronized facing, narrative camera zoom, dialogue triggering, and origin restoration. Showcases `F-FW-NARRATIVE-CUTSCENES-005` and `F-FW-VIEWPORT-CAMERA-004`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-PLAYFLOW-SHOWCASE-004-C-001` | `cutscenes.pickup_ring` demonstrates sequential ActionList execution: `walk_to` with `target: relative_entity` (`target_entity_id: gem_ring`, `offset: [25, 0]`), `face_entity` (`direction: left`), and `start_dialog` (`ink:pickup_ring`). | `IMPLEMENTED` | `true` | `00e08` |
| `F-GAME-PLAYFLOW-SHOWCASE-004-C-002` | `cutscenes.talk_to_old_man` demonstrates `parallel` choreography combining simultaneous `walk_to` (`target: absolute`, `store_origin: true`) for `old_man` and `player`, synchronized `face_entity`, `camera_zoom` (`1.4` over `0.8s`), `start_dialog` (`ink:npc_talk`), `camera_reset` (`0.6s`), and parallel `return_to_origin` restoration. | `IMPLEMENTED` | `true` | `0d5ad` |

---

### F-GAME-PLAYFLOW-SHOWCASE-005: Default HUD, Modals, Savegames, Multilingual i18n & Compliance Plugin
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `74cde`

`demo_game` showcases the complete default HUD and modal stack, persistent savegame slots with thumbnails, 4-language live localization switching, and automated `pacframework` pytest compliance verification. Showcases `F-FW-UI-HUD-001`, `F-FW-UI-HUD-002`, `F-FW-UI-HUD-003`, `F-FW-UI-HUD-004`, `F-FW-INTERACTION-INVENTORY-006`, `SPEC-FW-SAVEGAME`, and `SPEC-FW-I18N`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-PLAYFLOW-SHOWCASE-005-C-001` | `demo_game` uses the complete default UI stack (`DefaultMenuUI`, `DefaultInventoryUI`, `DefaultDialogUI`, `PauseModalUI`, `SaveLoadModalUI`) with edge-hover visibility, dialogue suppression, modal gameplay pause, and command-dispatched save/load/pause/quit/language actions. | `IMPLEMENTED` | `true` | `e78f8` |
| `F-GAME-PLAYFLOW-SHOWCASE-005-C-002` | Persistent savegame workflows (`quicksave` plus numbered `slot_01..slot_06` YAML state files paired with `.png` viewport thumbnails under `demo_game/saves/`) demonstrate full runtime state save and restore. | `IMPLEMENTED` | `true` | `a6996` |
| `F-GAME-PLAYFLOW-SHOWCASE-005-C-003` | `assets/data/i18n/i18n_manifest.yaml` configures four languages (`en` default, `de`, `es`, `ja`), each backed by modular YAML catalogs (`ui.yaml`, `items.yaml`, `dialogues/main_story.yaml`, `scenes/street.yaml`, `scenes/alley.yaml`, `scenes/inside.yaml`), and `demo_game/tests/compliance/test_game_compliance.py` activates the `pacframework` compliance pytest plugin (`pac_game_root`, `pac_game_config`). | `IMPLEMENTED` | `true` | `a6184` |

---

## References

### Ref: Playflow Showcase Sources
- Narrative & Inventory: [main.ink](../../../../demo_game/assets/shared/story/main.ink), [items.yaml](../../../../demo_game/assets/shared/inventory/items.yaml)
- Cutscenes & Hotspots: [room_street/scene.yaml](../../../../demo_game/assets/scenes/noir/room_street/scene.yaml), [room_alley/scene.yaml](../../../../demo_game/assets/scenes/noir/room_alley/scene.yaml), [room_wide_street/scene.yaml](../../../../demo_game/assets/scenes/noir/room_wide_street/scene.yaml), [room_inside/scene.yaml](../../../../demo_game/assets/scenes/noir/room_inside/scene.yaml)
- Localization & Compliance: [i18n_manifest.yaml](../../../../demo_game/assets/shared/i18n/i18n_manifest.yaml), [en/ui.yaml](../../../../demo_game/assets/shared/i18n/en/ui.yaml), [test_game_compliance.py](../../../../demo_game/tests/compliance/test_game_compliance.py)

### Ref: Framework Showcase Gap Summary (Not Yet Showcased in `demo_game`)
The following `FW-*` capabilities exist in `pacframework` but are not yet demonstrated in `demo_game/`:
- **Custom UI Overrides & `arcade.gui` Hooks (`F-FW-UI-HUD-005`):** `demo_game` relies exclusively on `GameEnvironmentBuilder.build_default`; no custom `UIElementProtocol` panel or `ArcadeGUIElement` widget is registered.
- **Custom Component Registries & EventBus Subscribers (`F-FW-ENGINE-BOOTSTRAP-005`, `F-FW-ENGINE-BOOTSTRAP-006`, `F-FW-INTERACTION-INVENTORY-003`, `F-FW-NARRATIVE-CUTSCENES-003`):** No game-specific custom drawable type, movement controller, hotspot action prefix, Ink event handler, or external `EventBus` listener is registered.
- **Inventory Item Combination (`F-FW-INTERACTION-INVENTORY-004`):** All three items in `items.yaml` declare `combinable_with: []`; item-on-item combination is not showcased.
- **Extended Cutscene & Ink Event Actions (`F-FW-NARRATIVE-CUTSCENES-003`, `F-FW-NARRATIVE-CUTSCENES-005`):** Cutscene steps beyond `walk_to`/`face_entity`/`camera_zoom`/`camera_reset`/`start_dialog`/`return_to_origin`/`parallel` (such as timed waits or sound/animation steps) and Ink events such as `REMOVE_ITEM` or `PLAY_SFX` are not yet exercised.
- **Complete Localization of Wide-Scene Hotspots & Cutscene Speakers (`SPEC-FW-I18N`):** `signpost_middle` and `bench_east` in `room_wide_street.yaml` use inline German text (no `scenes/wide_street.yaml` catalog), and `talk_to_old_man` sets a literal `speaker: Alter Mann`.
- **Voice Bus Audio Playback (`SPEC-FW-AUDIO`):** `voice_volume: 1.0` is configured in `game_config.yaml`, but no voice-over audio assets are played during dialogue.
