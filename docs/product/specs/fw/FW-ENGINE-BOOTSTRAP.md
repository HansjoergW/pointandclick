---
id: SPEC-FW-ENGINE-BOOTSTRAP
context_id: FW-ENGINE-BOOTSTRAP
title: "Framework Engine Bootstrap, Configuration, Registries & Event Bus"
type: specification
status: ACTIVE
description: "Defines declarative game configuration (PACGameConfig), convention-over-configuration asset resolution, universal YAML/JSON data loading, fluent engine builders, component registries, and EventBus extensibility."
last_updated: 2027-01-02
tags: [specification, framework, bootstrap, config, assets, registries, event-bus]
related_specs:
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-VIEWPORT-CAMERA
  - SPEC-FW-NAVIGATION-MOVEMENT
---

# SPEC-FW-ENGINE-BOOTSTRAP: Framework Engine Bootstrap, Configuration, Registries & Event Bus

## Context

### Scope & Boundaries
- **In Scope:** Declarative game configuration (`PACGameConfig` and modular sub-configs), convention-over-configuration asset directory resolution and asset catalog models, universal YAML/JSON loading and polymorphic registry deserialization, fluent engine bootstrapping builders (`GameEnvironmentBuilder`, `GameContextBuilder`, `GameUIBuilder`), generic and specialized component registries, and synchronous typed `EventBus` extensibility.
- **Out of Scope:** Scene rendering and sprite animation (`SPEC-FW-SCENE-RENDERING`), viewport scaling and camera mechanics (`SPEC-FW-VIEWPORT-CAMERA`), walkbox pathfinding and movement controllers (`SPEC-FW-NAVIGATION-MOVEMENT`), and gameplay/narrative/UI/audio/savegame runtime behavior (covered by subsequent framework specifications).

### Narrative Story
> **As a** game developer building a point-and-click adventure on `pacframework`,
> **I want to** configure my game declaratively via YAML/JSON conventions, bootstrap the runtime with fluent builders, and extend subsystems via registries and a typed EventBus,
> **So that** I can launch a game with minimal boilerplate and add custom mechanics without modifying framework internals.

### Related Specifications
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Consumes scene definitions loaded via `SceneLoader` and drawable registrations from `ComponentRegistry`.
- [SPEC-FW-VIEWPORT-CAMERA](./FW-VIEWPORT-CAMERA.md) — Consumes `ResolutionConfig` and `WindowConfig` from `PACGameConfig`.
- [SPEC-FW-NAVIGATION-MOVEMENT](./FW-NAVIGATION-MOVEMENT.md) — Uses movement controller registrations from `ComponentRegistry` and `SceneLoader` geometry data.

---

## Features

### F-FW-ENGINE-BOOTSTRAP-001: Declarative Game Configuration (`PACGameConfig`)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f4f20`

Game projects configure windowing, virtual resolution, asset directories, controls, gameplay defaults, localization, and audio declaratively through a strongly-typed `PACGameConfig` loaded from YAML or JSON files.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-001-C-001` | Supports loading `PACGameConfig` from `.yaml`, `.yml`, or `.json` files via `PACGameConfig.from_file(path=..., base_dir=...)` with Pydantic validation. | `IMPLEMENTED` | `true` | `16f75` |
| `F-FW-ENGINE-BOOTSTRAP-001-C-002` | Composes modular sub-configurations for `assets` (`AssetConfig`), `window` (`WindowConfig`), `resolution` (`ResolutionConfig`), `controls` (`ControlsConfig`), `gameplay` (`GameplayConfig`), `i18n` (`I18nConfig`), and `audio` (`AudioConfig`) with sensible defaults. | `IMPLEMENTED` | `true` | `3cb44` |
| `F-FW-ENGINE-BOOTSTRAP-001-C-003` | Missing configuration files raise `FileNotFoundError` and invalid configuration fields raise Pydantic validation errors before game startup. | `IMPLEMENTED` | `true` | `48750` |
| `F-FW-ENGINE-BOOTSTRAP-001-C-004` | Supports project auto-discovery (`PACGameConfig.find_config_in_project`), dictionary loading (`from_dict`), asset path resolution (`resolve_asset_path`), `AssetConfig.player_spritesheet` alias, and `GameplayConfig` runtime fields (`allow_scene_transitions`, `scene_file_override`, `starting_scene`, `player_start_position`, `initial_items`, `save_directory`, `max_slots`). | `IMPLEMENTED` | `true` | `1ba84` |
| `F-FW-ENGINE-BOOTSTRAP-001-C-005` | Composes an optional `main_menu` (`MainMenuConfig`) sub-configuration with `enabled: bool = True`, optional `title` (string or `None`), and optional `background_image` (relative path under `assets_dir` or `None`). | `IMPLEMENTED` | `true` | `1eca3` |
| `F-FW-ENGINE-BOOTSTRAP-001-C-006` | `GameplayConfig` exposes `interaction_mode` (`"single_click"` or `"two_button"`, defaulting to `"two_button"`), `walk_to_on_look: bool = False`, and optional `fallback_look_payload` (string or `None`), and `PACGameConfig` composes an optional `cursor` (`CursorConfig`) sub-configuration (`enabled: bool = True`, `show_hover_tooltip: bool = True`, `show_verb_hints: bool = True`, and optional per-verb custom cursor assets under `assets_dir` for `default`, `walk`, `look`, `use`, `talk`, `exit` with integer pixel `pivot_offset: tuple[int, int]`). | `IMPLEMENTED` | `true` | `00234` |
| `F-FW-ENGINE-BOOTSTRAP-001-C-007` | `CursorConfig` exposes an optional `get` custom cursor asset (`CursorAssetConfig` with integer pixel `pivot_offset`), and `AudioConfig` exposes an optional `item_pickup_sound` (relative audio path under `assets_dir` or `None`) played when a `pickup:` hotspot action collects an Inventory Item. | `DEFINED` | `false` | `bbb86` |

---

### F-FW-ENGINE-BOOTSTRAP-002: Convention-over-Configuration Asset Layout & Catalog
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f3af0`

