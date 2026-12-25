---
id: SPEC-FW-PROJECT-LAYOUT
context_id: FW-PROJECT-LAYOUT
title: "Framework Project Structure, Scene-Bundle Asset Layout & Designer Ergonomics"
type: specification
status: ACTIVE
description: "Defines the canonical Scene-Bundle and Shared-Core project layout for scalable Point & Click Adventure games, including AssetConfig defaults, recursive scene discovery, scene-local-first path resolution, and Scene Designer integration."
last_updated: 2026-12-25
tags: [specification, framework, project-layout, assets, designer]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-I18N
  - SPEC-FW-TESTING
  - SPEC-DSN-PROJECT-IO
  - SPEC-DSN-SHELL
---

# SPEC-FW-PROJECT-LAYOUT: Framework Project Structure, Scene-Bundle Asset Layout & Designer Ergonomics

## Context

### Scope & Boundaries
- **In Scope:** Canonical standalone game project layout (`assets/` vs. `doc/` vs. `src/game/`), `Shared Core` (`assets/shared/`) and `Scene Bundle` (`assets/scenes/[<zone>/]<scene_id>/`) directory conventions, `AssetConfig` default path resolution (superseding legacy flat `assets/data/scenes/` defaults in `F-FW-ENGINE-BOOTSTRAP-002-C-001` and `F-DSN-PROJECT-IO-007-C-004`), recursive `SceneLoader` discovery and uniqueness validation, scene-local-first asset path resolution (including staged `Scene Debug View` previews), distributed scene localization and Ink script composition, and Scene Designer (`pacdesigner`) bundle-aware discovery, scaffolding, and asset-picker ergonomics.
- **Out of Scope:** Runtime rendering math (`FW-SCENE-RENDERING`), camera/viewport transforms (`FW-VIEWPORT-CAMERA`), Ink runtime execution semantics (`FW-NARRATIVE-CUTSCENES`), and canvas gizmo editing (`DSN-CANVAS`).

### Narrative Story
> **As a** game author or AI authoring skill building a 50–100+ scene Point & Click Adventure,
> **I want** every Scene's definition, parallax backgrounds, local objects, scene-exclusive sprites, dialogue script, and translations co-located in a self-contained Scene Bundle while reusable game-wide resources live in a Shared Core,
> **So that** large projects stay navigable, moving scenes between Zones never breaks paths, and the Scene Designer automatically surfaces the active Scene's assets first.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — `PACGameConfig` and `AssetConfig` initialization (`F-FW-ENGINE-BOOTSTRAP-002-C-001` superseded upon implementation).
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — `SceneModel`, parallax layers, `Sprite-Sheet Manifest`, and `Object-Sheet Manifest` loading.
- [SPEC-FW-I18N](./FW-I18N.md) — `LocalizationManager` catalog discovery and validation.
- [SPEC-FW-TESTING](./FW-TESTING.md) — Automated content validation via `pacframework.testing.pytest_plugin`.
- [SPEC-DSN-PROJECT-IO](../dsn/DSN-PROJECT-IO.md) — Scene Designer `DocumentContext`, `NewSceneDialog`, and YAML I/O (`F-DSN-PROJECT-IO-007-C-004` superseded upon implementation).
- [SPEC-DSN-SHELL](../dsn/DSN-SHELL.md) — Main toolbar scene switcher and project actions.

---

## Features

### F-FW-PROJECT-LAYOUT-001: Canonical Scene-Bundle and Shared-Core Project Layout
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3c97f`
- **References:** [Ref: Canonical Directory Tree](#ref-canonical-directory-tree)

A standalone PACFramework game project separates runtime-ready data (`assets/`), game bootstrap code (`src/game/`), and non-runtime creative/pre-production documentation (`doc/`). Within `assets/`, reusable cross-scene resources live under `assets/shared/` (`Shared Core`), while scene-exclusive definitions and media are co-located in self-contained `Scene Bundle` directories under `assets/scenes/[<zone>/]<scene_id>/`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-001-C-001` | Runtime engine configuration resides at `assets/config/game_config.{yaml,yml,json}` and all runtime game assets reside exclusively under `assets/`. | `IMPLEMENTED` | `true` | `b0008` |
| `F-FW-PROJECT-LAYOUT-001-C-002` | Reusable cross-scene assets live under `assets/shared/` organized into `inventory/`, `sprites/` (`player/`, `npcs/`, `animals/`), `objects/`, `audio/` (`music/`, `ambience/`, `sfx/`, `ui/`, `jingles/`), `ui/`, `i18n/`, and `story/`. | `IMPLEMENTED` | `true` | `e0bd7` |
| `F-FW-PROJECT-LAYOUT-001-C-003` | Each Scene is stored as a self-contained Scene Bundle at `assets/scenes/[<zone>/]<scene_id>/` containing `scene.{yaml,yml,json}` alongside optional scene-exclusive `backgrounds/`, `objects/`, `sprites/`, `audio/`, `story.ink`, and `i18n/` assets. | `IMPLEMENTED` | `true` | `0d8bb` |
| `F-FW-PROJECT-LAYOUT-001-C-004` | Non-runtime creative and pre-production artifacts (story drafts, storyboards, puzzle graphs, technical art bibles, anchor images) live outside `assets/` (e.g., under `doc/`) and are never required at runtime. | `IMPLEMENTED` | `true` | `b30e5` |

