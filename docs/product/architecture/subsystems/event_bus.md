---
id: ARC-EVENT-BUS
title: Event Bus Subsystem
type: architecture
status: approved
description: Architecture specification for the EventBus, typed event taxonomy, and pub/sub interaction matrix across engine subsystems.
tags: [architecture, subsystem, event-bus, pub-sub, decoupling, events]
---

# Subsystem: EventBus & Inter-Subsystem Communication

## 1. Overview & Motivation

The **EventBus Subsystem** (`pacframework.core.events.bus`) provides the central, typed publish/subscribe message channel of the framework. It eliminates the "God Object" and "Middle Man" anti-patterns in the presentation layer by enforcing loose coupling among **Core Registries**, **Presentation Coordinators**, **UI Sections**, and **Gameplay Views**:

- **Strict Decoupling (`ARC-LAY-009`):** Core logic and action handlers (such as hotspot actions or Ink tags) do not call methods directly on views or presentation facades. Instead, they publish type-safe events.
- **1-to-N Communication:** Multiple subsystems or game-specific extensions can respond to the same event without the publisher needing to know the subscriber.
- **Deterministic, Synchronous Dispatch:** Within the 2D game loop, events execute synchronously in order of priority and registration sequence, avoiding threading races or asynchronous latency.
- **Extensibility:** Developers can define and subscribe custom event classes (`@dataclass(frozen=True, kw_only=True)`) to integrate quests, analytics, achievements, or custom UI overlays modularly.

```mermaid
graph TD
    subgraph Publishers ["Event Publishers"]
        HotspotAction["HotspotActionRegistry"]
        InkEvent["InkEventRegistry"]
        InputAction["InputActionRegistry"]
        UIElements["UI Elements & Dialogs"]
        CoordinatorsPub["Presentation Coordinators"]
    end

    subgraph Bus ["Central Event Bus (core/events/bus.py)"]
        EventBusCore["EventBus.publish(event=...)"]
    end

    subgraph Subscribers ["Event Subscribers"]
        View["PACGameplayView"]
        SceneCoord["SceneTransitionCoordinator"]
        SaveLoadCoord["SaveLoadCoordinator"]
        NarrativeCoord["NarrativeCoordinator"]
        AudioCoord["GameplayAudioCoordinator"]
        SceneSec["SceneSection"]
        InvUI["InventoryUI"]
    end

    Publishers -->|Typed Events| EventBusCore
    EventBusCore -->|Synchronous Dispatch| Subscribers
```

---

## 2. Event Taxonomy

All events in `pacframework` are immutable Python dataclasses with strict keyword-only constructor contracts:

```python
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class MyEvent: ...
```

We distinguish two primary semantic categories:

1. **Request Events (Intentions / Commands):**
   - Express the request for a subsystem to carry out an operation.
   - Naming convention: `*RequestedEvent` (e.g. `SceneChangeRequestedEvent`, `TriggerDialogRequestedEvent`).
   - Fired by core handlers, hotkeys, or UI buttons and consumed by responsible coordinators.
2. **Notification Events (Facts / State Transitions):**
   - Communicate that a state transition occurred or an action concluded.
   - Naming convention: `*Event` (e.g. `SceneChangedEvent`, `GameSavedEvent`, `ItemSelectedEvent`).
   - Notify other subsystems (e.g. mute audio on pause, update cursor on item selection) or trigger custom game hooks.

---

## 3. Publisher-Subscriber Matrix

The following matrix documents inter-subsystem communication across the `EventBus`:

| Publisher *(Rows)* \ Subscriber *(Columns)* | `PACGameplayView` | `SceneTransitionCoordinator` | `SaveLoadCoordinator` | `NarrativeCoordinator` | `GameplayAudioCoordinator` | `SceneSection` | `InventoryUI` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`HotspotActionRegistry`** *(Core)* | | `SceneChangeRequestedEvent` | | `TriggerDialogRequestedEvent` | | | |
| **`InkEventRegistry`** *(Core)* | `CameraZoomRequestedEvent`,<br>`CameraResetRequestedEvent` | `SceneChangeRequestedEvent` | | | | | |
| **`InputActionRegistry`** *(Core/Presentation)* | `TogglePauseRequestedEvent`,<br>`ToggleFullscreenRequestedEvent`,<br>`QuitGameRequestedEvent`,<br>`OpenDialogRequestedEvent` | | | | | `ToggleDebugModeRequestedEvent` | |
| **`InteractionCoordinator`** *(Presentation)* | | `SceneChangeRequestedEvent` | | `TriggerDialogRequestedEvent` | | | `ClearSelectedItemRequestedEvent` |
| **`SaveLoadCoordinator`** *(Presentation)* | | `SceneChangeRequestedEvent` | | | | | |
| **`SceneCommands`** *(Presentation Commands)* | | `SceneChangeRequestedEvent` | | | | | |
| **`SaveLoadCommands`** / **Dialogs** | | | `SaveGameRequestedEvent`,<br>`LoadGameRequestedEvent`,<br>`OpenDialogRequestedEvent` | | | | |
| **`GameplayControlCommands`** | `TogglePauseRequestedEvent`,<br>`ToggleFullscreenRequestedEvent` | | | | | | |
| **`InventoryUI`** *(Presentation UI)* | | | | | | `ItemSelectedEvent` | |
| **`PACGameplayView`** *(Init / Lifecycle)* | | `SceneChangeRequestedEvent` *(Initial)* | | | `PauseStateChangedEvent` | | |
| **`GameEnvironmentBuilder`** *(Wiring/UI)* | `TogglePauseRequestedEvent` | | `SaveGameRequestedEvent`,<br>`LoadGameRequestedEvent`,<br>`OpenDialogRequestedEvent` | | `PauseStateChangedEvent` | | |

