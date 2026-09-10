---
id: ARC-ENGINE-CONFIG-AND-ASSETS
title: Engine Config And Assets
type: architecture
status: approved
description: Architecture specification for Engine Config And Assets.
tags: [architecture, subsystem, engine, config, and, assets]
---

# Subsystem: Engine Bootstrapping, Configuration & Game Asset Directory Layout

## 1. Überblick & Philosophie

Das `pacframework` trennt die **generische Adventure-Engine** (`pacframework`) vollständig von der **konkreten Spielanwendung** (`game` oder externe Spieleprojekte). Ein Spiel wird primär **deklarativ über Konfigurationsdateien und Asset-Konventionen** definiert.

Durch die modulare Konfigurationsarchitektur (`PACGameConfig`) benötigt ein Spiel-Projekt minimale Konfiguration und standardisierte Verzeichnisse, die auf dem Prinzip **Convention over Configuration** basieren.

```mermaid
graph TD
    subgraph GameProject["Game Project Root (z. B. src/game/ & assets/)"]
        GC["assets/config/game_config.yaml<br/>(oder .json / PACGameConfig Code)"]
        AssetsDir["assets/"]
    end
    
    subgraph PACFrameworkConfig["PACFramework Configuration"]
        Config["PACGameConfig"]
        Sub1["AssetConfig"]
        Sub2["WindowConfig"]
        Sub3["ResolutionConfig"]
        Sub4["I18nConfig"]
        Sub5["GameplayConfig"]
    end

    subgraph PACFrameworkBuilder["Engine Bootstrapping & Runtime Context"]
        Builder["GameEnvironmentBuilder"]
        Context["GameContext (Core Subsystems)"]
    end

    subgraph Runtime["Presentation & Gameplay Loop"]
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

## 2. Standard-Projekt- und Asset-Verzeichnisstruktur

Für jedes mit dem `pacframework` entwickelte Spiel gilt die folgende empfohlene Verzeichnisstruktur (unterstützt `.yaml` und `.json`):

```text
<project_root>/
│
├── assets/                               # Haupt-Assetverzeichnis (Assets-Root)
│   ├── config/                           # Zentrale Spiel-Konfiguration
│   │   └── game_config.yaml              # Primäre PACGameConfig Datei (YAML oder JSON)
│   │
│   ├── data/                             # Statische Spieldaten & Szenen
│   │   ├── scenes/                       # Szenendefinitionen (*.yaml oder *.json)
│   │   │   ├── room_street.yaml
│   │   │   └── room_wide_street.yaml
│   │   ├── items.yaml                    # Item-Katalog & Inventar-Definitionen
│   │   └── i18n/                         # Übersetzungs-Manifeste & Sprachordner
│   │       ├── i18n_manifest.yaml
│   │       ├── en/
│   │       └── de/
│   │
│   ├── backgrounds/                      # Hintergründe, Parallax-Layer & Scenery-PNGs
│   │   ├── street_bg.png
│   │   ├── street_fg.png
│   │   └── wide_street_bg.png
│   │
│   ├── sprites/                          # Spielfiguren, NPCs & animierte Grafiken
│   │   ├── player/                       # Spieler-Spritesheet & Manifest
│   │   │   ├── player_sheet.png          # LPC-Spritesheet oder Frame-Grid
│   │   │   └── player.json               # LPC-Konfiguration & Spritesheet-Manifest
│   │   └── npc/                          # NPC-Spritesheets
│   │       ├── old_man.png
│   │       └── old_man.json              # LPC-Konfiguration für NPC
│   │
│   ├── story/                            # Narrative Drehbücher & Ink-Dateien
│   │   ├── main_story.ink                # Ink-Drehbuch Quellcode
│   │   └── main_story.json               # Kompiliertes Ink Story JSON
│   │
│   └── audio/                            # Soundeffekte & Musik (geplant)
│       ├── sfx/                          # Soundeffekte (*.wav, *.ogg)
│       └── music/                        # Hintergrundmusik (*.ogg, *.mp3)
│
└── src/
    └── game/                             # Spiel-Bootstrap & spielspezifische Erweiterungen
        ├── __init__.py
        └── main.py                       # Minimaler Einstiegspunkt (GameWindow & Start-View)
