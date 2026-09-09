---
id: PRD-EVENT-BUS-AND-EXTENSIBILITY
title: Event System & Extensibility Feature Specification
type: prd
status: approved
description: Comprehensive feature documentation for the EventBus, typed event taxonomy (Request and Notification events), and developer extensibility guide in pacframework.
tags: [product, feature, events, event-bus, pub-sub, extensibility, plugins, api]
---

# Feature Specification: EventBus Subsystem & Framework Extensibility

## 1. Overview & Purpose

The `pacframework` provides a decoupled, strongly-typed **Event System** powered by a central `EventBus`. This system serves two primary functions:
1. **Internal Subsystem Communication:** Eliminates tight coupling and "Middle Man" forwarding methods across presentation views, coordinators, and UI widgets.
2. **Framework Extensibility (Game Developer API):** Allows game developers to listen to engine events (e.g. saves, scene transitions, item interactions) or dispatch custom gameplay events without subclassing or modifying engine code.

---

## 2. Event Taxonomy

Events in `pacframework` are immutable Python dataclasses (`frozen=True, kw_only=True`). They are organized into two standard patterns plus user extensions:

```mermaid
graph TD
    subgraph EventClassification ["Event Taxonomy"]
        RequestEvents["Request Events (Intentions / 'Please do X')"]
        NotificationEvents["Notification Events (Facts / 'X happened')"]
        UserEvents["Custom Domain Events (User Game Logic)"]
    end

    UI["UI Widgets / Hotkeys / Cutscenes"] -->|publish| RequestEvents
    RequestEvents -->|handled by| Coordinators["Coordinators / Subsystems"]
    Coordinators -->|publish| NotificationEvents
    NotificationEvents -->|observed by| Observers["Audio, HUD, SaveHooks, Analytics"]
    GameDev["Game Developer Scripts"] -->|publish / subscribe| UserEvents
```

### 2.1 Standard Request Events (`pacframework.presentation.events`)

Request events represent an intention to trigger an operation:

| Event Class | Attributes | Target Handler | Description |
| :--- | :--- | :--- | :--- |
| `SceneChangeRequestedEvent` | `scene_id: str`, `target_entrance_id: str \| None = None` | `SceneTransitionCoordinator` | Request switching to a new scene. |
| `SaveGameRequestedEvent` | `slot_id: str = "quicksave"` | `SaveLoadCoordinator` | Request serializing game state to a save slot. |
| `LoadGameRequestedEvent` | `slot_id: str = "quicksave"` | `SaveLoadCoordinator` | Request restoring state from a save slot. |
| `OpenDialogRequestedEvent` | `dialog_type: DialogType` (`SAVE`, `LOAD`, `PAUSE`, `SETTINGS`) | `SaveLoadCoordinator` / UI Manager | Request opening a modal system dialog. |
| `TogglePauseRequestedEvent` | *(none)* | `PACGameplayView` / UI Manager | Request toggling gameplay pause. |
| `QuitGameRequestedEvent` | *(none)* | `PACGameplayView` | Request closing the game window. |

### 2.2 Standard Notification Events (`pacframework.presentation.events`)

Notification events broadcast that an engine action has completed or state has changed:

| Event Class | Attributes | Emitted When | Typical Observers |
| :--- | :--- | :--- | :--- |
| `SceneChangedEvent` | `old_scene_id: str \| None`, `new_scene_id: str` | A scene finishes loading and player spawns. | AudioCoordinator (BGM), Camera, HUD, Minimap. |
| `GameSavedEvent` | `slot_id: str`, `filepath: Path` | Game state persistence is successfully complete. | UI toast notifications, custom user save hooks. |
| `GameLoadedEvent` | `slot_id: str` | Game state restoration is fully applied. | Custom quest state reset, audio manager reset. |
| `PauseStateChangedEvent` | `is_paused: bool` | Pause overlay is opened or closed. | AudioCoordinator (mute/unmute master bus), animations. |
| `HotspotInteractedEvent` | `hotspot_id: str`, `action_name: str` | Player triggers a hotspot interaction. | Narrative journal, achievement tracker. |

---

## 3. Developer Extensibility Guide

### 3.1 Subscribing to Framework Events

Game developers can hook into engine lifecycle events anywhere in their game setup or custom systems:

```python
from pacframework.presentation.events import EventBus, GameSavedEvent, SceneChangedEvent

def on_game_saved(event: GameSavedEvent) -> None:
    print(f"Game saved to {event.slot_id} at {event.filepath}!")
    # Example: Sync custom quest state or write cloud save

def on_scene_changed(event: SceneChangedEvent) -> None:
    print(f"Player entered {event.new_scene_id}")

# Register listeners with the EventBus:
event_bus.subscribe(GameSavedEvent, on_game_saved)
event_bus.subscribe(SceneChangedEvent, on_scene_changed)
```

### 3.2 Defining & Publishing Custom Game Events

Game developers can create domain-specific events without altering framework internals:

```python
from dataclasses import dataclass
from pacframework.presentation.events import EventBus

@dataclass(frozen=True, kw_only=True)
class QuestCompletedEvent:
    quest_id: str
    reward_item_id: str
    experience_points: int

# Custom listener:
def handle_quest_reward(event: QuestCompletedEvent) -> None:
    print(f"Awarding {event.reward_item_id} for completing {event.quest_id}")

event_bus.subscribe(QuestCompletedEvent, handle_quest_reward)

# Trigger anywhere in game logic or Ink callbacks:
event_bus.publish(QuestCompletedEvent(
    quest_id="find_brass_key",
    reward_item_id="brass_key",
    experience_points=100,
))
```

### 3.3 Priority & Unsubscribing

Handlers can be registered with a priority (`priority: int = 0`) where higher priority handlers execute first:

```python
# Returns an unsubscribe callback for easy lifecycle teardown:
unsubscribe = event_bus.subscribe(SceneChangedEvent, on_scene_changed, priority=10)

# Later (e.g. on teardown):
unsubscribe()
```

---

## 4. Architectural Benefits

1. **Zero Pass-Through Methods on `PACGameplayView`:** The View is freed from handling `save_game`, `load_game`, `open_save_dialog`, `change_scene`, etc.
2. **Pluggable Architecture:** Mods, DLCs, or game-specific systems (Quest Log, Minimap, Achievements, Analytics) can attach to the engine without touching framework sources.
3. **Decoupled UI Layer:** UI elements (whether built with `arcade.gui` or custom canvas overlays) merely publish request events to the `EventBus` and do not require references to the View or Coordinators.