---

### F-FW-PROJECT-LAYOUT-002: AssetConfig Shared-Core and Scene-Bundle Defaults
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `38313`
- **References:** [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md)

`AssetConfig` derives all canonical default paths from a single `assets_dir` configuration value using the Scene-Bundle and Shared-Core layout. Explicit path overrides declared in `game_config.yaml` remain supported and take precedence over convention defaults.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-002-C-001` | When omitted in `game_config`, `AssetConfig` defaults `scenes_dir` to `<assets_dir>/scenes` and `shared_dir` to `<assets_dir>/shared`. | `IMPLEMENTED` | `true` | `6f97a` |
| `F-FW-PROJECT-LAYOUT-002-C-002` | When omitted in `game_config`, `AssetConfig` resolves `items_file` to `<assets_dir>/shared/inventory/items.{yaml,yml,json}`, `player_sprite` to `<assets_dir>/shared/sprites/player/player.yaml`, `ink_story_file` to `<assets_dir>/shared/story/main_story.json` (optional if absent), and `i18n` manifest to `<assets_dir>/shared/i18n/i18n_manifest.{yaml,yml,json}` (optional if absent). | `IMPLEMENTED` | `true` | `7bf0c` |
| `F-FW-PROJECT-LAYOUT-002-C-003` | Any explicit relative or absolute override provided on `AssetConfig` takes precedence over convention defaults without silently falling back on missing explicit paths. | `IMPLEMENTED` | `true` | `ae4b6` |

---

### F-FW-PROJECT-LAYOUT-003: Recursive Scene-Bundle Discovery and Uniqueness
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `244a5`
- **References:** [Ref: Canonical Directory Tree](#ref-canonical-directory-tree)

`SceneLoader` discovers Scene Bundles under `scenes_dir` at either ungrouped (`scenes/<scene_id>/scene.yaml`) or single-level Zone-grouped (`scenes/<zone>/<scene_id>/scene.yaml`) depth. Zone folders are transparent to runtime scene transitions and `scene_id` remains globally unique across the entire project.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-003-C-001` | `SceneLoader` discovers `scene.yaml`, `scene.yml`, and `scene.json` files strictly at 0 or 1 `<zone>` directory level beneath `scenes_dir` (`scenes/<scene_id>/scene.*` or `scenes/<zone>/<scene_id>/scene.*`, with `<zone>` matching `^[A-Za-z0-9_-]+$`), ignoring deeper nested asset subfolders (`objects/`, `sprites/`, `i18n/`). | `IMPLEMENTED` | `true` | `b5bdd` |
| `F-FW-PROJECT-LAYOUT-003-C-002` | Every discovered Scene Bundle must satisfy `scene.id == bundle_dir.name`; mismatches raise a validation error at load time. | `IMPLEMENTED` | `true` | `e316c` |
| `F-FW-PROJECT-LAYOUT-003-C-003` | `scene_id` must be globally unique across all Zones under `scenes_dir`, and each Scene Bundle must contain at most one `scene.{yaml,yml,json}` definition file; duplicate `scene_id` bundles or multi-format conflicts inside one bundle raise a deterministic validation error rather than silently shadowing. | `IMPLEMENTED` | `true` | `d446b` |
| `F-FW-PROJECT-LAYOUT-003-C-004` | Scene discovery exposes each bundle's optional `zone` name (single parent directory between `scenes_dir` and `<scene_id>`, or `None` when ungrouped) as metadata for tooling while runtime scene lookup and transitions address scenes strictly by `scene_id`. | `IMPLEMENTED` | `true` | `4b446` |

---

### F-FW-PROJECT-LAYOUT-004: Scene-Local-First Asset Path Resolution
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `aff8c`
- **References:** [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md)

