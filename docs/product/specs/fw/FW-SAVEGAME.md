---
id: SPEC-FW-SAVEGAME
context_id: FW-SAVEGAME
title: "Framework Savegame Persistence, Slots & State Restoration"
type: specification
status: ACTIVE
description: "Defines strongly-typed savegame and slot metadata models, headless atomic YAML/JSON persistence, runtime gameplay state capture and restoration, and companion screenshot thumbnails."
last_updated: 2026-11-29
tags: [specification, framework, savegame, persistence, serialization, slots]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-AUDIO
  - SPEC-FW-SCENE-RENDERING
---

# SPEC-FW-SAVEGAME: Framework Savegame Persistence, Slots & State Restoration

## Context

### Scope & Boundaries
- **In Scope:** Pydantic savegame payload and metadata models (`SaveGameDataModel`, `SaveMetadataModel`), headless slot and file persistence (`SaveGameManager`) with atomic writes and YAML/JSON support, runtime state capture and restoration via `SaveLoadCoordinator` and `EventBus`, and companion `320x180` PNG screenshot thumbnail capture.
- **Out of Scope:** Declarative engine configuration (`SPEC-FW-ENGINE-BOOTSTRAP`), audio track playback internals (`SPEC-FW-AUDIO`), scene rendering internals (`SPEC-FW-SCENE-RENDERING`), and UI widget styling or Ink narrative execution internals.

### Narrative Story
> **As a** player or game developer using `pacframework`,
> **I want to** save and restore full adventure progress (active scene, player position and facing, inventory items, Ink story state, playtime, and scene thumbnail) across named slots safely and atomically,
> **So that** players can resume seamlessly at any time without risk of corrupted save files and developers can test persistence headlessly.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Supplies `EventBus` save/load events (`SaveGameRequestedEvent`, `LoadGameRequestedEvent`, `GameSavedEvent`, `GameLoadedEvent`, `OpenDialogRequestedEvent`) and `GameplayConfig.allow_menu`.
- [SPEC-FW-AUDIO](./FW-AUDIO.md) — Active music and ambience are stopped before loading a saved state so the restored scene initializes clean audio.
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Restores the active scene and player spawn position via `SceneChangeRequestedEvent`.

---

## Features

### F-FW-SAVEGAME-001: Strongly-Typed Save State & Slot Metadata Models
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `92244`

Savegame files and slot headers are modeled as validated Pydantic schemas capturing both display metadata and complete gameplay state.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SAVEGAME-001-C-001` | `SaveMetadataModel` records `slot_id`, UTC `timestamp`, `playtime_seconds`, `scene_title`, `scene_id`, and optional `thumbnail_file`. | `IMPLEMENTED` | `true` | `2ab3b` |
| `F-FW-SAVEGAME-001-C-002` | `SaveGameDataModel` captures `metadata`, active `scene_id`, `player_position` `(x, y)`, `player_facing`, held `inventory` item identifiers, serialized `ink_state` (JSON string or dict), and extensible `custom_data`. | `IMPLEMENTED` | `true` | `93546` |
| `F-FW-SAVEGAME-001-C-003` | Loading a save file validates the payload against `SaveGameDataModel`, raising validation errors on malformed or incomplete data rather than corrupting runtime state. | `IMPLEMENTED` | `true` | `f5e1f` |

---

### F-FW-SAVEGAME-002: Headless Slot Management & Atomic Dual-Format Persistence
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `85189`

`SaveGameManager` manages named save slots and arbitrary file paths headlessly with atomic disk writes and dual YAML/JSON support.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SAVEGAME-002-C-001` | `SaveGameManager` operates headlessly without requiring an active display or Arcade window, supporting slot operations (`save_slot`, `load_slot`, `list_slots`, `slot_exists`, `delete_slot`) and custom path operations (`save_to_file`, `load_from_file`). | `IMPLEMENTED` | `true` | `99174` |
| `F-FW-SAVEGAME-002-C-002` | Supports both YAML (`.yaml`) and JSON (`.json`) serialization formats transparently when reading and writing savegame files. | `IMPLEMENTED` | `true` | `0e3c5` |
| `F-FW-SAVEGAME-002-C-003` | Save writes are performed atomically via temporary files and atomic rename so crashes or I/O failures never leave corrupted or partial save files in the save directory. | `IMPLEMENTED` | `true` | `17428` |
| `F-FW-SAVEGAME-002-C-004` | `list_slots()` discovers existing save slots and returns `SaveMetadataModel` entries sorted by timestamp, while `delete_slot()` removes both the savegame file and its companion thumbnail. | `IMPLEMENTED` | `true` | `45b83` |
| `F-FW-SAVEGAME-002-C-005` | Savegame persistence errors raise typed `EngineError` subclasses (`SaveGameError` base, `SaveSlotNotFoundError` for missing slots, and `SaveGameCorruptedError` for unreadable or invalid payloads). | `IMPLEMENTED` | `true` | `952a4` |

---

### F-FW-SAVEGAME-003: Runtime Gameplay State Capture & Restoration
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `fec20`

`SaveLoadCoordinator` snapshots live gameplay state into save slots and restores saved state across scenes, player coordinates, inventory, and Ink narrative state via `EventBus`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SAVEGAME-003-C-001` | `SaveLoadCoordinator.save_game(slot_id=...)` captures current `scene_id`, elapsed playtime, `player.position`, `player.current_direction`, `inventory.items`, and `ink_runner.export_state()`, persists via `SaveGameManager`, and publishes `GameSavedEvent`. | `IMPLEMENTED` | `true` | `abad9` |
| `F-FW-SAVEGAME-003-C-002` | `SaveLoadCoordinator.load_game(slot_id=...)` immediately stops active music and ambience (`fade_out_sec=0.0`), loads the slot state, publishes `SceneChangeRequestedEvent(target_scene=..., player_pos=...)`, and publishes `GameLoadedEvent(slot_id=..., state=...)`. | `IMPLEMENTED` | `true` | `60f43` |
| `F-FW-SAVEGAME-003-C-003` | Responds to `SaveGameRequestedEvent` and `LoadGameRequestedEvent` on `EventBus`, supporting named slots as well as the default `quicksave` slot. | `IMPLEMENTED` | `true` | `edc15` |

---

### F-FW-SAVEGAME-004: Save/Load Modal Workflow & Companion Screenshot Thumbnails
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `084f7`

Interactive save/load dialogs open on demand when menus are permitted and capture downscaled scene thumbnails without obstructing the screenshot with modal UI overlays.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SAVEGAME-004-C-001` | `OpenDialogRequestedEvent` with `DialogType.SAVE` or `DialogType.LOAD` opens `SaveLoadModalUI` in the corresponding `SaveLoadMode` via `PriorityUIManager`, and is ignored when `config.gameplay.allow_menu` is `False`. | `IMPLEMENTED` | `true` | `71e87` |
| `F-FW-SAVEGAME-004-C-002` | Captures the current framebuffer and downscales it to a `320x180` PNG thumbnail (`capture_thumbnail_bytes`), temporarily hiding the save modal during capture so the saved image depicts the live scene. | `IMPLEMENTED` | `true` | `509f0` |
| `F-FW-SAVEGAME-004-C-003` | When running headless or when framebuffer capture is unavailable, thumbnail capture degrades gracefully to `None` without aborting the save operation. | `IMPLEMENTED` | `true` | `f6cd0` |

---

## References

### Ref: Subsystem Architecture
- [Save and Load Game Persistence Subsystem](../../architecture/subsystems/save_and_load.md)
