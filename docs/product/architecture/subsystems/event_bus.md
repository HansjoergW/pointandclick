---
id: ARC-EVENT-BUS
title: Event Bus Subsystem
type: architecture
status: approved
description: Architecture specification for the EventBus, typed event taxonomy, and pub/sub interaction matrix across engine subsystems.
tags: [architecture, subsystem, event-bus, pub-sub, decoupling, events]
---

# Subsystem: EventBus & Inter-Subsystem Communication

## 1. Überblick & Motivation

Das **EventBus Subsystem** (`pacframework.core.events.bus`) stellt den zentralen, typisierten Publish/Subscribe-Kanal des Frameworks bereit. Es löst das "God Object"- und "Middle Man"-Antipattern in der Presentation-Schicht auf, indem es lose Kopplung zwischen **Core-Registries**, **Presentation-Coordinators**, **UI-Sektionen** und **Gameplay Views** erzwingt:

- **Strikte Entkopplung (`ARC-LAY-009`):** Core-Logik und Action-Handler (z. B. Hotspot-Aktionen oder Ink-Tags) rufen keine Methoden auf Views oder Präsentations-Fassaden auf. Stattdessen publizieren sie typsichere Events.
- **1-zu-N Kommunikation:** Mehrere Subsysteme oder spielspezifische Erweiterungen können auf denselben Event reagieren, ohne dass der Sender den Empfänger kennen muss.
- **Deterministische, synchrone Ausführung:** Im 2D-Gameloop werden Events synchron in der Reihenfolge ihrer Priorität und Registrierung ausgeführt – ohne Threading-Races oder asynchrone Verzögerungen.
- **Extensibilität:** Entwickler können eigene Event-Klassen (`@dataclass(frozen=True, kw_only=True)`) definieren und abonnieren, um Quests, Analytics, Achievements oder Custom UIs modular einzuklinken.

```mermaid
graph TD
    subgraph Publishers["Event Publishers (Sender)"]
        HotspotAction["HotspotActionRegistry"]
        InkEvent["InkEventRegistry"]
        InputAction["InputActionRegistry"]
        UIElements["UI Elements & Dialogs"]
        CoordinatorsPub["Presentation Coordinators"]
    end

    subgraph Bus["Central Event Bus (core/events/bus.py)"]
        EventBusCore["EventBus.publish(event=...)"]
    end

    subgraph Subscribers["Event Subscribers (Empfänger)"]
        View["PACGameplayView"]
        SceneCoord["SceneTransitionCoordinator"]
        SaveLoadCoord["SaveLoadCoordinator"]
        NarrativeCoord["NarrativeCoordinator"]
        AudioCoord["GameplayAudioCoordinator"]
        SceneSec["SceneSection"]
        InvUI["InventoryUI"]
    end

    Publishers -->|Typisierte Events| EventBusCore
    EventBusCore -->|Synchrone Zustellung| Subscribers
```

---

## 2. Event-Taxonomie

Alle Events im `pacframework` sind unveränderliche Python-Dataclasses mit striktem Keyword-Only-Vertrag:

```python
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class MyEvent:
    ...
```

Wir unterscheiden zwei primäre semantische Kategorien:

1. **Request Events (Absichten / Commands):**
   - Drücken den Wunsch aus, dass ein Subsystem eine Operation durchführen soll.
   - Namenskonvention: `*RequestedEvent` (z. B. `SceneChangeRequestedEvent`, `TriggerDialogRequestedEvent`).
   - Werden typischerweise von Core-Handlern, Hotkeys oder UI-Buttons gefeuert und von zuständigen Koordinatoren konsumiert.
2. **Notification Events (Fakten / Zustandsänderungen):**
   - Teilen mit, dass ein Zustand sich geändert hat oder eine Aktion abgeschlossen wurde.
   - Namenskonvention: `*Event` in Vergangenheitsform (z. B. `SceneChangedEvent`, `GameSavedEvent`, `ItemSelectedEvent`).
   - Dienen zur Benachrichtigung anderer Subsysteme (z. B. Audio stumm schalten bei Pause, Cursor aktualisieren bei Item-Wahl) oder Custom Game-Hooks.

---

## 3. Publisher-Subscriber-Matrix (Sender vs. Empfänger)

Die folgende Matrix dokumentiert alle aktuellen Systemverbindungen über den `EventBus`:

| Sender / Publisher *(Zeilen)* \ Empfänger / Subscriber *(Spalten)* | `PACGameplayView` | `SceneTransitionCoordinator` | `SaveLoadCoordinator` | `NarrativeCoordinator` | `GameplayAudioCoordinator` | `SceneSection` | `InventoryUI` |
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

## 4. Detaillierte Event-Katalogübersicht

