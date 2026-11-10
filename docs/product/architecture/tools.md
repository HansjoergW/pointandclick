---
id: ARC-TOOLS
title: Tools
type: architecture
status: approved
description: Architecture specification for Tools.
tags: [architecture, subsystem, tools]
---

# PACFramework CLI Tooling & External Utilities

## PACFramework CLI (`pac`)

The framework provides an integrated, modular Command Line Interface powered by Click.

### Invocations
```bash
# Via console script
pac --help
pac --version
pac info

# Via Python module execution
python -m pacframework.cli --help
```

---

## Scene Designer (`pacdesigner`)

`pacdesigner` is a standalone PySide6 visual editor for scenes, walkboxes, interactive hotspots, and scenery layers.

### Invocations
```bash
# Launch without arguments (opens with empty or default document)
poetry run python -m pacdesigner

# Launch directly opening a scene file
poetry run python -m pacdesigner --scene demo_game/assets/data/scenes/room_mansion.json

# Launch specifying project root and scene file
poetry run python -m pacdesigner --project demo_game --scene demo_game/assets/data/scenes/room_mansion.json
```

### Key Workflow Capabilities
- **Visual Walkbox & Hotspot Editing:** Create, select, translate, and drag polygon vertices directly on the graphical canvas.
- **Dedicated Canvas Tools:** Switch between Selection (`SelectTool`), Edge Vertex Insertion (`AddVertexTool`), and Hotspot Polygon Creation (`HotspotCreationTool`).
- **Subprocess Simulation Preview:** Press `Preview` to run an isolated Arcade game simulation window of the current scene without blocking Qt.
- **Granular Property Inspectors:** Edit hotspot actions, target scenes, walk-to positions, and walkbox attributes.


## Developer Tools & Codebase Indexing

### Codebase & Test Indexing (`tools.indexing`)
Generates and verifies `docs/product/architecture/code_index.json`, `docs/product/architecture/test_index.json`, and `docs/product/architecture/module_map.md`, cataloging modules with docstring summaries, architectural layers, exported AST symbols, and SHA-256 content hashes.

```bash
# Update all codebase indices and module map
poetry run python -m tools.indexing

# Check synchronization without updating
poetry run python -m tools.indexing --check

# Run individual indexing tools
poetry run python -m tools.indexing.code_index [--check]
poetry run python -m tools.indexing.test_index [--check]
poetry run python -m tools.indexing.module_map [--check]
```

### AST Symbol Refactoring Tool (`.agents/skills/refactor-symbol/scripts/refactor_symbol.py`)
Executes safe AST-based symbol renamings across the framework, demo game, and tests without collateral string replacement errors.

---

# Sprite creation tools

## LPC (Liberated Pixel Cup)

How exactly do these generators work?
The basic principle is based on strictly adhered-to standards for dimensions and frames:

- **Unified Coordinate Grid:** All graphic elements (e.g., base body, hairstyle, leather shirt, sword) have exactly the same dimensions and frame positions. For example, a standard LPC spritesheet often measures $832 \times 1344$ pixels and divides the animations (walking, idling, combat) into fixed grid cells.
- **Synchronized Animations:** If the upper body turns left in frame 10, the corresponding overlay is drawn at frame position 10 in all clothing and equipment sheets.
- **Layering (Ordering of Layers):** The generator overlays the transparent PNGs in a predefined order:
  $$\text{shadow} \rightarrow \text{body} \rightarrow \text{eyes} \rightarrow \text{clothes} \rightarrow \text{hair/helmet} \rightarrow \text{weapon}$$
- **Palette Recoloring (Color Swapping):** Modern generators dynamically swap colors using color palettes or WebGL shaders (e.g., turning blonde hair into black or red hair) without needing to draw new image files.
- **Metadata & Attribution Export:** Since many LPC assets are created by different open-source artists, the tools automatically generate a credits file (`CREDITS.csv`) listing all creators alongside the graphic file (`character.png`).

Links

- https://lpc.opengameart.org/
- https://sanderfrenken.github.io/Universal-LPC-Spritesheet-Character-Generator/ online LPC Sprite Generator
- https://pflat.itch.io/lpc-character-generator desktop application to create sprites
- lpcg (Rust CLI Tool)
  - GitHub Repository: github.com/buxx/lpcg
  - Crates.io (Rust Package Registry): crates.io/crates/lpcg

## [ASEPRITE](https://www.aseprite.org/)

Sprite Editor: Kostet USD 18

## [TexturePacker](https://www.codeandweb.de/texturepacker)

packs multiple loose png images into on and also produces a mapping.json for engines.

## Skills

- https://github.com/tachikomared/character-animation-creator-skill
  skill to create character animations. using codex and

- https://github.com/openai/plugins/tree/main/plugins/game-studio/skills/sprite-pipeline
