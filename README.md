# PACFramework — Point & Click Adventure Engine

A modern, data-driven Point & Click Adventure engine built with **Python (Arcade)**, **Ink** (narrative scripting), and **JSON** (declarative scene/world definitions).

## Architecture & Project Structure

The repository cleanly separates the generic reusable engine framework from standalone game projects:

- **Framework Engine** (`src/pacframework/`) — Reusable game loop, camera orchestration, viewport letterboxing, UI sections, pathfinding, NPC controllers, LPC sprite animation, and Ink narrative evaluation.
- **Engine Schemas** (Pydantic v2 models, exportable via `pac schema export`) — Strongly-typed JSON/YAML schemas for validating game config, scene definitions, items, asset catalogs, savegames, and sprite manifests.
- **Engine Tests** (`tests/`) — Compliance, architectural, and functional test suite with synthetic mock assets.
- **Demo Adventure Game** (`demo_game/`) — A standalone reference point-and-click adventure demonstrating convention-over-configuration game architecture with its own `pyproject.toml`, assets, dialogue scripts, and entry point.

## Documentation

- **[Game Production Playbook](docs/user/gamedev/README.md)** — End-to-end 7-phase guide for building a full Point & Click Adventure from pitch, story, and Puzzle Dependency Graphs to Art Bible, parallax assets, Scene Bundles, Ink, and QA
- **[PACFramework User Documentation](docs/user/framework/README.md)** — Role-based guides for **Content Authors**, **Python Game Developers**, and **QA / Test Engineers**
- **[PAC Scene Designer User Documentation](docs/user/designer/README.md)** — Visual authoring guides for the 3-pane canvas, `Walkbox`/`Hotspot` editing, inspectors, Cutscene Sequencer, LPC Sprite Creator, and `Scene Debug View`
- **[Quickstart: Your First Game](docs/user/framework/quickstart.md)** — End-to-end setup, first Scene, preview, and automated validation
- **[`pac` CLI Reference](docs/user/framework/cli-reference.md)** — `pac info`, `pac schema export`, `pac preview`, `pac lpc setup`, `pac sprite build`, and `pac lpc-creator`
- **[Framework Specifications (SSOT)](docs/product/specs/fw/README.md)** — Authoritative specification catalog

## Framework Engine Setup & QA

```bash
# Install framework dependencies
poetry install

# Run the complete QA suite (Format, Lint, Pyright Types, Tests & Coverage)
poetry run python run_qa.py

# Run test suite directly
poetry run pytest tests/ -v
```

## Running the Demo Game

```bash
# Option 1: Using the Windows batch launcher from root (uses demo_game environment)
.\run_game.cmd

# Option 2: Using the PowerShell launcher from root
.\run_game.ps1

# Option 3: Directly from within the demo_game subfolder
cd demo_game
poetry run python src/game/main.py
```

## Tech Stack

| Component | Tool |
|---|---|
| Engine Framework | Python 3.12+ & Arcade 3.0+ (OpenGL) |
| Narrative Engine | Ink via `bink` (Ink JSON runner) |
| Data & Configuration | Pydantic v2 + JSON Schema validation (`jsonschema`) |
| Asset Pipeline | LPC (Liberated Pixel Cup) Character Generation + Aseprite |
| Quality Assurance | Ruff (Format & Lint), Pyright (Strict Types), Pytest + Coverage (>90%) |