| Event-Klasse | Paket | Kategorie | Parameter | Primäre Sender | Primäre Empfänger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SceneChangeRequestedEvent` | `core.events.scene` | Request | `target_scene: str`, `player_pos: tuple[float, float] \| None` | `HotspotActionRegistry`, `InkEventRegistry`, `InteractionCoordinator`, `SaveLoadCoordinator`, `PACGameplayView` | `SceneTransitionCoordinator` |
| `SceneChangedEvent` | `core.events.scene` | Notification | `scene_id: str` | `SceneTransitionCoordinator` | *(Offen für Custom Hooks / Audio)* |
| `TriggerDialogRequestedEvent` | `core.events.narrative` | Request | `dialog_payload: str`, `speaker_name: str \| None` | `HotspotActionRegistry`, `InteractionCoordinator` | `NarrativeCoordinator` |
| `CameraZoomRequestedEvent` | `core.events.camera` | Request | `target: str \| None`, `zoom_factor: float`, `duration: float` | `InkEventRegistry` | `PACGameplayView` |
| `CameraResetRequestedEvent` | `core.events.camera` | Request | `duration: float` | `InkEventRegistry` | `PACGameplayView` |
| `TogglePauseRequestedEvent` | `core.events.system` | Request | Keine | `InputActionRegistry`, `GameplayControlCommands`, Menu UI | `PACGameplayView` |
| `PauseStateChangedEvent` | `core.events.system` | Notification | `is_paused: bool` | `PACGameplayView`, `GameEnvironmentBuilder` | `GameplayAudioCoordinator` |
| `ToggleFullscreenRequestedEvent` | `core.events.system` | Request | Keine | `InputActionRegistry`, `GameplayControlCommands` | `PACGameplayView` |
| `QuitGameRequestedEvent` | `core.events.system` | Request | Keine | `InputActionRegistry`, Menu UI | `PACGameplayView` |
| `OpenDialogRequestedEvent` | `core.events.system` | Request | `dialog_type: DialogType` (`SAVE`, `LOAD`, `PAUSE`) | `SaveLoadCommands`, Menu UI | `SaveLoadCoordinator`, `PACGameplayView` |
| `SaveGameRequestedEvent` | `core.events.system` | Request | `slot_id: str` | `SaveLoadCommands`, Save-UI-Slot-Klick | `SaveLoadCoordinator` |
| `LoadGameRequestedEvent` | `core.events.system` | Request | `slot_id: str` | `SaveLoadCommands`, Load-UI-Slot-Klick | `SaveLoadCoordinator` |
| `GameSavedEvent` | `core.events.system` | Notification | `slot_id: str`, `filepath: Path` | `SaveLoadCoordinator` | *(Offen für Custom Hooks)* |
| `GameLoadedEvent` | `core.events.system` | Notification | `slot_id: str` | `SaveLoadCoordinator` | *(Offen für Custom Hooks)* |
| `ToggleDebugModeRequestedEvent` | `core.events.system` | Request | Keine | `InputActionRegistry` (F1 Shortcut) | `SceneSection` |
| `ItemSelectedEvent` | `core.events.inventory` | Notification | `item_id: str \| None` | `InventoryUI` | `SceneSection` |
| `ClearSelectedItemRequestedEvent` | `core.events.inventory` | Request | Keine | `InteractionCoordinator` | `InventoryUI` |
| `HotspotInteractedEvent` | `core.events.interaction` | Notification | `hotspot_id: str`, `action_verb: str`, `item_id: str \| None` | `InteractionCoordinator` | *(Offen für Custom Hooks)* |

---

## 5. EventBus API & Best Practices

### 5.1 Subskription
Abonnements erfolgen über `event_bus.subscribe`:

```python
from pacframework.core.events import EventBus, SceneChangeRequestedEvent


def handle_scene_change(*, event: SceneChangeRequestedEvent) -> None:
    print(f"Loading scene: {event.target_scene}")


# Registrieren (gibt einen unsubscribe-Callback zurück)
unsubscribe = event_bus.subscribe(
    event_type=SceneChangeRequestedEvent,
    handler=handle_scene_change,
    priority=10,  # Höhere Priorität wird zuerst aufgerufen
)

# Bei Bedarf abmelden:
unsubscribe()
```

### 5.2 Publikation
Events werden immer als instanziierte Dataclass mit benannten Parametern (`kw_only`) publiziert:

```python
event_bus.publish(
    event=SceneChangeRequestedEvent(
        target_scene="tavern_interior",
        player_pos=(120.0, 80.0),
    )
)
```

### 5.3 Benutzerdefinierte Game-Events
Spiele können eigene Events definieren und über denselben Bus senden:

```python
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class QuestCompletedEvent:
    quest_id: str
    reward_xp: int


# Im Spiel:
event_bus.publish(event=QuestCompletedEvent(quest_id="find_key", reward_xp=100))
```