```

---

## 3. Modulare Konfigurationsblöcke (`pacframework.core.engine`)

Die Konfiguration wird in stark typisierte, voneinander unabhängige Pydantic-Modelle unterteilt:

### 3.1 `AssetConfig`
Verwaltet alle Asset-Verzeichnisse und Dateipfade. Alle relativen Pfade werden automatisch gegen `assets_dir` aufgelöst.

| Attribut | Typ | Default-Konvention (relativ zu `assets_dir`) | Beschreibung |
| :--- | :--- | :--- | :--- |
| `assets_dir` | `Path` | *(Erforderlich)* | Wurzelverzeichnis aller Spiel-Assets. |
| `scenes_dir` | `Path` | `data/scenes` (oder `scenes`) | Ordner mit Szenen-JSONs. |
| `items_file` | `Path` | `data/items.json` (oder `items.json`) | Item-Datenbank. |
| `player_spritesheet` | `Path` | `sprites/player/player_sheet.png` | Spritesheet für die Spielfigur. |
| `ink_story_file` | `Path \| None` | `story/main_story.json` *(falls vorhanden)* | Kompiliertes Ink-Drehbuch. |

### 3.2 `WindowConfig`
Konfiguriert das physische Betriebssystem-Fenster.

| Attribut | Typ | Default | Beschreibung |
| :--- | :--- | :--- | :--- |
| `width` | `int` | `1280` | Initiale Fensterbreite in Pixeln. |
| `height` | `int` | `720` | Initiale Fensterhöhe in Pixeln. |
| `title` | `str` | `"Point & Click Adventure"` | Fenstertitel in der OS-Titelleiste. |
| `fullscreen` | `bool` | `False` | Start im exklusiven/randlosen Vollbildmodus. |

### 3.3 `ResolutionConfig`
Definiert das virtuelle Rendering-Canvas (Internal Resolution) und Letterboxing.

| Attribut | Typ | Default | Beschreibung |
| :--- | :--- | :--- | :--- |
| `virtual_width` | `int` | `1280` | Virtuelle Design-Breite (GUI- und Gameplay-Raum). |
| `virtual_height` | `int` | `720` | Virtuelle Design-Höhe (GUI- und Gameplay-Raum). |
| `pixel_perfect_filter` | `bool` | `True` | Nearest-Neighbor-Filtering für saubere Pixelgrafiken. |

### 3.4 `I18nConfig`
Definiert Lokalisierungseinstellungen und Übersetzungspfade.

| Attribut | Typ | Default | Beschreibung |
| :--- | :--- | :--- | :--- |
| `i18n_dir` | `Path \| None` | `None` | Verzeichnis mit Sprachdateien (z. B. `data/i18n`). |
| `default_language` | `str` | `"en"` | Standard-Sprachcode (ISO 639-1). |
| `fallback_language` | `str` | `"en"` | Fallback bei fehlenden Übersetzungsschlüsseln. |

### 3.5 `GameplayConfig`
Steuert den initialen Spielzustand und Gameplay-Parameter.

| Attribut | Typ | Default | Beschreibung |
| :--- | :--- | :--- | :--- |
| `starting_scene` | `str` | `"room_street"` | ID der ersten geladenen Szene. |
| `player_start_position`| `tuple[float, float]` | `(160.0, 90.0)` | Startkoordinaten $(x, y)$ des Spielers. |
| `initial_items` | `list[str]` | `[]` | IDs der Items, die der Spieler zu Beginn besitzt. |
| `fallback_use_item_payload` | `str` | `"ink:fallback_use_item"` | Fallback-Payload für ungültige Item-Kombinationen. |

---

## 4. Deklarative Konfiguration via JSON (`game_config.json`)

Ein Spiel kann vollständig deklarativ ohne Python-Initialisierungs-Boilerplate konfiguriert werden:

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

## 5. Minimaler Game Entry Point (`main.py`)

Dank `PACGameConfig.from_file` (unterstützt YAML und JSON) reduziert sich die `main.py` einer Spielanwendung auf wenige Zeilen:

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
        self.gameplay_view = GameEnvironmentBuilder.build(config=self.game_config)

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
