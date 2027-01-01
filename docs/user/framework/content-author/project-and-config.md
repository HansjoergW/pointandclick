---
id: UG-FW-AUTHOR-CONFIG
title: Project Layout & Declarative Configuration
type: userguide
status: active
description: Authoring guide for PACGameConfig, convention-over-configuration asset layouts, AssetCatalogModel, and universal YAML/JSON data loading.
tags: [userguide, framework, content-author, config, assets, yaml]
---

# Project Layout & Declarative Configuration

PACFramework is designed around **convention-over-configuration** and **universal YAML/JSON loading**. Every game project is driven by a single strongly-typed `PACGameConfig` document.

---

## 1. Declarative Game Configuration (`PACGameConfig`)

`PACGameConfig` can be authored in `.yaml`, `.yml`, or `.json` and loaded via `PACGameConfig.from_file(path=..., base_dir=...)`, `PACGameConfig.from_dict(...)`, or project auto-discovery via `PACGameConfig.find_config_in_project(...)`. Missing config files raise `FileNotFoundError`, and invalid fields fail fast with Pydantic validation errors before window startup.

### Sub-Configuration Sections

| Section | Model | Key Responsibilities |
| :--- | :--- | :--- |
| `assets` | `AssetConfig` | `assets_dir` root plus optional overrides (`scenes_dir`, `items_file`, `player_sprite` / `player_spritesheet` alias, `ink_story_file`). |
| `window` | `WindowConfig` | Window `title`, `width`, `height`, `resizable`, fullscreen defaults. |
| `resolution` | `ResolutionConfig` | Fixed virtual canvas (`virtual_width`, `virtual_height`, e.g., `1920x1080`). |
| `controls` | `ControlsConfig` | Declarative `keybindings` (`quick_save`, `quick_load`, `toggle_debug`, `toggle_fullscreen`, `toggle_pause`). |
| `gameplay` | `GameplayConfig` | `starting_scene`, `player_start_position`, `initial_items`, `save_directory`, `max_slots`, `allow_scene_transitions`, `scene_file_override`. |
| `i18n` | `I18nConfig` | Localization manifest path and default/fallback language settings. |
| `audio` | `AudioConfig` | Master/bus volumes, mute flags, crossfade durations, `action_failed_sound`. |
| `main_menu` | `MainMenuConfig` | Startup main menu settings: `enabled` (`true` by default), optional `title` override, and optional `background_image` path under `assets_dir`. |

### Example `game_config.yaml`

```yaml
assets:
  assets_dir: "assets"

window:
  title: "Mystery in the Alley"
  width: 1280
  height: 720
  resizable: true

resolution:
  virtual_width: 1920
  virtual_height: 1080

controls:
  keybindings:
    quick_save: "F5"
    quick_load: "F9"
    toggle_debug: "F3"
    toggle_fullscreen: "F11"
    toggle_pause: "P"

gameplay:
  starting_scene: "room_street"
  initial_items: []
  save_directory: "saves"
  max_slots: 10
  allow_scene_transitions: true

audio:
  master_volume: 1.0
  music_volume: 0.7
  sfx_volume: 1.0
```

---

## 2. Convention-over-Configuration Asset Layout (Scene-Bundle + Shared-Core)

Specify `assets.assets_dir` once and `AssetConfig` automatically resolves standard paths relative to `assets_dir` (and `config.resolve_scene_asset_path(...)` resolves scene-local paths first, falling back to `assets_dir`):

| Resource | Automatic Resolution Default |
| :--- | :--- |
| `scenes_dir` | `<assets_dir>/scenes/` (0 or 1 optional `<zone>` folder per Scene Bundle) |
| `shared_dir` | `<assets_dir>/shared/` |
| `items_file` | `<assets_dir>/shared/inventory/items.{yaml,yml,json}` |
| `player_sprite` | `<assets_dir>/shared/sprites/player/player.yaml` |
| `ink_story_file` | `<assets_dir>/shared/story/main_story.json` (optional; omitted if absent) |
| `i18n_dir` | `<assets_dir>/shared/i18n/` when `i18n_manifest.{yaml,yml,json}` is present (merges scene-local `i18n/<lang>.yaml`) |

Any explicit absolute or relative path set in `AssetConfig` takes precedence over these defaults without silently falling back.

