# Point & Click Adventure Engine

A data-driven Point & Click Adventure engine built with **Python (Arcade)**, **Ink** (narrative scripting), and **JSON** (scene/world definitions).

## Architecture

The system follows a strict separation of concerns optimized for AI/agent workflows:

- **Engine** (`src/`) — Python game loop, rendering, pathfinding
- **Data** (`data/`) — JSON scene definitions, item database, JSON schemas
- **Narrative** (`dialogue/`) — Ink scripts for dialogue and puzzle logic
- **Assets** (`assets/`) — Backgrounds, sprites, audio

## Setup

```bash
# Create virtual environment and install dependencies
poetry install

# Run the game
poetry run python src/main.py

# Run tests
poetry run pytest
```

## MVP — "Key Puzzle" Minigame

A 3-screen test scenario:

1. **Street** — Talk to NPC, get hint about key location
2. **Alley** — Find the key near the trash can
3. **Inside** — Use the key to unlock the door

## Tech Stack

| Component | Tool |
|---|---|
| Game Engine | Python + Arcade (OpenGL) |
| Dialogue | Ink via ink-py |
| Scene Data | JSON with JSON Schema validation |
| Asset Pipeline | Aseprite CLI + Python scripts |
| Audio | pygame.mixer / miniaudio |
