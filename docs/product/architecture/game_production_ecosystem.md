---
id: ARC-GAME-PROD-ECOSYSTEM
title: Point & Click Game Production Ecosystem Architecture
type: architecture
status: approved
description: Authoritative architecture blueprint defining the two-repository split, 7-phase game production lifecycle, canonical doc/ pre-production layout, and ownership boundaries across PACFramework CLI, Game-Dev Skills, and Project Templates.
tags: [architecture, gamedev, ecosystem, project-layout, workflow, skills]
---

# Point & Click Game Production Ecosystem Architecture

This document defines the official end-to-end production architecture for building standalone Point & Click Adventure games (scaling to 50–100+ Scenes) on top of **PACFramework** (`SPEC-FW-PROJECT-LAYOUT`) and **PAC Scene Designer** (`pacdesigner`).

For practical step-by-step guides, see the [Game Production Playbook](../../user/gamedev/README.md). For runtime directory and loader contracts, see [SPEC-FW-PROJECT-LAYOUT](../specs/fw/FW-PROJECT-LAYOUT.md).

---

## 1. Ecosystem Flow & Repository Split

```mermaid
flowchart LR
    subgraph FW["pointAndClick (PACFramework Repo)"]
        Engine["PACFramework Engine<br/>src/pacframework/"]
        Designer["PAC Scene Designer<br/>src/pacdesigner/"]
        CLI["pac CLI Tooling<br/>src/paccli/"]
        Playbook["User Playbook<br/>docs/user/gamedev/"]
    end

    subgraph GAME["Standalone Game Project (e.g. pac-demo-project)"]
        PreProd["Pre-Production Docs<br/>doc/00_concept..06_production"]
        Skills["Game-Dev Agent Skills<br/>.agents/skills/"]
        Assets["Runtime Assets<br/>assets/config, shared, scenes"]
        App["Minimal Bootstrap<br/>src/game/main.py"]
    end

    PreProd --> Skills
    Skills --> CLI
    CLI --> Assets
    Designer <--> Assets
    Assets --> App
    Engine --> App
```

### Two-Repository Separation of Concerns
- **`pointAndClick` (Engine & Generic Methodology):**
  - Owns the reusable runtime (`src/pacframework/`), visual editor (`src/pacdesigner/`), deterministic CLI (`src/paccli/`), automated content-validation plugin (`pacframework.testing.pytest_plugin`), minimal engine testbed (`demo_game/`), and generic user documentation (`docs/user/{framework,designer,gamedev}/`).
  - Never stores full production game art, storyboards, or heavy binary assets.
- **Standalone Game Project (e.g. `pac-demo-project`):**
  - Links `pacframework` via Poetry dependency (editable local path during co-development, or pinned release).
  - Strictly separates **non-runtime pre-production** (`doc/`) from **runtime-ready assets** (`assets/` following `SPEC-FW-PROJECT-LAYOUT`: `config/`, `shared/` `Shared Core`, and `scenes/[<zone>/]<scene_id>/` `Scene Bundle`s).
  - Hosts a lightweight game-production `.agents/AGENTS.md` persona and game-authoring skills (free of framework ASE engineering rules).

---

## 2. Canonical Pre-Production Layout (`doc/`)

All creative and planning artifacts live outside `assets/` in `doc/`, numbered by production order and mirroring `assets/scenes/<zone>/<scene_id>/` 1:1 in `doc/04_storyboard/zones/`:

```text
doc/
├── 00_concept/                         # Phase 1: Vision & Technical Scope
│   ├── pitch.md                        # Logline, tone, pillars, target playtime
│   └── game_scope.md                   # Target acts, Zones, scene budget, virtual resolution, languages
├── 01_story/                           # Phase 1: Narrative, World & Characters
│   ├── story_overview.md               # 3-act plot synopsis, twists, endings
│   ├── world_bible.md                  # Setting, lore, world rules, Zone overview
│   ├── characters/                     # One sheet per character (voice, bio, visual traits)
│   └── acts/                           # Dramatic beat sheets per Act/Chapter
├── 02_puzzles/                         # Phase 2: Puzzle Dependency Graphs & State SSOT
│   ├── puzzle_overview.md              # Master Mermaid Puzzle Dependency Graph (backward from goals)
│   ├── items_design.md                 # Master Inventory Item catalog (`item.<id>`, `has_item_*`, DR-006)
│   ├── state_flags.md                  # Master Ink global `VAR` registry
│   └── chains/                         # Per-act / per-Zone puzzle DAGs & anti-softlock checks
├── 03_art_bible/                       # Phase 3: Technical Art Bible & Visual Consistency
│   ├── style_bible.md                  # 6-block Art Manifest (style, resolution, hex palette, lighting, 2D camera lock)
│   ├── parallax_matrix.md              # 5-layer Z-order, scroll factors, PNG alpha & negative constraints
│   ├── anchors/                        # Locked master & exterior/interior Anchor Images
│   └── palettes/                       # Zone & time-of-day hex palettes
├── 04_storyboard/                      # Phase 4: World Map, Scene Briefs & Cutscene Scripts
│   ├── world_map.md                    # Zone & Scene transition graph (Mermaid)
│   ├── cutscenes/                      # Multi-scene / major story-beat cutscenes (Intro, Act finales, Ending)
│   └── zones/<zone>/<scene_id>/        # Mirrors `assets/scenes/<zone>/<scene_id>/` 1:1
│       ├── scene_brief.md              # Entrances, Walkbox plan, Hotspots, layers, objects, sprites, audio, Ink knots
│       ├── cutscenes.md                # (Optional) Complex in-scene ActionList choreography beat tables
│       └── sketches/                   # (Optional) Rough layout mockups & generation prompt logs
├── 05_audio/                           # Phase 5: Audio Direction & Cue Sheet
│   ├── audio_bible.md                  # Musical themes, leitmotifs, ambience & SFX direction
│   └── audio_cue_sheet.md              # Maps cues -> `assets/shared/audio/` vs. `<scene_id>/audio/`
└── 06_production/                      # Tracking & Playtest Verification
    ├── asset_tracker.md                # Per-Scene status matrix (Brief -> Art -> Scene -> Ink -> i18n -> QA)
    └── playtest_walkthrough.md         # Golden-path walkthrough & softlock regression checklist
```

