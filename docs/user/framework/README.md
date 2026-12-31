---
id: UG-FW-INDEX
title: PACFramework User Documentation
type: userguide
status: active
description: Role-based user documentation hub for building, authoring, and validating point-and-click adventure games with PACFramework.
tags: [userguide, framework, index, personas]
---

# PACFramework User Documentation

Welcome to the **PACFramework** user documentation. PACFramework is a data-driven Point & Click Adventure engine built on **Python 3.12+**, **Arcade 3.x**, **Ink (`bink`)**, and **Pydantic v2** with universal YAML/JSON authoring.

This documentation is organized by **user role** and maps directly to the authoritative framework specification catalog under [docs/product/specs/fw/README.md](../../product/specs/fw/README.md). For visual Scene, `Walkbox`, `Hotspot`, Cutscene, and LPC sprite authoring in `pacdesigner`, see [PAC Scene Designer User Documentation](../designer/README.md).

---

## Start Here

- **[Quickstart: Your First Point & Click Game](./quickstart.md)** — End-to-end walkthrough anchored to the standalone `demo_game/` reference project: project layout, configuration, first Scene, running, and content validation.
- **[`pac` CLI Reference](./cli-reference.md)** — Command-line tooling for environment inspection (`pac info`), Pydantic schema export (`pac schema export`), isolated scene previews (`pac preview`), LPC asset setup (`pac lpc setup`), LPC sprite builds (`pac sprite build`), and the standalone LPC Sprite Creator (`pac lpc-creator`).

---

## Documentation by Persona

### 1. Content Author
*Designing worlds, Rooms/Scenes, Walkboxes, Hotspots, Inventory Items, Ink narratives, Cutscene ActionLists, audio, and translations.*

| Guide | Topics Covered |
| :--- | :--- |
| [Project Layout & Configuration](./content-author/project-and-config.md) | Convention-over-configuration `assets_dir`, `PACGameConfig` (`game_config.yaml`), universal YAML/JSON loading, asset catalogs. |
| [Scenes, Layers & Sprite Animation](./content-author/scenes-and-rendering.md) | Declarative `SceneModel`, entrances, parallax layers, `visible_if`, Y-depth sorting, `Perspective Scaling`, drawables, `Sprite-Sheet Manifest`s, shadows. |
| [`scene.yaml` Schema Reference](./content-author/scene-schema-reference.md) | Consolidated field-by-field reference table for all `scene.yaml` options, types, defaults, and semantics. |
| [Walkboxes, Pathfinding & Movement](./content-author/navigation-and-movement.md) | `PixelPoint`/`PixelPolygon`/`PixelBoundingBox`, `Walkbox` clamping, A* pathfinding, obstacle avoidance, patrol/ellipse/stationary controllers. |
| [Hotspots & Inventory](./content-author/hotspots-and-inventory.md) | Static, entity-attached, and embedded `Hotspot`s, walk-to-interact, prefix action dispatch, `Inventory Item` database, item-on-hotspot puzzles. |
| [Narrative (Ink) & Cutscene ActionLists](./content-author/narrative-and-cutscenes.md) | Compiled Ink (`bink`), variables & serialization, Ink events, localized dialogue, declarative Cutscene `ActionList`s. |
| [Audio & Localization (i18n)](./content-author/audio-and-localization.md) | Multi-bus audio mixer, scene music/ambience crossfading, positional audio emitters, dialogue ducking, i18n manifests & fallback catalogs. |

### 2. Python Game Developer
*Bootstrapping custom games, extending engine registries, subscribing to the `EventBus`, customizing camera/UI/HUD, and integrating savegames.*

| Guide | Topics Covered |
| :--- | :--- |
| [Engine Bootstrap & Extensibility](./game-developer/bootstrap-and-extensibility.md) | `GameEnvironmentBuilder`, `GameContextBuilder`, `GameUIBuilder`, `ComponentRegistry`, `EventBus`, `CommandDispatcher`, `InputActionRegistry`, headless `AudioDriver`, `EngineError` hierarchy. |
| [Virtual Viewport & 2D Camera](./game-developer/viewport-and-camera.md) | Fixed virtual canvas, letterboxing/pillarboxing, camera follow/deadzone/world clamping, dynamic zoom, 3-tier screen-to-world projection. |
| [UI Layering, Built-In HUD & Custom Hooks](./game-developer/ui-and-hud.md) | `PriorityUIManager` Z-ordering, modal focus stack & pause, edge-hover HUD visibility, built-in UI sections, canvas + `arcade.gui` extension hooks. |
| [Savegame Persistence & Restoration](./game-developer/savegame-persistence.md) | `SaveGameDataModel`/`SaveMetadataModel`, atomic YAML/JSON `SaveGameManager`, runtime capture/restore, companion screenshot thumbnails. |

### 3. QA / Test Engineer
*Validating declarative game content, Ink scripts, assets, and translations automatically in CI with zero boilerplate.*

| Guide | Topics Covered |
| :--- | :--- |
| [Content Validation & Testing Plugin](./qa-engineer/content-validation-and-testing.md) | Zero-boilerplate `pacframework.testing` pytest plugin, CLI options & fixtures, hard content validators (including parallax layer coverage), 6 `PACContentAdvisoryWarning` hygiene checks, and i18n catalog parity validation. |

---

## Ubiquitous Language Quick Reference

All guides strictly follow the canonical domain terminology defined in [docs/domain/glossary.md](../../domain/glossary.md):

- **Room / Scene:** An individual game location containing background/foreground scenery, a `Walkbox`, drawables, and `Hotspot`s.
- **Walkbox:** A `PixelPolygon` defining the walkable floor area inside a Scene.
- **Hotspot:** An interactive region (static polygon, entity-attached, or embedded on scenery) the player can inspect, talk to, walk to, or use an `Inventory Item` on.
- **Inventory Item:** A collectible object with canonical ID `item.<identifier>` tracked in `InventoryStateModel`.
- **Sprite-Sheet Manifest:** A declarative YAML/JSON file (`SpriteManifestModel`) defining frame dimensions and named animation sequences (`walk_*`, `idle_*`, `wait_*`, `loop`).
- **ActionList / Cutscene Queue:** A declarative sequence of non-interactive cutscene steps (dialogue, camera moves, movement, audio, waits).
- **Perspective Scaling:** Linear depth-based sprite scaling between `y_near` and `y_far`.
