---
id: ARC-ADR-007-EVENT-BUS-AND-RADICAL-VIEW-DECOUPLING
title: "ADR-007: Event Registry (EventBus) Architecture & Radical PACGameplayView Decoupling"
type: architecture
status: approved
description: Architectural Decision Record establishing strongly-typed EventBus pub/sub registry and radical decoupling of PACGameplayView.
date: 2026-09-09
tags: [adr, architecture, presentation, event-bus, event-registry, decoupling, gameplay-view, extensibility]
---

# ADR-007: Event Registry (EventBus) Architecture & Radical PACGameplayView Decoupling

## Context & Problem Statement

In **TASK-108**, `PACGameplayView` was refactored to introduce dedicated Presentation Coordinators (`SceneTransitionCoordinator`, `GameplayAudioCoordinator`, `SaveLoadCoordinator`, `InteractionCoordinator`) and a Command Pattern. However, `PACGameplayView` still retains ~775 lines of code and serves as a classic "Middle Man" / Pass-Through antipattern, exposing explicit pass-through methods like:
- `save_game(...)`
- `load_game(...)`
- `capture_thumbnail_bytes(...)`
- `open_save_dialog(...)`
- `open_load_dialog(...)`
- `open_pause_dialog(...)`
- `toggle_pause(...)`
- `change_scene(...)`

Whenever UI widgets (menus, hotkeys, custom UI buttons) or game logic trigger actions, callers either invoke these pass-through methods directly on the view or require deep references to the view. Furthermore, framework users wishing to listen to lifecycle events (e.g., custom quest log updates on save, analytic trackers on scene transition, or custom inventory actions) have no mechanism to subscribe to events or emit custom events without subclassing or monkey-patching framework internals.

We need an extensible, configurable event registry architecture that:
1. Allows 1-to-N event publishing and subscription (Pub/Sub) with typed event objects.
2. Permits game developers and framework consumers to register custom event handlers and define custom events.
3. Completely removes pass-through / forwarding methods from `PACGameplayView`, reducing its responsibility strictly to Arcade View lifecycle (`on_draw`, `on_update`, and input forwarding to UI/EventBus).

---

## Decision Drivers

- **Extensibility & User Customization:** Framework consumers must be able to hook into any engine action (scene transition, save/load, pause, hotspot interaction) and register custom domain events without modifying framework code.
- **Radical Decoupling of `PACGameplayView`:** The View should not act as a mediator or forwarder for business operations. Its line count must drop to a lean canvas/event router (< 250 lines).
- **Type-Safety & Ergonomics:** Events must be immutable, typed dataclasses with zero positional arguments (`kw_only=True`).
- **Synchronous & Deterministic Dispatch:** In a 2D game loop, event handlers must execute deterministically in registration order without background thread race conditions.
- **Subscription Management:** Components must easily subscribe and unsubscribe (e.g. during coordinator teardown or scene unloads).

---

## Considered Options

1. **Keep Command Pattern Only (1-to-1 Dispatcher):**
   - *Pros:* Direct execution, single handler per command.
   - *Cons:* Inflexible for framework consumers. If a user wants to execute logic when a save occurs, they cannot easily attach secondary listeners without replacing or wrapping the existing handler.

2. **Dedicated Event Registry / EventBus (1-to-N Pub/Sub) with Typed Events (Chosen):**
   - *Pros:* Decouples publishers from subscribers entirely. Multiple listeners can react to an event (e.g., Engine handles save state, User module saves quest progress, UI plays save sound). Users can emit and handle custom event classes seamlessly.
   - *Cons:* Requires discipline so event flow remains traceable and does not become an untracked web of side effects.

3. **Hybrid (Command Dispatcher for State Mutation + Event Bus for Notifications):**
   - *Pros:* Separates intent ("do X") from notification ("X happened").
   - *Cons:* Adds dual complexity (both commands and events) for a relatively compact 2D adventure engine.

---

## Decision Outcome

