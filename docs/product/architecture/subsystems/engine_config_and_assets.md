---
id: ARC-ENGINE-CONFIG-AND-ASSETS
title: Engine Config And Assets
type: architecture
status: approved
description: Architecture specification for Engine Config And Assets.
tags: [architecture, subsystem, engine, config, and, assets]
---

# Subsystem: Engine Bootstrapping, Configuration & Game Asset Directory Layout

## 1. Overview & Philosophy

The `pacframework` completely decouples the **generic adventure engine** (`pacframework`) from the **concrete game application** (`game` or external game projects). A game project is configured primarily **declaratively through configuration files and asset conventions**.

Due to this modular configuration architecture (`PACGameConfig`), game applications require minimal boilerplate and standardized directory layouts based on **convention over configuration**.

```mermaid
graph TD
    subgraph GameProject ["Game Project Root (e.g. src/game/ & assets/)"]
        GC["assets/config/game_config.yaml<br/>(or .json / PACGameConfig code)"]
        AssetsDir["assets/"]
    end
    
    subgraph PACFrameworkConfig ["PACFramework Configuration"]
        Config["PACGameConfig"]
        Sub1["AssetConfig"]
        Sub2["WindowConfig"]
        Sub3["ResolutionConfig"]
        Sub4["I18nConfig"]
        Sub5["GameplayConfig"]
    end

    subgraph PACFrameworkBuilder ["Engine Bootstrapping & Runtime Context"]
        Builder["GameEnvironmentBuilder"]
        Context["GameContext (Core Subsystems)"]
    end

    subgraph Runtime ["Presentation & Gameplay Loop"]
        Win["arcade.Window (GameWindow)"]
        View["PACGameplayView"]
    end

    GC -->|PACGameConfig.from_file| Config
    Config --> Sub1
    Config --> Sub2
    Config --> Sub3
    Config --> Sub4
    Config --> Sub5

    Config --> Win
    Config --> Builder
    Builder -->|builds & wires| Context
    Builder -->|builds view & attaches context| View
    AssetsDir -->|Auto-Resolved Paths| Builder
```

---

## 2. Standard Project & Asset Directory Layout

Every adventure game built using `pacframework` follows this directory layout (supporting `.yaml` and `.json`):

```text
<project_root>/
│
├── assets/                               # Main assets root directory
│   ├── config/                           # Central game configuration
│   │   └── game_config.yaml              # Primary PACGameConfig file (YAML or JSON)
│   │
│   ├── data/                             # Static game data & scenes
│   │   ├── scenes/                       # Scene definitions (*.yaml or *.json)
│   │   │   ├── room_street.yaml
│   │   │   └── room_wide_street.yaml
│   │   ├── items.yaml                    # Item catalog & inventory definitions
│   │   └── i18n/                         # Localization manifests & locale directories
│   │       ├── i18n_manifest.yaml
│   │       ├── en/
│   │       └── de/
│   │
│   ├── backgrounds/                      # Backgrounds, parallax layers & scenery PNGs
│   │   ├── street_bg.png
│   │   ├── street_fg.png
│   │   └── wide_street_bg.png
│   │
│   ├── sprites/                          # Player characters, NPCs & animated graphics
│   │   ├── player/                       # Player spritesheet & manifest
│   │   │   ├── player_sheet.png          # LPC spritesheet or frame grid
│   │   │   └── player.json               # LPC configuration & spritesheet manifest
│   │   └── npc/                          # NPC spritesheets
│   │       ├── old_man.png
│   │       └── old_man.json              # LPC configuration for NPC
│   │
│   ├── story/                            # Narrative scripts & Ink files
│   │   ├── main_story.ink                # Ink story source script
│   │   └── main_story.json               # Compiled Ink story JSON
│   │
│   └── audio/                            # Sound effects & music
│       ├── sfx/                          # Sound effects (*.wav, *.ogg)
│       └── music/                        # Background music (*.ogg, *.mp3)
│
└── src/
    └── game/                             # Game bootstrap & game-specific extensions
        ├── __init__.py
        └── main.py                       # Minimal entry point (GameWindow & initial View)
```

---

## 3. Modular Configuration Blocks (`pacframework.core.engine`)

Configuration is partitioned into strongly-typed, independent Pydantic models:

### 3.1 `AssetConfig`
Manages asset directories and file paths. All relative paths automatically resolve against `assets_dir`.

| Attribute | Type | Default Convention (relative to `assets_dir`) | Description |
| :--- | :--- | :--- | :--- |
| `assets_dir` | `Path` | *(Required)* | Root directory for all game assets. |
| `scenes_dir` | `Path` | `data/scenes` (or `scenes`) | Directory containing scene files. |
| `items_file` | `Path` | `data/items.json` (or `items.json`) | Item database file. |
| `player_spritesheet` | `Path` | `sprites/player/player_sheet.png` | Spritesheet for player character. |
| `ink_story_file` | `Path \| None` | `story/main_story.json` *(if present)* | Compiled Ink narrative story. |

