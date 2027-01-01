---
id: UG-FW-DEV-BOOTSTRAP
title: Engine Bootstrap, Registries, EventBus & Extensibility
type: userguide
status: active
description: Python developer guide for fluent engine builders, ComponentRegistry, synchronous EventBus, InputActionRegistry, CommandDispatcher, AudioDriver, and EngineError exceptions.
tags: [userguide, framework, game-developer, bootstrap, builders, registries, eventbus, commands]
---

# Engine Bootstrap, Registries, EventBus & Extensibility

PACFramework is designed so game projects assemble a complete runtime in a few lines of Python while retaining clean extension points for custom components, events, shortcuts, commands, and headless audio drivers.

---

## 1. Fluent Engine Bootstrapping Builders

Three composable builders assemble the runtime from a `PACGameConfig`:

- **`GameEnvironmentBuilder`:** Entrypoint builder (`GameEnvironmentBuilder.build_default(config=...)` for direct `PACGameplayView`, or fluent `GameEnvironmentBuilder.create(config=...).build_start_view()` to boot into the startup `PACMainMenuView` when `main_menu.enabled` is `True`). Supports custom startup views via `.with_main_menu_view(main_menu_factory=...)` and explicit menu assembly via `.build_main_menu(...)`.
- **`GameContextBuilder`:** Assembles core engine subsystems into a strongly-typed `GameContext` while letting you inject custom subsystem overrides.
- **`GameUIBuilder`:** Assembles and registers default HUD and modal UI sections for `PACGameplayView` while supporting custom UI component substitution.

```python
from pacframework.builder import GameContextBuilder, GameEnvironmentBuilder, GameUIBuilder
from pacframework.core.engine import PACGameConfig

config = PACGameConfig.from_file(path=config_path, base_dir=project_root)

# Zero-boilerplate default assembly
gameplay_view = GameEnvironmentBuilder.build_default(config=config)

# Or fluent customization via builders
context = GameContextBuilder(config=config).build()
```

---

## 2. Extensible Component Registry Infrastructure

`ComponentRegistry` pairs a named component key with a Pydantic configuration model and factory callable. Looking up an unregistered component type raises a descriptive error rather than failing silently.

PACFramework exposes specialized registries so you can extend declarative formats without modifying framework internals:
- **Drawables:** Custom scene drawables alongside `static_image`, `animated_sprite`, and `moving_image`.
- **Movement Controllers:** Custom `MovementController` implementations alongside `patrol`, `ellipse`, and `stationary`.
- **Hotspot Actions:** Custom payload prefixes via `register_hotspot_action`.
- **Ink Events:** Custom narrative directives via `register_ink_event` receiving `InkEventContext`.
- **Cutscene Steps:** Custom `ActionList` steps registered in `CutsceneStepRegistry` receiving `CutsceneContext`.
- **Input Actions:** Custom keyboard shortcuts registered in `InputActionRegistry`.

---

## 3. Synchronous Typed `EventBus`

The central `EventBus` decouples core subsystems, presentation coordinators, and game-specific hooks via immutable, keyword-only event dataclasses:

- **`publish(event=...)`:** Dispatches synchronously to handlers subscribed to the event's concrete class and any base classes along its MRO (without duplicate delivery). Per-handler exceptions are isolated so remaining subscribers still execute.
- **`subscribe(event_type=..., handler=..., priority=...)`:** Runs handlers deterministically by descending `priority` (registration order on ties) and returns an unsubscribe callable.
- **Built-In Events:** Request events (`*RequestedEvent`, including `ToggleDebugModeRequestedEvent`, `QuitGameRequestedEvent` with `is_confirmed`, `OpenDialogRequestedEvent` with `DialogType.PAUSE`/`SETTINGS`/`SAVE`/`LOAD`) and Notification events (`*Event`, e.g., `SceneChangedEvent`, `HotspotInteractedEvent`, `GameLoadedEvent`).

```python
from dataclasses import dataclass

@dataclass(frozen=True, kw_only=True)
class SecretDiscoveredEvent:
    secret_id: str

unsubscribe = context.event_bus.subscribe(
    event_type=SecretDiscoveredEvent,
    handler=lambda event: print(f"Discovered {event.secret_id}"),
    priority=10,
)
context.event_bus.publish(event=SecretDiscoveredEvent(secret_id="hidden_cellar"))
```

