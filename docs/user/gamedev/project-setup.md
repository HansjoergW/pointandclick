---
id: UG-GD-PROJECT-SETUP
title: Project Setup & Directory Layout
type: userguide
status: active
description: How to bootstrap a standalone PACFramework game project separating non-runtime doc/ pre-production from runtime assets/ Scene Bundles and Shared Core.
tags: [userguide, gamedev, setup, project-layout, scene-bundle]
---

# Project Setup & Directory Layout (Phase 0)

A production Point & Click Adventure built on **PACFramework** lives in its own standalone Git repository so large art/audio binaries stay isolated from engine development while receiving instant framework updates via Poetry.

---

## 1. Repository & Environment Bootstrap

1. **Dependencies (`pyproject.toml`):**
   - Depend on `pacframework` (e.g., editable local path `pacframework = { path = "../pointAndClick", develop = true }` during co-development, or a versioned package).
   - Include `pyside6` in `[tool.poetry.group.tools.dependencies]` so `poetry run pac-designer -p .` runs inside the game's own `.venv`.
   - Include `pytest`, `ruff`, and `pyright` in `[tool.poetry.group.dev.dependencies]`.
2. **Local Virtual Environment (`poetry.toml`):**
   - Pin `virtualenvs.in-project = true` so `.venv/` stays self-contained inside the game repository.
   - Run `poetry install` and verify with `poetry run pac info`.
3. **Bootstrap & Launchers:**
   - `src/game/main.py` — Minimal `GameWindow` bootstrapping `PACGameConfig.from_file(...)` and `GameEnvironmentBuilder.build_default(...)`.
   - `run_game.{cmd,ps1}` — Runs `poetry run python src/game/main.py`.
   - `run_designer.{cmd,ps1}` — Runs `poetry run pac-designer -p .`.

---

## 2. Runtime vs. Pre-Production Separation

Keep **non-runtime design documents** (`doc/`) strictly outside **`assets/`** so packaging or distributing the game only bundles `src/` and `assets/`:

```text
my-adventure-game/
├── pyproject.toml
├── poetry.toml
├── run_game.cmd / run_game.ps1
├── run_designer.cmd / run_designer.ps1
├── .agents/
│   ├── AGENTS.md                       # Game-production agent persona
│   └── skills/                         # Game-authoring skills
├── src/game/main.py                    # Minimal Arcade GameWindow entrypoint
├── tests/test_content_validation.py    # Automated config & content validation
├── doc/                                # Non-runtime pre-production (Phases 1-7)
│   ├── 00_concept/
│   ├── 01_story/
│   ├── 02_puzzles/
│   ├── 03_art_bible/
│   ├── 04_storyboard/
│   ├── 05_audio/
│   └── 06_production/
└── assets/                             # Runtime-only game data (SPEC-FW-PROJECT-LAYOUT)
    ├── config/game_config.yaml
    ├── shared/                         # Shared Core (used in 2+ Scenes)
    └── scenes/[<zone>/]<scene_id>/     # Scene Bundles (self-contained per Scene)
```

---

## 3. Shared Core vs. Scene Bundle Rule

Follow one simple cohesion rule for every runtime asset (see [SPEC-FW-PROJECT-LAYOUT](../../product/specs/fw/FW-PROJECT-LAYOUT.md)):

- **Used in 1 Scene → `Scene Bundle` (`assets/scenes/[<zone>/]<scene_id>/`):**
  - `scene.yaml`, `backgrounds/`, `objects/`, optional `sprites/` (scene-exclusive animations or 1-scene NPCs), optional `audio/`, `story.ink`, and `i18n/<lang>.yaml`.
  - Referenced inside `scene.yaml` via **scene-local paths** (`backgrounds/l1_sky.png`, `objects/bar_sheet.yaml`, `sprites/campfire.yaml`), so moving a Scene Bundle between Zones never breaks internal paths.
- **Used in 2+ Scenes → `Shared Core` (`assets/shared/`):**
  - `inventory/` (`items.yaml`, `icons/`), `sprites/` (`player/`, `npcs/`, `animals/`), `objects/`, `audio/` (`music/`, `ambience/`, `sfx/`, `ui/`, `jingles/`), `ui/`, `i18n/`, and `story/` (`main.ink`, `common.ink`, `main_story.json`).
  - Referenced inside `scene.yaml` with the explicit `shared/` prefix (`shared/objects/barrel.yaml`, `shared/audio/music/theme.ogg`).

---

## 4. Phase 0 Exit Gate

- [ ] `poetry run pac info` reports `PACFramework`, `Python 3.12+`, and `Arcade 3.x`.
- [ ] `assets/config/game_config.yaml` validates cleanly via `PACGameConfig.from_file(...)`.
- [ ] `.\run_designer.cmd` opens PAC Scene Designer targeting the project root.
- [ ] `poetry run pytest` passes on `tests/test_content_validation.py`.
