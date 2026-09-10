---
id: ARC-ADR-008-GAME-CONTEXT-AND-ENVIRONMENT-BUILDER
title: "ADR-008: GameContext Runtime Separation and GameEnvironmentBuilder Bootstrapping"
type: architecture
status: approved
description: Architectural Decision Record establishing GameContext for engine runtime subsystems, GameEnvironmentBuilder for bootstrapping, NarrativeCoordinator for story execution, and HUDVisibilityController for edge hover logic.
date: 2026-09-10
tags: [adr, architecture, core, presentation, game-context, builder, environment-builder, narrative-coordinator, hud-visibility, gameplay-view, decoupling]
---

# ADR-008: GameContext Runtime Separation and GameEnvironmentBuilder Bootstrapping

## Context & Problem Statement

Following **ADR-006** (Coordinators) and **ADR-007** (EventBus), `PACGameplayView` was relieved of many middle-man forwarding methods. However, the class still spans over 740 lines of code.

An architectural analysis revealed that `PACGameplayView` is currently overloaded with responsibilities outside the scope of an Arcade `View`:
1. **Engine Runtime Assembly & Subsystem Bootstrapping (~300 lines):** In `__init__`, the view resolves paths, evaluates fallbacks, and instantiates core engine subsystems (`SceneManager`, `InventoryManager`, `AudioManager`, `SaveGameManager`, `PlayerCharacterEntity`, `InkRunner`, `LocalizationManager`, `EventBus`, and Registries), builds UI modals and bars, sets up viewports and cameras, and performs EventBus/Keybinding subscriptions.
2. **Narrative & Story Evaluation (~70 lines):** `PACGameplayView` directly executes Ink knot evaluation, event splitting (immediate vs. deferred `CHANGE_SCENE`), localized string resolution, and dialogue UI display.
3. **HUD Edge-Hover Calculations (~40 lines):** `on_mouse_motion` contains hardcoded pixel trigger boundaries (`top_trigger_y`, `bot_trigger_y`, etc.) to toggle the top menu bar and bottom inventory bar based on pointer coordinates and active dialog state.

This creates tight coupling between the core engine runtime and the presentation view, hinders isolated unit testing of subsystems, and clutters the view lifecycle.

---

## Decision Drivers

- **Clean Architecture & Separation of Concerns:** An Arcade `View` must solely manage the presentation stage (Arcade lifecycle `on_draw`, `on_update`, `on_resize`, and hardware input delegation). It must not be responsible for subsystem creation, configuration resolution, or story scripting.
- **Unified Engine Runtime Context:** Engine subsystems should be grouped into a cohesive, typed runtime container (`GameContext`) rather than being passed as a sprawling list of individual parameters across classes.
- **Deterministic Bootstrapping:** System assembly from `PACGameConfig` should be encapsulated in a dedicated builder (`GameEnvironmentBuilder`), enabling headless testing, custom dependency injection, and clean game startup in `main.py`.
- **Radical Reduction of `PACGameplayView` Complexity:** Shrink `PACGameplayView` to a lean, readable orchestrator (< 250 lines).

---

## Decision Outcome

We adopt a four-part architectural restructuring:

```mermaid
graph TD
    Config["PACGameConfig"] -->|passes config| Builder["GameEnvironmentBuilder"]
    
    subgraph CoreEngine["Core Engine Layer"]
        Builder -->|constructs & wires| Context["GameContext"]
        Context --> Audio["AudioManager"]
        Context --> Scene["SceneManager"]
        Context --> Inv["InventoryManager"]
        Context --> Save["SaveGameManager"]
        Context --> Player["PlayerCharacterEntity"]
        Context --> Ink["InkRunner"]
        Context --> Loc["LocalizationManager"]
        Context --> Bus["EventBus"]
        Context --> Reg["Registries"]
    end

    subgraph PresentationLayer["Presentation Layer"]
        Builder -->|constructs & wires| View["PACGameplayView"]
        Builder -->|constructs & registers| UI["UI Elements & Modals"]
        Builder -->|configures| HUDCtrl["HUDVisibilityController"]
        
        View -->|holds reference| Context
        View -->|delegates story| Narrative["NarrativeCoordinator"]
        View -->|delegates hover| HUDCtrl
        View -->|delegates transitions| SceneCoord["SceneTransitionCoordinator"]
        View -->|delegates audio| AudioCoord["GameplayAudioCoordinator"]
        View -->|delegates save/load| SaveLoadCoord["SaveLoadCoordinator"]
        View -->|delegates interaction| InterCoord["InteractionCoordinator"]
    end
```

### 1. `GameContext` (Core Layer: `pacframework.core.context`)
A strongly-typed, cohesive dataclass/container encapsulating all active core engine subsystems:
- `config: PACGameConfig`
- `event_bus: EventBus`
- `scene_manager: SceneManager`
- `inventory: InventoryManager`
- `player: PlayerCharacterEntity`
- `audio: AudioManager`
- `save_manager: SaveGameManager`
- `ink_runner: InkRunner`
- `loc: LocalizationManager | None`
- `ink_event_registry: InkEventRegistry`
- `hotspot_action_registry: HotspotActionRegistry`
- `input_action_registry: InputActionRegistry`

### 2. `GameEnvironmentBuilder` (Builder Layer: `pacframework.builder.environment_builder`)
Responsible for reading `PACGameConfig`, creating and wiring the `GameContext`, instantiating the presentation UI components (`DefaultDialogUI`, `DefaultInventoryUI`, `DefaultMenuUI`, `SaveLoadModalUI`, `PauseModalUI`), and assembling the fully configured `PACGameplayView`.

Developers can launch games seamlessly:
```python
view = GameEnvironmentBuilder.build(config=config)
window.show_view(view)
```

### 3. `NarrativeCoordinator` (Presentation Layer: `pacframework.presentation.coordinators.narrative_coordinator`)
Consistent with existing coordinators (`SceneTransitionCoordinator`, `GameplayAudioCoordinator`), this coordinator extracts:
- Ink knot evaluation (`InkRunner.evaluate_knot`).
- Event splitting (dispatching immediate events, deferring `CHANGE_SCENE` until dialogue advance).
- Localized dialogue and speaker resolution.
- Condition variable evaluation (`evaluate_condition_variable`).

### 4. `HUDVisibilityController` (Presentation Layer: `pacframework.presentation.ui.hud_visibility_controller`)
Encapsulates pointer edge calculations for showing/hiding the top menu bar and bottom inventory bar, including suppression when modal dialogues are open.

---

## Consequences

### Positive:
- **`PACGameplayView` becomes lean (< 250 lines):** It focuses exclusively on Arcade view hooks, camera drawing, and input routing.
- **Superior Testability:** Engine subsystems in `GameContext` can be tested without creating an Arcade window/view. UI edge-hover logic and narrative event splitting can be unit-tested in isolation.
- **Clear Separation of Concerns:** Bootstrapping and assembly are completely decoupled from runtime execution.
- **Extensibility:** Custom games can customize subsystem creation or UI assembly by providing builder extensions or supplying a custom `GameContext`.

### Negative / Trade-offs:
- One additional container abstraction (`GameContext`).
- Existing tests that directly instantiated `PACGameplayView` with raw subsystem parameters need to pass `GameContext` or utilize `GameEnvironmentBuilder.build(...)`.