Asset paths resolve automatically against a single `assets_dir` root using convention-over-configuration directory rules, alongside a typed asset catalog model.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-002-C-001` | `AssetConfig` requires `assets_dir` and automatically resolves canonical Scene-Bundle and Shared-Core relative paths for `scenes_dir` (`scenes/`), `shared_dir` (`shared/`), `items_file` (`shared/inventory/items.{yaml,yml,json}`), `player_sprite` (`shared/sprites/player/player.yaml`), optional `ink_story_file` (`shared/story/main_story.json` if present), and optional `i18n` manifest (`shared/i18n/i18n_manifest.{yaml,yml,json}` if present), per `SPEC-FW-PROJECT-LAYOUT`. | `IMPLEMENTED` | `true` | `7a350` |
| `F-FW-ENGINE-BOOTSTRAP-002-C-002` | Explicit absolute or relative path overrides in `AssetConfig` take precedence over convention defaults. | `IMPLEMENTED` | `true` | `6278e` |
| `F-FW-ENGINE-BOOTSTRAP-002-C-003` | Asset catalog definitions (`AssetCatalogModel` and `AssetItemModel`) validate structured asset metadata entries via Pydantic. | `IMPLEMENTED` | `true` | `856b0` |

---

### F-FW-ENGINE-BOOTSTRAP-003: Universal YAML/JSON Data Loading & Polymorphic Deserialization
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `44755`

The framework loads declarative game data transparently from both YAML and JSON files and dynamically deserializes polymorphic component schemas.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-003-C-001` | `load_data_file` transparently parses `.json`, `.yaml`, and `.yml` files using UTF-8 encoding and raises descriptive errors on missing files or malformed syntax. | `IMPLEMENTED` | `true` | `3cc7e` |
| `F-FW-ENGINE-BOOTSTRAP-003-C-002` | `SceneLoader` locates, parses, and validates scene definitions (`*.yaml` or `*.json`) from the configured `scenes_dir`. | `IMPLEMENTED` | `true` | `1e91a` |
| `F-FW-ENGINE-BOOTSTRAP-003-C-003` | Polymorphic component definitions (such as drawables and movement controllers) are dynamically deserialized against registered `ComponentRegistry` config models via `create_registry_validator`. | `IMPLEMENTED` | `true` | `813b7` |
| `F-FW-ENGINE-BOOTSTRAP-003-C-004` | `load_data_file` rejects binary image files matching `BINARY_IMAGE_EXTENSIONS` by raising `InvalidAssetManifestError` rather than attempting text parsing. | `IMPLEMENTED` | `true` | `ff93c` |

---

### F-FW-ENGINE-BOOTSTRAP-004: Fluent Engine Bootstrapping Builders
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `d4156`