**Chosen Option: Option 2 — Strongly Typed Event Registry (`EventBus`) with Request/Notification Event Taxonomy.**

We introduce a central `EventBus` in `pacframework.presentation.events` (or `pacframework.core.events` with presentation specializations) that supports subscribing typed callbacks and publishing typed event instances.

### 1. Event Taxonomy

Events are plain Python dataclasses (`frozen=True, kw_only=True`). We categorize events into:
- **Request Events (Intentions):** Actions that request a subsystem to perform an operation (e.g. `SaveGameRequestedEvent`, `LoadGameRequestedEvent`, `SceneChangeRequestedEvent`, `PauseToggleRequestedEvent`, `OpenDialogRequestedEvent`). Handled by the respective Coordinator or UI system.
- **Notification Events (Facts):** Signals that an operation or state transition has occurred (e.g. `GameSavedEvent`, `GameLoadedEvent`, `SceneChangedEvent`, `PauseStateChangedEvent`, `HotspotInteractedEvent`). Can be listened to by any framework or user component.
- **Custom User Events:** Any user-defined dataclass can be published and subscribed to using the exact same API.

### 2. Architecture of the EventBus

```python
class EventBus:
    """Synchronous pub/sub event registry supporting strongly-typed event dispatch."""

    def subscribe(
        self,
        event_type: type[E],
        handler: Callable[[E], None],
        *,
        priority: int = 0,
    ) -> Callable[[], None]:
        """Register an event handler for a specific event class.
        
        Returns an unsubscribe callback.
        """
        ...

    def unsubscribe(self, event_type: type[E], handler: Callable[[E], None]) -> bool:
        """Unregister a previously registered handler."""
        ...

    def publish(self, event: object) -> None:
        """Synchronously deliver an event instance to all registered handlers for its type."""
        ...
```

### 3. Radical View Refactoring

- In **TASK-110**, the central `EventBus` was introduced to decouple coordinators and views.
- In **TASK-115**, Action Registries (`hotspot_action`, `ink_event`, `input`) were refactored to emit request events (`SceneChangeRequestedEvent`, `TriggerDialogRequestedEvent`, `CameraZoomRequestedEvent`, `ToggleDebugModeRequestedEvent`), completely decoupling action execution from view facades.
- Detailed Sender/Receiver Matrix and event catalog: see [EventBus Subsystem Documentation](../subsystems/event_bus.md).
- All pass-through forwarding methods (`save_game`, `load_game`, `capture_thumbnail_bytes`, `open_*_dialog`, `toggle_pause`, `change_scene`, `trigger_dialog_or_knot`) are removed from `PACGameplayView`.
- UI dialogs, hotkey handlers, and menu buttons receive the `EventBus` and publish the corresponding request events.
- Coordinators register their handlers on the `EventBus` during initialization and handle request events directly.
- `PACGameplayView` focuses solely on:
  1. Initializing coordinators, UI manager, and camera.
  2. Forwarding `on_draw()`, `on_update()`, and input to `PriorityUIManager` and `EventBus`.

---

## Consequences & Trade-offs

### Positive:
- **Extensibility:** Users and plugins can observe and extend any game action with simple `event_bus.subscribe(...)` calls.
- **Lean View:** `PACGameplayView` line count drops dramatically from ~775 lines to < 250 lines.
- **Agent Efficiency:** AI coding agents working on specific subsystems only need to read/modify the coordinator and its associated events, saving significant context tokens.
- **Testability:** Coordinators and UI elements can be tested in isolation by emitting events to a mock or real `EventBus` without needing a full `PACGameplayView` instance.

### Negative / Risks:
- **Breaking Change for External View Calls:** Any external code calling `view.save_game()` or `view.change_scene()` directly must migrate to `event_bus.publish(...)`.
- **Traceability:** Because Pub/Sub is decoupled, code navigation via static "Find Usages" on method names requires checking event subscriptions and publications. Strong dataclass typing mitigates this.