### Two-Tier Cutscene Placement Rule
1. **In-Scene Cutscenes** (single-scene `ActionList` choreography triggered by a `Hotspot`, Ink event, or scene entry): documented in `doc/04_storyboard/zones/<zone>/<scene_id>/scene_brief.md` (or sibling `cutscenes.md`) as a step-by-step beat table (Trigger, Actors, Camera, Walk-To, Animation, Dialogue/Ink Knot, SFX, Wait/Parallel) and authored directly in `scene.yaml` via `pacdesigner`'s **Cutscene Sequencer**.
2. **Multi-Scene / Major Story Cutscenes** (Intro, Act transitions, Climax, Ending): flagged in `doc/01_story/acts/act_XX_<slug>.md` and choreographed in `doc/04_storyboard/cutscenes/<cutscene_id>.md` referencing all participating `scene_id`s.

---

## 3. Seven-Phase Production Lifecycle (+ Vertical Slice Rule)

> **Vertical Slice First:** Execute **Phases 0–3** globally to lock narrative, puzzle state, and visual direction, then run **Phases 4–7** end-to-end on a **1-Zone Vertical Slice (2–3 Scenes)** to verify art consistency, character scale, parallax scrolling, and Ink integration before scaling to 50–100+ Scenes.

| Phase | Focus | Primary Artifacts | Exit Gate |
| :--- | :--- | :--- | :--- |
| **0. Bootstrap** | Standalone repo, Poetry `.venv`, `assets/` (`config/`, `shared/`, `scenes/`), `doc/` skeleton, launchers | `pyproject.toml`, `assets/config/game_config.yaml`, `src/game/main.py` | `pac info` & `run_designer` launch cleanly |
| **1. Concept & Story** | Pitch, scope, 3-act plot, world lore, character sheets | `doc/00_concept/*`, `doc/01_story/*` | Core plot, cast & Zone list frozen |
| **2. Puzzles & State** | Backward-designed Mermaid Puzzle Dependency Graphs, `item.<id>` catalog, Ink `VAR` registry | `doc/02_puzzles/*`, `assets/shared/inventory/items.yaml`, `assets/shared/story/common.ink` | Zero softlocks; all `DR-006` item/Ink vars aligned |
| **3. Technical Art Bible** | 6-block Art Manifest, hex palettes, camera lock, parallax matrix, approved Anchor Images | `doc/03_art_bible/*`, `anchors/*` | Master Anchor Image visually approved |
| **4. Storyboard & Briefs** | World connectivity graph, Zone continuums, per-Scene briefs & cutscene beat tables | `doc/04_storyboard/*` | Every Scene has entrances, Hotspots, layers, props & Ink knots defined |
| **5. Asset Production** | Parallax PNGs (+ Pillow crop/alpha), Object Sheets + manifests, LPC sprites + credits, audio | `assets/scenes/<zone>/<scene_id>/{backgrounds,objects,sprites,audio}/`, `assets/shared/*` | All brief assets generated, pixel-aligned & credited |
| **6. Scene Assembly & Ink** | Author `scene.yaml` & Cutscene Sequencer in `pacdesigner`; author `story.ink` & compile `main_story.json` | `<scene_id>/{scene.yaml,story.ink}`, `assets/shared/story/main_story.json` | Scene runs in `Scene Debug View`; Ink compiles with 0 errors |
| **7. i18n, Validation & Playtest** | Author `shared/i18n/` + `<scene_id>/i18n/`, run `pacframework.testing.pytest_plugin`, execute walkthrough | `i18n/<lang>.yaml`, `doc/06_production/playtest_walkthrough.md` | `pytest --pac-game-root=.` passes; full walkthrough playable |

---

## 4. Ownership Matrix: Framework CLI vs. Skill Pack vs. Project Template

| Layer | Responsibility | Key Components |
| :--- | :--- | :--- |
| **`PACFramework` (`pac` CLI)** | Deterministic, engine-coupled tooling shared across every game project | **Existing:** `pac info`, `pac schema export`, `pac preview`, `pac lpc setup`, `pac sprite build`, `pac lpc-creator`, `pac-designer`, `pacframework.testing.pytest_plugin`.<br>**Planned (`FW-CLI`):** `pac init`, `pac story compile`, `pac object-sheet pack`, `pac image process`. |
| **Game-Dev Skill Pack** | AI-guided creative & authoring workflows with bundled Markdown/YAML templates | `story-architect`, `puzzle-designer`, `art-bible-designer`, `scene-storyboarder`, `scene-parallax-generator`, `object-sheet-builder`, `lpc-character-builder`, `scene-assembler`, `ink-narrative-writer`, `game-qa-validator`. |
| **Game Project Template** | Minimal standalone game shell instantiated per game | `pyproject.toml`, `poetry.toml`, `.gitignore`, `src/game/main.py`, `run_game.*`, `run_designer.*`, canonical `assets/` skeleton, `doc/00_concept`..`06_production` templates, game-production `.agents/AGENTS.md`, `tests/test_content_validation.py`. |
