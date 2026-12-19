---
id: UG-FW-DEV-SAVEGAME
title: Savegame Persistence, Slots & State Restoration
type: userguide
status: active
description: Python developer guide for SaveGameDataModel, headless atomic SaveGameManager, SaveLoadCoordinator runtime capture/restoration, and companion thumbnails.
tags: [userguide, framework, game-developer, savegame, persistence, thumbnails]
---

# Savegame Persistence, Slots & State Restoration

PACFramework persists complete adventure progress atomically in YAML or JSON and runs completely headlessly so persistence workflows are fast and reliable to test.

---

## 1. Strongly-Typed Save State & Slot Metadata Models

Every save file is validated via Pydantic v2 before mutating runtime state:

- **`SaveMetadataModel`:** `slot_id`, UTC `timestamp`, `playtime_seconds`, `scene_title`, `scene_id`, and optional `thumbnail_file`.
- **`SaveGameDataModel`:** `metadata`, active `scene_id`, `player_position` `(x, y)`, `player_facing`, held `inventory` item IDs, serialized `ink_state` (JSON string or dict), and extensible `custom_data`.

Malformed or incomplete save payloads raise validation errors rather than corrupting live gameplay state.

---

## 2. Headless Slot Management & Atomic Dual-Format Persistence

`SaveGameManager` operates without a display or Arcade window:
- **Slot Operations:** `save_slot`, `load_slot`, `list_slots` (returns `SaveMetadataModel` sorted by timestamp), `slot_exists`, and `delete_slot` (removes both the save file and its companion thumbnail).
- **Custom Path Operations:** `save_to_file` and `load_from_file` support arbitrary paths (also used by `pac preview --state-file`).
- **Dual Format & Atomic Writes:** Transparently reads and writes `.yaml` and `.json`. Writes go to a temporary file followed by an atomic rename so crashes or I/O failures never leave partial/corrupted saves.
- **Typed Exceptions:** Raises `SaveGameError` subclasses (`SaveSlotNotFoundError` for missing slots, `SaveGameCorruptedError` for unreadable or invalid payloads).

---

## 3. Runtime Gameplay State Capture & Restoration

`SaveLoadCoordinator` connects `SaveGameManager` to the `EventBus` (supporting named slots and the default `quicksave` slot via `SaveGameRequestedEvent` and `LoadGameRequestedEvent`):

- **`save_game(slot_id=...)`:** Snapshots `scene_id`, elapsed playtime, `player.position`, `player.current_direction`, `inventory.items`, and `ink_runner.export_state()`, persists via `SaveGameManager`, and publishes `GameSavedEvent`.
- **`load_game(slot_id=...)`:** Immediately stops active music and ambience (`fade_out_sec=0.0`), loads the slot state, publishes `SceneChangeRequestedEvent(target_scene=..., player_pos=...)`, and publishes `GameLoadedEvent(slot_id=..., state=...)` (which restores Ink state in `NarrativeCoordinator`).

```python
from pacframework.core.events import LoadGameRequestedEvent, SaveGameRequestedEvent

context.event_bus.publish(event=SaveGameRequestedEvent(slot_id="slot_1"))
context.event_bus.publish(event=LoadGameRequestedEvent(slot_id="slot_1"))
```

---

## 4. Save/Load Modal Workflow & Companion Screenshot Thumbnails

- Publishing `OpenDialogRequestedEvent` with `DialogType.SAVE` or `DialogType.LOAD` opens `SaveLoadModalUI` in the matching `SaveLoadMode` via `PriorityUIManager` (ignored when `config.gameplay.allow_menu` is `False`, such as in isolated scene preview).
- `capture_thumbnail_bytes` captures the framebuffer and downscales it to a `320x180` PNG thumbnail while temporarily hiding the save modal so the thumbnail shows the live scene.
- In headless mode or when framebuffer capture is unavailable, thumbnail capture degrades gracefully to `None` without aborting the save.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-SAVEGAME-001` | [FW-SAVEGAME](../../../product/specs/fw/FW-SAVEGAME.md) | `SaveMetadataModel` and `SaveGameDataModel` Pydantic schemas and validation. |
| `F-FW-SAVEGAME-002` | [FW-SAVEGAME](../../../product/specs/fw/FW-SAVEGAME.md) | Headless `SaveGameManager`, atomic YAML/JSON writes, slot operations, and `SaveGameError` subclasses. |
| `F-FW-SAVEGAME-003` | [FW-SAVEGAME](../../../product/specs/fw/FW-SAVEGAME.md) | `SaveLoadCoordinator` runtime snapshot/restoration and `EventBus` save/load events. |
| `F-FW-SAVEGAME-004` | [FW-SAVEGAME](../../../product/specs/fw/FW-SAVEGAME.md) | `SaveLoadModalUI` dialog workflow and `320x180` companion thumbnail capture with headless fallback. |