---

## 4. Input Action Registry & Keybinding Chords

`InputActionRegistry` (`register`, `bind_key`, `get_binding`, `apply_config`, `handle_key_press`), `register_input_action`, `InputActionContext`, and `KeyBinding.from_str` dispatch keyboard shortcuts and modifier chords declaratively.

Default shortcuts in `ControlsConfig.keybindings` (overridable in `game_config.yaml`):
- `quick_save`: `F5`
- `quick_load`: `F9`
- `toggle_debug`: `F3`
- `toggle_fullscreen`: `F11`
- `toggle_pause`: `P`

---

## 5. Presentation `CommandDispatcher`

Presentation actions are encapsulated as strongly-typed `GameCommand` objects executed via `CommandDispatcher` against a typed `CommandContext`, keeping UI panels and keybindings decoupled from `PACGameplayView`:
- **Scene Navigation:** `ChangeSceneCommand`
- **Gameplay Control:** `TogglePauseCommand`, `ToggleFullscreenCommand`, `QuitGameCommand`
- **Save/Load Modals & Persistence:** `OpenSaveDialogCommand`, `OpenLoadDialogCommand`, `CloseModalDialogCommand`, `SaveGameCommand`, `LoadGameCommand`

---

## 6. Dialogue Ducking & Headless `AudioDriver` Abstraction

`AudioManager` delegates low-level audio playback, volume, and panning through the `AudioDriver` protocol:
- **`ArcadeAudioDriver`:** Production OpenGL/Pyglet audio playback.
- **`HeadlessAudioDriver`:** Hardware-free driver for deterministic unit, integration, and CI tests.
- **Dialogue Ducking:** During active dialogue voice playback, the `music` bus ducking multiplier smoothly attenuates music (default `0.3`) and restores to `1.0` upon completion.

---

## 7. Public Engine Exception Hierarchy

All framework errors inherit from `EngineError` in `pacframework.exceptions`:
- **Bootstrap & Assets:** `AssetNotFoundError`, `InvalidAssetManifestError`, `SchemaValidationError`
- **Scenes & Hotspots:** `SceneNotFoundError`, `ActionNotAvailableError`, `HotspotError`
- **Inventory & Narrative:** `InventoryError`, `InkEvaluationError`
- **UI & Savegames:** `UIComponentNotFoundError`, `SaveGameError`, `SaveSlotNotFoundError`, `SaveGameCorruptedError`

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-004` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | `GameEnvironmentBuilder`, `GameContextBuilder`, and `GameUIBuilder`. |
| `F-FW-ENGINE-BOOTSTRAP-005` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | Generic `ComponentRegistry` and specialized framework extension registries. |
| `F-FW-ENGINE-BOOTSTRAP-006` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | Synchronous `EventBus`, priority ordering, MRO dispatch, and exception isolation. |
| `F-FW-ENGINE-BOOTSTRAP-007` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | `InputActionRegistry`, `KeyBinding.from_str`, and `ControlsConfig.keybindings` defaults. |
| `F-FW-ENGINE-BOOTSTRAP-008` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | `EngineError` root exception hierarchy in `pacframework.exceptions`. |
| `F-FW-INTERACTION-INVENTORY-006` | [FW-INTERACTION-INVENTORY](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | `CommandDispatcher`, `CommandContext`, and built-in `GameCommand` implementations. |
| `F-FW-AUDIO-004` | [FW-AUDIO](../../../product/specs/fw/FW-AUDIO.md) | Dialogue music ducking and pluggable `AudioDriver` (`ArcadeAudioDriver` / `HeadlessAudioDriver`). |

---

## Interaction Events & Cursor Substitution Hooks

- **`HotspotClickedEvent.verb`:** Carries the explicit verb (`"talk"`, `"use"`, `"walk"`, `"look"`, or `None` for legacy/item-use dispatch).
- **`ItemExaminedEvent(item_id=...)`:** Published when right-clicking an inventory slot with no item selected; subscribe to intercept or augment item inspection.
- **`GameEnvironmentBuilder.with_cursor_ui(cursor_ui=...)`:** Fluent builder hook to inject a custom `CursorUIProtocol` overlay without modifying `PACGameplayView`.
