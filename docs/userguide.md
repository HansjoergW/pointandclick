---
id: DOC-USERGUIDE
title: PACFramework Engine User Guide
type: userguide
status: approved
description: Comprehensive developer and creator user guide for building adventure games with PACFramework.
tags: [userguide, engine, framework, tutorial, architecture]
---

# User Guide — Point & Click Adventure Engine

This guide explains how the engine's components work together and walks you through the basic steps to create your own point & click adventure game.

---

## 1. Architecture Overview

The engine follows a strict **separation of concerns** between four layers:

```
┌─────────────────────────────────────────────┐
│  Game Application  (src/game/)              │
│  Arcade window, game loop, input handling   │
│  ─ imports from ─►                          │
├─────────────────────────────────────────────┤
│  Framework  (src/pacframework/)             │
│  SceneManager · Inventory · InkRunner       │
│  Pathfinding · Exceptions                   │
├─────────────────────────────────────────────┤
│  Data Layer                                 │
│  Scenes (data/scenes/*.json)                │
│  Items  (data/items.json)                   │
│  Schemas (data/schemas/*.schema.json)       │
├─────────────────────────────────────────────┤
│  Narrative Layer                            │
│  Ink Scripts (dialogue/*.ink)               │
│  Compiled JSON (dialogue/*.json)            │
└─────────────────────────────────────────────┘
```

**Key principle:** The framework (`pacframework`) is entirely game-independent. It provides generic point & click mechanics. Your specific game content — scenes, items, dialogue — lives in the data and narrative layers.

---

## 2. How the Components Work Together

### SceneManager

The `SceneManager` loads scene definitions from JSON files (`data/scenes/`). Each scene defines:

- A **background image** (and optional foreground layer for parallax depth).
- A **walkbox** polygon — the area the player can walk in.
- **Hotspots** — clickable regions that trigger actions.

When the player clicks the screen, the game asks the `SceneManager`:
1. Did the player click a hotspot? → Trigger the hotspot's action.
2. Is the click position inside the walkbox? → Move the player there.

### Inventory

The `Inventory` system manages items the player has collected. Item metadata (name, description, icon path) is defined in `data/items.json`. The inventory enforces the domain rule that each item can only exist once.

### InkRunner (Narrative)

Dialogue trees, puzzle logic, and game state flags live in **Ink** scripts (`dialogue/*.ink`). The `InkRunner` bridges the game engine and the Ink narrative:

- Evaluates Ink knots (e.g. `npc_talk`, `search_alley`).
- Reads/writes Ink variables (e.g. `has_key`, `door_unlocked`).
- Parses engine events embedded in Ink output (e.g. `// EVENT: ADD_ITEM(key)`).

### Pathfinding

The pathfinding module calculates a walkable route from the player's current position to a target destination within the walkbox polygon.

### Game Loop

The game application (`src/game/main.py`) ties everything together using the Arcade library:

1. **on_draw** — Renders the current scene (background, player, foreground).
2. **on_mouse_press** — Detects hotspot clicks or walkbox destinations.
3. **on_update** — Advances player movement and animations each frame.

---

## 3. Creating a Game — Step by Step

### Step 1: Define Your Scenes

Create a JSON file per scene in `data/scenes/`. Each file must conform to the schema at `data/schemas/scene.schema.json`.

**Example** (`data/scenes/room_tavern.json`):

```json
{
  "id": "room_tavern",
  "background_image": "assets/backgrounds/tavern_bg.png",
  "foreground_image": "assets/backgrounds/tavern_fg.png",
  "player_start": [400, 120],
  "walkbox": [
    [80, 50], [720, 50], [720, 200], [80, 200]
  ],
  "hotspots": [
    {
      "id": "bartender",
      "name": "Wirt",
      "polygon": [[300, 100], [380, 100], [380, 250], [300, 250]],
      "walk_to": [290, 130],
      "actions": {
        "talk": "ink:bartender_talk",
        "look": "Ein bärtiger Mann poliert ein Glas."
      }
    },
    {
      "id": "exit_to_street",
      "name": "Zur Straße",
      "polygon": [[0, 50], [40, 50], [40, 200], [0, 200]],
      "walk_to": [50, 125],
      "actions": {
        "walk": "change_scene:room_street"
      }
    }
  ]
}
```