### Structured Asset Catalogs (`AssetCatalogModel`)

Projects that track structured asset metadata validate catalog files against `AssetCatalogModel` and `AssetItemModel` (exportable via `pac schema export --schema asset`).

---

## 3. Universal YAML/JSON Loading & Polymorphic Components

PACFramework's data loader (`load_data_file`) and `SceneLoader` transparently parse UTF-8 `.yaml`, `.yml`, and `.json` files:

- **Format-Agnostic:** Mix or migrate between JSON and YAML freely without changing Python code.
- **Polymorphic Component Validation:** Drawables and movement controllers inside scene files are dynamically validated against their registered Pydantic config models via `create_registry_validator`.
- **Binary Image Guard:** Passing a binary image file (matching `BINARY_IMAGE_EXTENSIONS`, e.g., `.png`, `.jpg`, `.webp`) to `load_data_file` raises `InvalidAssetManifestError` instead of attempting text parsing. Always reference a `Sprite-Sheet Manifest` (`.yaml`/`.json`) where a manifest is expected.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-ENGINE-BOOTSTRAP-001` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | `PACGameConfig` loading, modular sub-configs, discovery, and runtime gameplay fields. |
| `F-FW-ENGINE-BOOTSTRAP-002` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | Convention-over-configuration `AssetConfig` path resolution and `AssetCatalogModel`. |
| `F-FW-ENGINE-BOOTSTRAP-003` | [FW-ENGINE-BOOTSTRAP](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | Universal YAML/JSON `load_data_file`, `SceneLoader`, polymorphic validation, and binary image guard. |
| `F-FW-PROJECT-LAYOUT-001` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | Canonical Scene-Bundle (`assets/scenes/[<zone>/]<scene_id>/`) and Shared-Core (`assets/shared/`) layout. |
| `F-FW-PROJECT-LAYOUT-002` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | `AssetConfig` Shared-Core and Scene-Bundle defaults with explicit override precedence. |
| `F-FW-PROJECT-LAYOUT-003` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | Recursive 0..1 Zone Scene-Bundle discovery, `scene.id == bundle_dir.name`, uniqueness, and single-format validation. |
| `F-FW-PROJECT-LAYOUT-004` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | Scene-Local-First asset path resolution, manifest-relative images, traversal guard, and staged preview bundle resolution. |
| `F-FW-PROJECT-LAYOUT-005` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | Distributed scene i18n catalogs, modular `story.ink` includes, and automated pytest plugin bundle validation. |
| `F-FW-PROJECT-LAYOUT-006` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | Scene Designer bundle discovery, Zone-prefixed scene switcher, `NewSceneDialog` Zone input, and bundle scaffolding. |
| `F-FW-PROJECT-LAYOUT-007` | [FW-PROJECT-LAYOUT](../../../product/specs/fw/FW-PROJECT-LAYOUT.md) | Scene-scoped `ScopedAssetPicker` and `AudioPreviewPicker` defaults, Scene/Shared shortcuts, and relative path serialization. |

---

## Two-Button Interaction & Context Cursor Configuration (`gameplay` & `cursor`)

Configure classic Two-Button Point & Click interactions and the context-aware hover cursor directly in `game_config.yaml`:

```yaml
gameplay:
  interaction_mode: two_button          # "two_button" (default) or "single_click"
  walk_to_on_look: false                # false = RMB look fires immediately without walking
  fallback_look_payload: ink:nothing_special  # Optional fallback when no "look" action is declared

cursor:
  enabled: true                         # Hide OS cursor and draw custom/vector cursor on gameplay canvas
  show_hover_tooltip: true              # Floating viewport-clamped Hotspot name tooltip
  show_verb_hints: true                 # Compact "LMB: <Verb> | RMB: Look" hints in two_button mode
  assets:                               # Optional per-verb custom cursor PNGs under assets_dir
    default:
      image: shared/ui/cursor_default.png
      pivot_offset: [0, 0]
    look:
      image: shared/ui/cursor_eye.png
      pivot_offset: [12, 12]
```

Supported `cursor.assets` keys: `default`, `walk`, `look`, `use`, `talk`, `exit` (omitted keys render built-in programmatic vector fallback icons).
