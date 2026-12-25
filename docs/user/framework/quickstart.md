---
id: UG-FW-QUICKSTART
title: "Quickstart: Your First Point & Click Game"
type: userguide
status: active
description: Step-by-step quickstart guide to creating, running, previewing, and validating a PACFramework adventure game.
tags: [userguide, framework, quickstart, tutorial]
---

# Quickstart: Your First Point & Click Game

This walkthrough takes you from an empty game project to a runnable, validated Point & Click Adventure using the same convention-over-configuration layout as the repository's reference `demo_game/`.

---

## 1. Prerequisites & Environment Check

Install `pacframework` (Python `>=3.12`, Arcade `3.x`, Pydantic v2, `bink`) and verify your CLI environment:

```powershell
poetry run pac info
```

This prints the installed `PACFramework` version, Python executable, OS platform, and `Arcade` version.

---

## 2. Project Directory Layout

PACFramework uses the canonical **Scene-Bundle + Shared-Core** layout resolved relative to a single `assets_dir`:

```text
my_game/
├── pyproject.toml
├── src/
│   └── game/
│       └── main.py
├── assets/
│   ├── config/
│   │   └── game_config.yaml
│   ├── shared/
│   │   ├── inventory/
│   │   │   ├── items.yaml
│   │   │   └── icons/
│   │   ├── sprites/
│   │   │   └── player/
│   │   │       ├── player.png
│   │   │       └── player.yaml
│   │   ├── objects/
│   │   ├── audio/
│   │   ├── i18n/
│   │   │   └── i18n_manifest.yaml
│   │   └── story/
│   │       ├── main.ink
│   │       └── main_story.json
│   └── scenes/
│       └── [<zone>/]
│           └── room_street/
│               ├── scene.yaml
│               ├── backgrounds/
│               │   └── room_street.png
│               ├── objects/
│               ├── story.ink
│               └── i18n/
└── tests/
    └── conftest.py
```

Export Draft-07 validation schemas at any time for IDE autocompletion and validation:

```powershell
poetry run pac schema export --out-dir schemas --format json
```

---

## 3. Configure `game_config.yaml`

Create `assets/config/game_config.yaml` with minimal required settings:

```yaml
assets:
  assets_dir: "assets"

window:
  title: "My Adventure"
  width: 1280
  height: 720

resolution:
  virtual_width: 1920
  virtual_height: 1080

gameplay:
  starting_scene: "room_street"
```

PACFramework automatically discovers `scenes/`, `shared/inventory/items.yaml`, `shared/sprites/player/player.yaml`, `shared/story/main_story.json`, and `shared/i18n/i18n_manifest.yaml` inside `assets_dir`.

---

## 4. Author Your First Scene Bundle (`room_street/scene.yaml`)

Create `assets/scenes/room_street/scene.yaml`:

```yaml
id: "room_street"
scenery:
  background_image: "backgrounds/room_street.png"
  walkbox:
    points:
      - [120, 80]
      - [1800, 80]
      - [1800, 340]
      - [120, 340]
player:
  start_point: [420, 180]
hotspots:
  - id: "signpost"
    name: "Old Signpost"
    polygon:
      points:
        - [900, 180]
        - [980, 180]
        - [980, 380]
        - [900, 380]
    walk_to: [880, 190]
    actions:
      look: "ink:signpost_look"
```

---

## 5. Bootstrap and Launch in Python

Create `src/game/main.py` using `GameEnvironmentBuilder`:

```python
from pathlib import Path

import arcade
from pacframework.builder import GameEnvironmentBuilder
from pacframework.core.engine import PACGameConfig


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    config = PACGameConfig.from_file(
        path=project_root / "assets" / "config" / "game_config.yaml",
        base_dir=project_root,
    )
    window = arcade.Window(
        width=config.window.width,
        height=config.window.height,
        title=config.window.title,
        resizable=config.window.resizable,
    )
    gameplay_view = GameEnvironmentBuilder.build_default(config=config)
    window.show_view(gameplay_view)
    arcade.run()


if __name__ == "__main__":
    main()
```

Run the reference demo game to see a complete working example:

```powershell
poetry run python demo_game/src/game/main.py
```

Or preview a single scene directly from the terminal:

```powershell
poetry run pac preview --project demo_game --scene room_street
```

---

## 6. Validate Your Content Automatically

PACFramework ships a zero-boilerplate pytest plugin that validates config, assets, scenes, items, Ink stories, and i18n catalogs automatically:

```powershell
poetry run pytest -p pacframework.testing.pytest_plugin --pac-game-root=demo_game
```

---

## Next Steps

- **Content Author:** Continue with [Project Layout & Configuration](./content-author/project-and-config.md) and [Scenes, Layers & Sprite Animation](./content-author/scenes-and-rendering.md).
- **Python Game Developer:** Continue with [Engine Bootstrap & Extensibility](./game-developer/bootstrap-and-extensibility.md).
- **QA / Test Engineer:** Continue with [Content Validation & Testing Plugin](./qa-engineer/content-validation-and-testing.md).