**Hotspot action types:**

| Pattern | Effect |
| :--- | :--- |
| `"Plain text"` | Display the text as a description. |
| `"ink:<knot_name>"` | Evaluate the named Ink knot. |
| `"change_scene:<scene_id>"` | Transition to another scene. |
| `"use_item_<id>"` | Trigger when a specific inventory item is used on this hotspot. |

### Step 2: Define Your Items

Add items to `data/items.json`:

```json
{
  "items": [
    {
      "id": "coin",
      "name": "Goldmünze",
      "description": "Eine glänzende Goldmünze mit einem Wappen.",
      "icon": "assets/sprites/items/coin.png",
      "combinable_with": []
    }
  ]
}
```

### Step 3: Write Your Narrative in Ink

Create or extend the Ink story in `dialogue/main_story.ink`. Use **Ink variables** for all game state flags and embed **engine events** as comments:

```ink
VAR has_coin = false

=== bartender_talk ===
{ not has_coin:
    Wirt: "Willkommen! Ich habe eine Münze für dich."
    ~ has_coin = true
    // EVENT: ADD_ITEM(coin)
- else:
    Wirt: "Schönen Abend noch!"
}
-> END
```

**Available event types:**

| Event | Effect |
| :--- | :--- |
| `// EVENT: ADD_ITEM(<id>)` | Adds an item to the player's inventory. |
| `// EVENT: CHANGE_SCENE(<scene_id>)` | Transitions to the specified scene. |

### Step 4: Compile the Ink Story

Run the compilation script to convert `.ink` to `.json`:

```bash
poetry run python scripts/compile_story.py
```

This searches for the `inklecate` compiler under `localtools/inklecate/` or in your system PATH. If `inklecate` is not installed, you can export manually from the **Inky** editor via *File → Export to JSON...* and save as `dialogue/main_story.json`.

### Step 5: Provide Art Assets

Place your image files in the `assets/` directory:

```
assets/
├── backgrounds/
│   ├── tavern_bg.png        ← Background layer
│   └── tavern_fg.png        ← Foreground layer (rendered on top)
└── sprites/
    ├── player/
    │   └── player_sheet.png ← Player sprite sheet
    └── items/
        └── coin.png         ← Inventory icon
```

Background and foreground images are drawn in order to create a **parallax / z-sorting** depth effect: background → player → foreground.

### Step 6: Run the Game

```bash
poetry run python src/game/main.py
```

### Step 7: Validate & Test

Run the full QA suite to verify JSON schemas, code quality, and tests:

```bash
poetry run python run_qa.py
```

---

## 4. Project Directory Reference

| Directory | Purpose |
| :--- | :--- |
| `src/pacframework/` | Generic engine framework (do not add game-specific logic here). |
| `src/game/` | Your game application code (entry point, game loop). |
| `data/scenes/` | One JSON file per scene/room. |
| `data/items.json` | Item database with names, descriptions, and icons. |
| `data/schemas/` | JSON Schema files for validation. |
| `dialogue/` | Ink scripts (`.ink`) and compiled narratives (`.json`). |
| `assets/` | All visual and audio assets. |
| `scripts/` | Build and pipeline helper scripts. |
| `tests/` | Functional and compliance tests. |

---

## 5. Key Domain Rules

1. **Walkbox Constancy:** The player can only move within the walkbox polygon.
2. **Single Interaction:** The player must walk to a hotspot's `walk_to` point before the action triggers.
3. **Inventory Exclusivity:** Each item can only exist in the inventory once — duplicates are silently ignored.

For the full glossary of domain terms, see `docs/domain/glossary.md`.