### 3.2 `WindowConfig`
Configures the operating system application window.

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `width` | `int` | `1280` | Initial window width in pixels. |
| `height` | `int` | `720` | Initial window height in pixels. |
| `title` | `str` | `"Point & Click Adventure"` | Window title displayed in OS title bar. |
| `fullscreen` | `bool` | `False` | Launch in borderless/exclusive fullscreen. |

### 3.3 `ResolutionConfig`
Defines the virtual rendering canvas (internal resolution) and letterbox rules.

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `virtual_width` | `int` | `1280` | Virtual design canvas width (GUI & gameplay space). |
| `virtual_height` | `int` | `720` | Virtual design canvas height (GUI & gameplay space). |
| `pixel_perfect_filter` | `bool` | `True` | Nearest-neighbor texture filtering for crisp pixel art. |

### 3.4 `I18nConfig`
Specifies internationalization and locale configurations.

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `i18n_dir` | `Path \| None` | `None` | Directory containing locale translation bundles. |
| `default_language` | `str` | `"en"` | Default language code (ISO 639-1). |
| `fallback_language` | `str` | `"en"` | Fallback locale when translation keys are missing. |

### 3.5 `GameplayConfig`
Governs initial game state and gameplay parameters.

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `starting_scene` | `str` | `"room_street"` | ID of the initial room loaded at startup. |
| `player_start_position`| `tuple[float, float]` | `(160.0, 90.0)` | Player spawn coordinates $(x, y)$. |
| `initial_items` | `list[str]` | `[]` | Item IDs granted to player inventory at startup. |
| `fallback_use_item_payload` | `str` | `"ink:fallback_use_item"` | Fallback action payload on invalid item combinations. |

---

## 4. Declarative Configuration via JSON / YAML (`game_config.json`)

Games configure completely without procedural boilerplate:

```json
{
  "assets": {
    "assets_dir": "assets"
  },
  "window": {
    "width": 640,
    "height": 360,
    "title": "My Custom Adventure",
    "fullscreen": false
  },
  "resolution": {
    "virtual_width": 640,
    "virtual_height": 360,
    "pixel_perfect_filter": true
  },
  "i18n": {
    "i18n_dir": "data/i18n",
    "default_language": "en"
  },
  "gameplay": {
    "starting_scene": "room_street",
    "player_start_position": [160.0, 90.0],
    "initial_items": ["small_key"]
  }
}
```

---

## 5. Minimal Game Entry Point (`main.py`)

Using `PACGameConfig.from_file` (supporting YAML and JSON), the application's `main.py` is concise:

```python
"""Game Application Entry Point."""

from pathlib import Path
import arcade
from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine import PACGameConfig

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class GameWindow(arcade.Window):
    """Main game window launching the initial Arcade View."""

    def __init__(self, config_path: Path | None = None) -> None:
        config_file = config_path or (PROJECT_ROOT / "assets" / "config" / "game_config.json")
        self.game_config: PACGameConfig = PACGameConfig.from_file(config_file, base_dir=PROJECT_ROOT)

        super().__init__(
            self.game_config.window_width,
            self.game_config.window_height,
            self.game_config.screen_title,
            fullscreen=self.game_config.fullscreen,
        )
        # Fluent initialization:
        # self.gameplay_view = GameEnvironmentBuilder(config=self.game_config).build()
        # Or convenience default:
        self.gameplay_view = GameEnvironmentBuilder.build_default(config=self.game_config)

    def setup(self) -> None:
        self.show_view(self.gameplay_view)
        self.gameplay_view.setup()


def main() -> None:
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
```

---

## Two-Button Interaction & Cursor Configuration

- **`GameplayConfig`** (`src/pacframework/core/engine/game_config.py`):
  - `interaction_mode: Literal["single_click", "two_button"] = "two_button"` — switches between classic two-button interactions and legacy single-click mode.
  - `walk_to_on_look: bool = False` — controls whether right-click `look` interactions walk to `hotspot.walk_to` before executing.
  - `fallback_look_payload: str | None = None` — optional fallback action payload when examining a Hotspot or Inventory Item without an explicit `look` / `look_action` (also exposed via `PACGameConfig.fallback_look_payload`).
- **`CursorConfig` & `CursorAssetConfig`** (`src/pacframework/core/engine/cursor_config.py`, composed on `PACGameConfig.cursor`):
  - `enabled: bool = True`, `show_hover_tooltip: bool = True`, `show_verb_hints: bool = True`.
  - `assets: dict[CursorAssetKey, CursorAssetConfig]` mapping `"default" | "walk" | "look" | "use" | "talk" | "exit"` to relative image paths under `assets_dir` with integer pixel `pivot_offset: tuple[int, int] = (0, 0)`.