Relative asset paths declared inside a `scene.yaml` (backgrounds, parallax layers, object sheets, static/animated drawables, scene-exclusive sprites, and scene audio) resolve relative to the owning Scene Bundle directory first, falling back to `assets_dir` for shared resources. Companion manifests and staged `Scene Debug View` previews preserve identical resolution semantics.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-004-C-001` | Given a relative asset path inside a `scene.yaml`, the engine checks `<scene_bundle_dir>/<path>` first and falls back to `<assets_dir>/<path>` when the scene-local path does not exist. | `IMPLEMENTED` | `true` | `83af6` |
| `F-FW-PROJECT-LAYOUT-004-C-002` | Paths prefixed with `shared/` resolve directly against `<assets_dir>/shared/...` without ambiguity against scene-local subfolders; internal `image` paths inside `Object-Sheet Manifest` and `Sprite-Sheet Manifest` files resolve relative to the manifest file's own directory first, then `<assets_dir>`. | `IMPLEMENTED` | `true` | `6b9c2` |
| `F-FW-PROJECT-LAYOUT-004-C-003` | Relative asset paths containing parent-directory traversal (`..`) that escape `assets_dir` are rejected with a deterministic validation error. | `IMPLEMENTED` | `true` | `fbcd3` |
| `F-FW-PROJECT-LAYOUT-004-C-004` | Moving a Scene Bundle folder between Zones (e.g. `scenes/saloon_int/` to `scenes/town/saloon_int/`) preserves all scene-local and `shared/` references without modifying `scene.yaml`. | `IMPLEMENTED` | `true` | `2826d` |
| `F-FW-PROJECT-LAYOUT-004-C-005` | When launching `Scene Debug View` on a staged scene file (`scene_file_override` under `.pac/staging/`), `PreviewStateBuilder` and `GameplayConfig` resolve scene-local asset paths against the real Scene Bundle directory (supplied via explicit `scene_bundle_dir` or resolved from `scenes_dir` by `scene.id`) rather than `.pac/staging/`. | `IMPLEMENTED` | `true` | `35e3f` |

---

### F-FW-PROJECT-LAYOUT-005: Distributed Scene Localization, Narrative Composition and Validation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `44c42`
- **References:** [SPEC-FW-I18N](./FW-I18N.md), [SPEC-FW-TESTING](./FW-TESTING.md)

Scene-specific localization catalogs and Ink dialogue scripts co-locate inside their Scene Bundle while still composing into unified runtime lookup tables and a single compiled Ink narrative bundle. The framework pytest validation plugin verifies bundle integrity automatically.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-005-C-001` | `LocalizationManager` loads global language catalogs from `assets/shared/i18n/<lang>/` and merges scene-local catalogs discovered at `assets/scenes/[<zone>/]<scene_id>/i18n/<lang>.{yaml,yml,json}`. | `IMPLEMENTED` | `true` | `a74e6` |
| `F-FW-PROJECT-LAYOUT-005-C-002` | Scene-local Ink scripts reside at `assets/scenes/[<zone>/]<scene_id>/story.ink` and are included by `assets/shared/story/main.ink` via standard Ink `INCLUDE` directives before compilation to `assets/shared/story/main_story.json`. | `IMPLEMENTED` | `true` | `3f2e8` |
| `F-FW-PROJECT-LAYOUT-005-C-003` | `pacframework.testing.pytest_plugin` validates Scene Bundle discovery, `scene.id == bundle_dir.name`, global `scene_id` uniqueness, single-format bundle integrity, scene-local/shared asset resolution, and distributed i18n catalogs. | `IMPLEMENTED` | `true` | `8c8cb` |

---

### F-FW-PROJECT-LAYOUT-006: Scene Designer Bundle Discovery, Grouped Switcher and Scaffolding
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `d8fab`
- **References:** [SPEC-DSN-PROJECT-IO](../dsn/DSN-PROJECT-IO.md), [SPEC-DSN-SHELL](../dsn/DSN-SHELL.md)