Fluent builder classes assemble the core `GameContext`, UI components, and `PACGameplayView` from a `PACGameConfig` with minimal boilerplate while supporting targeted subsystem overrides.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-004-C-001` | `GameEnvironmentBuilder.build_default(config=...)` and fluent `GameEnvironmentBuilder(config=...).build()` assemble a wired `PACGameplayView`, `GameContext`, and default UI components from a `PACGameConfig`. | `IMPLEMENTED` | `true` | `13e65` |
| `F-FW-ENGINE-BOOTSTRAP-004-C-002` | `GameContextBuilder` assembles core engine subsystems into a strongly-typed `GameContext` while allowing game developers to inject custom subsystem overrides. | `IMPLEMENTED` | `true` | `68678` |
| `F-FW-ENGINE-BOOTSTRAP-004-C-003` | `GameUIBuilder` assembles and registers default HUD and modal UI components for `PACGameplayView` while supporting custom UI component substitution. | `IMPLEMENTED` | `true` | `01d50` |
| `F-FW-ENGINE-BOOTSTRAP-004-C-004` | `GameEnvironmentBuilder` supports startup main menu assembly via `build_main_menu(...)`, `build_start_view(...)` (respecting `config.main_menu.enabled`), and custom view substitution via `with_main_menu_view(main_menu_factory=...)`, sharing `GameContext` (including active language) across menu-to-gameplay transitions while keeping `build_default(...)` returning `PACGameplayView`. | `IMPLEMENTED` | `true` | `ffc8f` |

---

### F-FW-ENGINE-BOOTSTRAP-005: Extensible Component Registry Infrastructure
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `362a7`

A generic component registry system enables declarative registration and instantiation of extensible framework and game-specific components without modifying core engine code.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-005-C-001` | `ComponentRegistry` registers named component types pairing a Pydantic configuration model with a factory callable. | `IMPLEMENTED` | `true` | `e332e` |
| `F-FW-ENGINE-BOOTSTRAP-005-C-002` | Specialized framework registries (drawables, movement controllers, hotspot actions, Ink events, cutscene steps, and input actions) allow game developers to register custom extensions without modifying framework source code. | `IMPLEMENTED` | `true` | `77884` |
| `F-FW-ENGINE-BOOTSTRAP-005-C-003` | Looking up an unregistered component type raises a descriptive error rather than failing silently. | `IMPLEMENTED` | `true` | `a8eb6` |

---

### F-FW-ENGINE-BOOTSTRAP-006: Synchronous Typed Event Bus Extensibility
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e6ab5`

A central, synchronous publish/subscribe `EventBus` decouples core subsystems, presentation coordinators, and custom game hooks via strongly-typed immutable events.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-006-C-001` | `EventBus` dispatches immutable, keyword-only event dataclasses synchronously via `publish(event=...)` to all handlers subscribed to that event type. | `IMPLEMENTED` | `true` | `f2265` |
| `F-FW-ENGINE-BOOTSTRAP-006-C-002` | `subscribe(event_type=..., handler=..., priority=...)` executes handlers deterministically by descending priority (and registration order on ties) and returns an unsubscribe callable. | `IMPLEMENTED` | `true` | `6f7bf` |
| `F-FW-ENGINE-BOOTSTRAP-006-C-003` | Game developers can define, publish, and subscribe to custom game-specific event dataclasses alongside built-in framework Request (`*RequestedEvent`) and Notification (`*Event`) events. | `IMPLEMENTED` | `true` | `b67ae` |
| `F-FW-ENGINE-BOOTSTRAP-006-C-004` | `EventBus.publish` delivers events to handlers subscribed to base classes along the event MRO without duplicates, isolates per-handler exceptions, and includes `ToggleDebugModeRequestedEvent`, `QuitGameRequestedEvent.is_confirmed`, and `DialogType.PAUSE`/`SETTINGS`. | `IMPLEMENTED` | `true` | `616a3` |

---

### F-FW-ENGINE-BOOTSTRAP-007: Input Action Registry, Keybinding Chords & Default Shortcuts
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3db93`

Keyboard shortcuts and modifier chords dispatch declaratively through `InputActionRegistry` with configurable defaults in `ControlsConfig.keybindings`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-007-C-001` | `InputActionRegistry` (`register`, `bind_key`, `get_binding`, `apply_config`, `handle_key_press`), `register_input_action`, `InputActionContext`, and `KeyBinding.from_str` parse key chords and dispatch registered actions on key press. | `IMPLEMENTED` | `true` | `978f6` |
| `F-FW-ENGINE-BOOTSTRAP-007-C-002` | `ControlsConfig.keybindings` provides default shortcuts (`quick_save: F5`, `quick_load: F9`, `toggle_debug: F3`, `toggle_fullscreen: F11`, `toggle_pause: P`) that game projects can override declaratively. | `IMPLEMENTED` | `true` | `e98b4` |

---

### F-FW-ENGINE-BOOTSTRAP-008: Public Engine Exception Hierarchy
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `1c918`

All framework runtime, configuration, asset, narrative, persistence, and UI errors inherit from a single `EngineError` base exception in `pacframework.exceptions`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-008-C-001` | `pacframework.exceptions` exposes `EngineError` as the root base class for bootstrap and asset errors (`AssetNotFoundError`, `InvalidAssetManifestError`, `SchemaValidationError`) and all domain-specific framework exception subclasses. | `IMPLEMENTED` | `true` | `3c548` |

---

## References

### Ref: Subsystem Architecture
- [Engine Config & Assets Subsystem](../../architecture/subsystems/engine_config_and_assets.md)
- [Event Bus Subsystem](../../architecture/subsystems/event_bus.md)