---

## 4. Event Catalog

| Event Class | Package | Category | Parameters | Primary Publishers | Primary Subscribers |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SceneChangeRequestedEvent` | `core.events.scene` | Request | `target_scene: str`, `player_pos: tuple[float, float] \| None` | `HotspotActionRegistry`, `InkEventRegistry`, `InteractionCoordinator`, `SaveLoadCoordinator`, `PACGameplayView` | `SceneTransitionCoordinator` |
| `SceneChangedEvent` | `core.events.scene` | Notification | `scene_id: str` | `SceneTransitionCoordinator` | *(Open for Custom Hooks / Audio)* |
| `TriggerDialogRequestedEvent` | `core.events.narrative` | Request | `dialog_payload: str`, `speaker_name: str \| None` | `HotspotActionRegistry`, `InteractionCoordinator` | `NarrativeCoordinator` |
| `CameraZoomRequestedEvent` | `core.events.camera` | Request | `target: str \| None`, `zoom_factor: float`, `duration: float` | `InkEventRegistry` | `PACGameplayView` |
| `CameraResetRequestedEvent` | `core.events.camera` | Request | `duration: float` | `InkEventRegistry` | `PACGameplayView` |
| `TogglePauseRequestedEvent` | `core.events.system` | Request | None | `InputActionRegistry`, `GameplayControlCommands`, Menu UI | `PACGameplayView` |
| `PauseStateChangedEvent` | `core.events.system` | Notification | `is_paused: bool` | `PACGameplayView`, `GameEnvironmentBuilder` | `GameplayAudioCoordinator` |
| `ToggleFullscreenRequestedEvent` | `core.events.system` | Request | None | `InputActionRegistry`, `GameplayControlCommands` | `PACGameplayView` |
| `QuitGameRequestedEvent` | `core.events.system` | Request | None | `InputActionRegistry`, Menu UI | `PACGameplayView` |
| `OpenDialogRequestedEvent` | `core.events.system` | Request | `dialog_type: DialogType` (`SAVE`, `LOAD`, `PAUSE`) | `SaveLoadCommands`, Menu UI | `SaveLoadCoordinator`, `PACGameplayView` |
| `SaveGameRequestedEvent` | `core.events.system` | Request | `slot_id: str` | `SaveLoadCommands`, Save UI Slot Click | `SaveLoadCoordinator` |
| `LoadGameRequestedEvent` | `core.events.system` | Request | `slot_id: str` | `SaveLoadCommands`, Load UI Slot Click | `SaveLoadCoordinator` |
| `GameSavedEvent` | `core.events.system` | Notification | `slot_id: str`, `filepath: Path` | `SaveLoadCoordinator` | *(Open for Custom Hooks)* |
| `GameLoadedEvent` | `core.events.system` | Notification | `slot_id: str`, `state: SaveGameDataModel` | `SaveLoadCoordinator` | `NarrativeCoordinator`, `PACGameplayView`, *(Custom Hooks)* |
| `ToggleDebugModeRequestedEvent` | `core.events.system` | Request | None | `InputActionRegistry` (F1 Shortcut) | `SceneSection` |
| `ItemSelectedEvent` | `core.events.inventory` | Notification | `item_id: str \| None` | `InventoryUI` | `SceneSection` |
| `ClearSelectedItemRequestedEvent` | `core.events.inventory` | Request | None | `InteractionCoordinator` | `InventoryUI` |
| `HotspotInteractedEvent` | `core.events.interaction` | Notification | `hotspot_id: str`, `action_verb: str`, `item_id: str \| None` | `InteractionCoordinator` | *(Open for Custom Hooks)* |

---

## 5. EventBus API & Best Practices

### 5.1 Subscriptions
Subscriptions are registered via `event_bus.subscribe`:

```python
from pacframework.core.events import EventBus, SceneChangeRequestedEvent


def handle_scene_change(*, event: SceneChangeRequestedEvent) -> None:
    print(f"Loading scene: {event.target_scene}")


# Register handler (returns an unsubscribe callable)
unsubscribe = event_bus.subscribe(
    event_type=SceneChangeRequestedEvent,
    handler=handle_scene_change,
    priority=10,  # Higher priority executes first
)

# Unsubscribe when required:
unsubscribe()
```

### 5.2 Publishing
Events are always instantiated with keyword arguments (`kw_only`):

```python
event_bus.publish(
    event=SceneChangeRequestedEvent(
        target_scene="tavern_interior",
        player_pos=(120.0, 80.0),
    )
)
```

### 5.3 Custom Game Events
Games can define custom event dataclasses and publish them across the shared bus:

```python
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class QuestCompletedEvent:
    quest_id: str
    reward_xp: int


# In game code:
event_bus.publish(event=QuestCompletedEvent(quest_id="find_key", reward_xp=100))
```

---

## Two-Button Interaction & Examine Events

- **`HotspotClickedEvent`** (`pacframework.core.events.interaction`): Carries `hotspot: HotspotModel`, `selected_item_id: str | None = None`, and optional `verb: str | None = None` for explicit verb dispatch (e.g. `verb="look"` on RMB in `two_button` mode).
- **`ItemExaminedEvent`** (`pacframework.core.events.inventory`): Emitted with `item_id: str` when right-clicking an Inventory Item in `DefaultInventoryUI` while no item is selected, consumed by `InteractionCoordinator.handle_item_examined`.
