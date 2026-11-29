---
id: SPEC-FW-ENGINE-BOOTSTRAP
context_id: FW-ENGINE-BOOTSTRAP
title: "Framework Engine Bootstrap, Configuration, Registries & Event Bus"
type: specification
status: ACTIVE
description: "Defines declarative game configuration (PACGameConfig), convention-over-configuration asset resolution, universal YAML/JSON data loading, fluent engine builders, component registries, and EventBus extensibility."
last_updated: 2026-11-29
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

---

### F-FW-ENGINE-BOOTSTRAP-002: Convention-over-Configuration Asset Layout & Catalog
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f3af0`

Asset paths resolve automatically against a single `assets_dir` root using convention-over-configuration directory rules, alongside a typed asset catalog model.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-002-C-001` | `AssetConfig` requires `assets_dir` and automatically resolves relative paths for `scenes_dir` (`scenes/` or `data/scenes/`), `items_file` (`items.{yaml,yml,json}` or `data/items.{yaml,yml,json}`), `player_sprite` (`sprites/player/player.yaml`), and optional `ink_story_file` (`story/main_story.json` if present). | `IMPLEMENTED` | `true` | `27108` |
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

---

## References

### Ref: Subsystem Architecture
- [Engine Config & Assets Subsystem](../../architecture/subsystems/engine_config_and_assets.md)
- [Event Bus Subsystem](../../architecture/subsystems/event_bus.md)