The Scene Designer (`pacdesigner`) discovers Scene Bundles across optional Zones, presents them organized by Zone in the toolbar scene switcher, and scaffolds complete Scene Bundle folders when creating or saving new scenes.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-006-C-001` | `DocumentContext` and the main toolbar scene switcher discover all Scene Bundles under `assets/scenes/` (0 or 1 Zone level) and display entries sorted and labeled with their optional Zone prefix (e.g. `town / saloon_int` or `saloon_int`). | `IMPLEMENTED` | `true` | `fae46` |
| `F-FW-PROJECT-LAYOUT-006-C-002` | `NewSceneDialog` exposes an optional `Zone` field (combo box pre-populated with existing Zones under `assets/scenes/` plus free-text entry validated as `^[A-Za-z0-9_-]+$` when non-empty) alongside `Scene ID` and optional `Background Image`. | `IMPLEMENTED` | `true` | `7ccdd` |
| `F-FW-PROJECT-LAYOUT-006-C-003` | First `Save Scene` (`Ctrl+S`) or `Save Scene As...` for a newly initialized scene pre-populates `<project_root>/assets/scenes/[<zone>/]<scene_id>/scene.yaml` and automatically creates the Scene Bundle directory along with `backgrounds/` and `objects/` subdirectories on save. | `IMPLEMENTED` | `true` | `35c2f` |
| `F-FW-PROJECT-LAYOUT-006-C-004` | `NewSceneDialog` validates `Scene ID` uniqueness globally across all Zones under `assets/scenes/` and rejects duplicates before initialization. | `IMPLEMENTED` | `true` | `cdb6e` |

---

### F-FW-PROJECT-LAYOUT-007: Scene-Scoped Asset Picker and Audio Picker Ergonomics
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `02c72`
- **References:** [SPEC-DSN-PROJECT-IO](../dsn/DSN-PROJECT-IO.md)

When assigning visual, sprite, or audio assets to an active Scene in `pacdesigner`, picker dialogs default directly to the active Scene Bundle's matching subfolder with one-click switching to `assets/shared/`, and serialize selected paths using scene-local paths whenever possible.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-PROJECT-LAYOUT-007-C-001` | When an active Scene has a bundle directory on disk, `ScopedAssetPicker` defaults its folder scope to `<scene_bundle_dir>/backgrounds` (for backgrounds/parallax layers), `<scene_bundle_dir>/objects` (for static/moving drawables), or `<scene_bundle_dir>/sprites` when present (for scene-exclusive animated sprites, else `assets/shared/sprites`), falling back to `assets/shared/objects` or `assets/scenes` when the scene is unsaved. | `IMPLEMENTED` | `true` | `dfcb7` |
| `F-FW-PROJECT-LAYOUT-007-C-002` | `ScopedAssetPicker` provides a one-click scope toggle/shortcut between the active Scene Bundle (`backgrounds`, `objects`, `sprites`) and `assets/shared/` (`shared/objects`, `shared/sprites`) in addition to the full `assets/` folder dropdown. | `IMPLEMENTED` | `true` | `a0275` |
| `F-FW-PROJECT-LAYOUT-007-C-003` | `ScopedAssetPicker` and `AudioPreviewPicker` serialize any asset located inside the active Scene Bundle as a scene-local relative path (e.g. `backgrounds/l1_sky.png`, `objects/props.yaml`, `sprites/campfire.yaml`, `audio/rain.ogg`) and any asset outside the bundle as an `assets/`-relative path (e.g. `shared/objects/barrel.yaml`, `shared/sprites/npcs/sheriff/sheriff.yaml`, `shared/audio/music/theme.ogg`). | `IMPLEMENTED` | `true` | `e5720` |
| `F-FW-PROJECT-LAYOUT-007-C-004` | `AudioPreviewPicker` defaults to `<scene_bundle_dir>/audio` when present and non-empty (otherwise `assets/shared/audio/<bus>`), while providing one-click switching between Scene Audio and Shared Audio. | `IMPLEMENTED` | `true` | `b38aa` |

---

## References

### Ref: Canonical Directory Tree
```text
<game_project>/
├── pyproject.toml
├── src/game/main.py
├── doc/                                    # Non-runtime pre-production (story, storyboard, art bible, puzzles)
└── assets/                                 # Runtime-only game data
    ├── config/
    │   └── game_config.yaml
    ├── shared/                             # Global cross-scene resources (Shared Core)
    │   ├── inventory/
    │   │   ├── items.yaml
    │   │   └── icons/
    │   ├── sprites/                        # Player & recurring NPC/animal sprites (2+ scenes)
    │   │   ├── player/
    │   │   ├── npcs/<npc_id>/
    │   │   └── animals/<animal_id>/
    │   ├── objects/
    │   ├── audio/{music,ambience,sfx,ui,jingles}/
    │   ├── ui/
    │   ├── i18n/
    │   │   ├── i18n_manifest.yaml
    │   │   └── <lang>/common.yaml
    │   └── story/
    │       ├── main.ink
    │       ├── common.ink
    │       └── main_story.json
    └── scenes/                             # Self-contained Scene Bundles (0 or 1 Zone level)
        └── [<zone>/]
            └── <scene_id>/
                ├── scene.yaml
                ├── backgrounds/
                ├── objects/
                ├── sprites/                # Optional scene-exclusive animated sprites / 1-scene NPCs
                ├── audio/                  # Optional scene-unique audio
                ├── story.ink               # Optional scene-local Ink knots
                └── i18n/                   # Optional scene-local translations (<lang>.yaml)
```
