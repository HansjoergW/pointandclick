---
id: IDEA-GAME-PROD-BACKLOG
title: "Point & Click Game Production Ecosystem & Template Backlog"
type: general
status: draft
description: "Phased roadmap and complete artifact inventory (skills, pac CLI commands, project template components, and user documentation) for establishing the end-to-end game production workflow via pac-demo-project."
tags: [ideas, backlog, gamedev, template, skills, cli]
---

# Point & Click Game Production Ecosystem & Template Backlog

> **Purpose:** Captures the ordered roadmap and complete artifact inventory (Game-Dev Skills, `pac` CLI commands, Project Template components, and `docs/user/gamedev/` Playbook) to be developed and battle-tested while building `pac-demo-project` (`C:\ieu\projects\pac-demo-project`) on top of `PACFramework` (`SPEC-FW-PROJECT-LAYOUT`).
>
> **Official Architecture & Playbook:** See [Game Production Ecosystem Architecture](../product/architecture/game_production_ecosystem.md) and [Game Production Playbook](../user/gamedev/README.md).

---

## 1. Strategic Split Across Repositories

| Repository | Role | Owns |
| :--- | :--- | :--- |
| **`pointAndClick`** (`PACFramework`) | Reusable Engine, Visual Editor, CLI & Generic Methodology | `src/pacframework/`, `src/pacdesigner/`, `src/paccli/`, `demo_game/` (minimal engine testbed), `docs/user/gamedev/` (generic game-production playbook) |
| **`pac-demo-project`** | Living Reference Game & Future Starter Template | Concrete `doc/00_concept`..`06_production`, `assets/` (`config/`, `shared/`, `scenes/`), game-authoring `.agents/AGENTS.md` & `.agents/skills/` (battle-tested on a real Vertical Slice, later packaged as template/plugin) |

---

## 2. Canonical `doc/` Pre-Production Structure (Including Cutscenes)

```text
doc/
├── 00_concept/                         # Phase 1: Vision & Technical Scope
│   ├── pitch.md                        # Logline, genre/tone, pillars, playtime, inspirations
│   └── game_scope.md                   # Target acts, zones, scene count, virtual resolution, languages
│
├── 01_story/                           # Phase 1: Plot, World & Characters
│   ├── story_overview.md               # 3-act synopsis, dramatic arc, twists, endings
│   ├── world_bible.md                  # Setting, lore, rules, timeline, Zone overview
│   ├── characters/                     # One sheet per character (voice, bio, relationships, visual traits)
│   │   ├── player.md
│   │   └── <npc_id>.md
│   └── acts/                           # Dramatic beat sheets per Act/Chapter (flags major story cutscenes)
│       └── act_01_<slug>.md
│
├── 02_puzzles/                         # Phase 2: Puzzle Dependency Graphs & State SSOT
│   ├── puzzle_overview.md              # Master Mermaid Puzzle Dependency Graph (backward from goals)
│   ├── items_design.md                 # Master Inventory Item catalog (`item.<id>`, origin, uses, `has_item_*`)
│   ├── state_flags.md                  # Master Ink global `VAR` registry (SSOT before Ink scripting)
│   └── chains/                         # Detailed per-act / per-zone puzzle DAGs & anti-softlock checks
│       └── act_01_<chain>.md
│
├── 03_art_bible/                       # Phase 3: Technical Art Bible & Visual Consistency
│   ├── style_bible.md                  # 6-block Art Manifest (pixel style, resolution, hex palette, lighting, 2D camera lock)
│   ├── parallax_matrix.md              # 5-layer Z-order, scroll factors, PNG alpha & negative constraints
│   ├── anchors/                        # Locked master & exterior/interior Anchor Images
│   └── palettes/                       # Zone & time-of-day hex palettes
│
├── 04_storyboard/                      # Phase 4: World Map, Scene Breakdowns & Cutscene Scripts
│   ├── world_map.md                    # Zone & Scene transition graph (Mermaid)
│   ├── cutscenes/                      # Multi-scene / major story-beat cutscenes (Intro, Act finales, Ending)
│   │   └── <cutscene_id>.md            # Trigger, participating scenes/actors, camera/walk/dialog/SFX beat table
│   └── zones/                          # Mirrors `assets/scenes/<zone>/<scene_id>/` 1:1
│       └── <zone>/
│           ├── zone_overview.md        # Zone mood, spatial continuum (West->East), shared props
│           └── <scene_id>/
│               ├── scene_brief.md      # Entrances, walkbox plan, hotspots, layers, objects, sprites, audio, Ink knots, in-scene cutscenes
│               ├── cutscenes.md        # (Optional) Detailed choreography beat tables when a scene has complex in-scene cutscenes
│               └── sketches/           # (Optional) Rough layout sketches, walkbox mockups, prompt logs
│
├── 05_audio/                           # Phase 5: Audio Direction & Cue Sheet
│   ├── audio_bible.md                  # Musical themes, leitmotifs, ambience layers, SFX style
│   └── audio_cue_sheet.md              # Maps cues -> `assets/shared/audio/` vs. `<scene_id>/audio/`
│
└── 06_production/                      # Tracking & Playtest Verification
    ├── asset_tracker.md                # Per-Scene status matrix (Brief -> Art -> Scene YAML -> Ink -> Cutscenes -> i18n -> QA)
    └── playtest_walkthrough.md         # Golden-path walkthrough & softlock regression checklist
```

### Cutscene Design Rule (Two-Tier Placement)
- **In-Scene Cutscenes** (single-scene `ActionList` choreography triggered by hotspot, Ink event, or scene entry — e.g., NPC enters saloon, door unlocks & swings open): defined in `doc/04_storyboard/zones/<zone>/<scene_id>/scene_brief.md` (or sibling `cutscenes.md` if complex) as a step-by-step beat table (Trigger, Actors, Camera, Walk-To, Animation, Dialogue/Ink Knot, SFX, Parallel/Wait), then authored directly in `scene.yaml` and refined in `pacdesigner`'s **Cutscene Sequencer**.
- **Multi-Scene / Major Story Cutscenes** (Intro, Act transitions, Climax, Ending): flagged in `doc/01_story/acts/act_XX_<slug>.md` and choreographed in `doc/04_storyboard/cutscenes/<cutscene_id>.md` referencing the participating `scene_id`s and transitions.

---

## 3. Complete Artifact Inventory

### A. Project Template Components (`pac-demo-project` → future `pac init`)
| ID | Artifact | Purpose | Status |
| :--- | :--- | :--- | :--- |
| `TPL-01` | `pyproject.toml`, `poetry.toml`, `.gitignore` | Standalone Python 3.12+ / Poetry `.venv` setup with `pacframework` & `pyside6` | Done (`pac-demo-project`) |
| `TPL-02` | `src/game/main.py`, `run_game.{cmd,ps1}`, `run_designer.{cmd,ps1}` | Minimal `GameWindow` bootstrap and Windows launchers | Done (`pac-demo-project`) |
| `TPL-03` | Canonical `assets/` skeleton + starter `assets/config/game_config.yaml` | `SPEC-FW-PROJECT-LAYOUT` Scene-Bundle + Shared-Core layout | Done (`pac-demo-project`) |
| `TPL-04` | `doc/00_concept` .. `doc/06_production` folder skeleton + Markdown templates | Standardized chapter structures for pitch, story, characters, puzzles, art bible, scene briefs, cutscenes, audio, tracker | Done (`pac-demo-project`, `5d2d318`) |
| `TPL-05` | `.agents/AGENTS.md` (Game-Production Persona) | Lightweight game-authoring agent directives (points to `style_bible.md`, `state_flags.md`, `SPEC-FW-PROJECT-LAYOUT`, and game-dev skills) | Done (`pac-demo-project`, `5d2d318`) |
| `TPL-06` | `tests/test_content_validation.py` | Pre-wired pytest suite running `pacframework.testing.pytest_plugin` against the game project | Done (`pac-demo-project`, `5d2d318`) |

### B. Game-Authoring Agent Skills (`.agents/skills/` → future Reusable Plugin)
Each skill bundles its own Markdown/YAML templates under `resources/` and deterministic helper scripts under `scripts/` where applicable.

| ID | Skill Name | Phase | Core Responsibility & Outputs | Status |
| :--- | :--- | :--- | :--- | :--- |
| `SKL-00a` | `init-session` | All | Fast game-production session onboarding (git, `pac info`, creative SSOT lock status, `asset_tracker.md`, built `Scene Bundle`s) | Done (`pac-demo-project`) |
| `SKL-00b` | `pacframework-docs` | All | Authoritative lookup of `PACFramework`, `PAC Scene Designer`, and Playbook user docs via `pac docs` CLI | Done (`TASK-327`, Option A) |
| `SKL-01` | `story-architect` | Phase 1 | Interactive authoring of `pitch.md`, `game_scope.md`, `story_overview.md`, `world_bible.md`, `characters/*.md`, `acts/*.md` | Done (`TASK-328`, `pac-demo-project`) |
| `SKL-02` | `puzzle-designer` | Phase 2 | Backward-designed Mermaid Puzzle Dependency Graphs (`02_puzzles/`), anti-softlock audit, `DR-006` sync to `items.yaml` & `common.ink` | Done (`TASK-328`, `pac-demo-project`) |
| `SKL-03` | `art-bible-designer` | Phase 3 | Authors `style_bible.md`, `parallax_matrix.md`, hex palettes, and locks master **Anchor Images** (Dual-Mode: Prompt-Export default + optional `image-generator`) | Done (`TASK-328`, `pac-demo-project`) |
| `SKL-04` | `scene-storyboarder` | Phase 4 | Builds `world_map.md`, `zone_overview.md`, per-scene `scene_brief.md`, and cutscene beat tables (`cutscenes.md` / `04_storyboard/cutscenes/`) | Done (`TASK-330`, `pac-demo-project`) |
| `SKL-05` | `scene-parallax-generator` | Phase 5 | Generates L1 opaque + L2/L3/L5 transparent PNGs from `style_bible.md` + `anchors/` + `scene_brief.md` + Pillow crop/alpha post-processing → `<scene_id>/backgrounds/` | Done (`TASK-330`, `pac-demo-project`) |
| `SKL-06` | `object-sheet-builder` | Phase 5 | Generates/crops static props, packs composite `Object Sheet` PNG via Pillow, writes `Object-Sheet Manifest` YAML → `<scene_id>/objects/` or `shared/objects/` | Done (`TASK-330`, `pac-demo-project`) |
| `SKL-07` | `lpc-sprite-builder` | Phase 5 | Translates `characters/<npc_id>.md` into LPC config and runs `pac sprite build` → `shared/sprites/` (or `<scene_id>/sprites/`) + LPC credits | Done (`TASK-330`, `pac-demo-project`) |
| `SKL-08` | `scene-assembler` | Phase 6 | Scaffolds schema-valid `scene.yaml` (layers, drawables, hotspots, entrances, audio, initial `cutscenes` ActionLists) from `scene_brief.md` + assets for fine-tuning in `pacdesigner` | Planned |
| `SKL-09` | `ink-narrative-writer` | Phase 6 | Authors `<scene_id>/story.ink` from `scene_brief.md` + `characters/*.md` + `state_flags.md`, registers `INCLUDE` in `shared/story/main.ink`, compiles & checks vars | Planned |
| `SKL-10` | `game-qa-validator` | Phase 7 | Checks `i18n` catalog completeness (`shared/i18n/` + `<scene_id>/i18n/`), runs `pytest --pac-game-root=.`, updates `asset_tracker.md` & playtest walkthrough | Planned |

### C. `pac` CLI Commands & Deterministic Framework Tools (`pointAndClick/src/paccli/`)
| ID | CLI Command / Tool | Phase | Purpose | Status |
| :--- | :--- | :--- | :--- | :--- |
| `CLI-01` | `pac init <project_name>` | Phase 0 | Scaffolds complete standalone game project (`pyproject.toml`, `assets/`, `doc/` templates, `src/game/main.py`, launchers, `tests/`) | Planned (after Vertical Slice) |
| `CLI-02` | `pac story compile` | Phase 6 | Compiles `assets/shared/story/main.ink` → `assets/shared/story/main_story.json` via `inklecate` with clear error diagnostics | Planned |
| `CLI-03` | `pac object-sheet pack` | Phase 5 | Packs a directory of transparent prop PNGs into a single `Object Sheet` PNG + auto-generates `Object-Sheet Manifest` YAML | Planned |
| `CLI-04` | `pac image process` | Phase 5 | Deterministic Pillow utility for parallax strip cropping, target-height resizing, PNG alpha verification, and pixel-grid checks | Planned |
| `CLI-05` | `pac docs` (`list` / `read` / `search` / `path`) | All | Resolves and queries package-bundled `docs/user/{framework,designer,gamedev}/` from the installed `pacframework` distribution (editable or wheel) | Done (`TASK-327`) |

### D. User Documentation (`pointAndClick/docs/user/gamedev/`)
| ID | Document Path | Purpose | Status |
| :--- | :--- | :--- | :--- |
| `DOC-01` | `docs/user/gamedev/README.md` | End-to-end 7-Phase Game Production Playbook overview, Vertical-Slice strategy & Skill Map | Done (`TASK-326`) |
| `DOC-02` | `docs/user/gamedev/project-setup.md` | Standalone repo setup, Poetry `.venv`, `doc/` vs. `assets/` Scene-Bundle + Shared-Core conventions | Done (`TASK-326`) |
| `DOC-03` | `docs/user/gamedev/story-and-puzzles.md` | Authoring Pitch, Story Overview, Characters, Puzzle Dependency Graphs (Mermaid), `items_design.md` & `state_flags.md` (`DR-006`) | Done (`TASK-326`) |
| `DOC-04` | `docs/user/gamedev/storyboard-and-cutscenes.md` | World Map, Zone Continuums, `scene_brief.md` breakdowns, and Two-Tier Cutscene choreography (in-scene vs. multi-scene) | Done (`TASK-326`) |
| `DOC-05` | `docs/user/gamedev/art-bible-and-assets.md` | Technical Art Bible (`style_bible.md` + Anchor Images), 5-Layer Parallax Matrix, Pillow post-processing, Object Sheets, LPC Sprites & Audio | Done (`TASK-326`) |
| `DOC-06` | `docs/user/gamedev/narrative-assembly-and-qa.md` | Assembling `scene.yaml` & Cutscene Sequencer in `pacdesigner`, Ink `story.ink` composition, distributed `i18n`, and automated content validation | Done (`TASK-326`) |

---

## 4. Phased Execution Backlog (Recommended Order)

> **Guiding Principle:** Build skills and CLI helpers **just-in-time** while executing a real **2–3 Scene Vertical Slice** in `pac-demo-project`, so every template, prompt, and tool is validated against real production friction before being generalized.

### Stage 0: Foundation & Playbook Documentation *(Completed in `TASK-326`)*
- [x] **B-01:** Author `pointAndClick/docs/user/gamedev/` (`DOC-01`..`DOC-06`) and link it from root `README.md`.
- [x] **B-02:** Scaffold `pac-demo-project/doc/00_concept` .. `doc/06_production` with clean starter Markdown templates (`TPL-04`), `pac-demo-project/.agents/AGENTS.md` (`TPL-05`), and `pac-demo-project/tests/test_content_validation.py` (`TPL-06`).

### Stage 1: Concept, Story, Puzzles & Art Bible *(Vertical Slice Pre-Production — Completed)*
**Tooling & Skills Provisioning:**
- [x] **B-03a:** Build `story-architect` (`SKL-01`), `puzzle-designer` (`SKL-02`), and `art-bible-designer` (`SKL-03`, Dual-Mode Anchor workflow) in `pac-demo-project`, plus auto-detected `pacframework.testing` pre-production validators (`F-FW-TESTING-005`) *(Completed in `TASK-328`)*.

**Execution in `pac-demo-project`:**
- [x] **B-03b:** Run `/story-architect` to author `pac-demo-project`'s Concept, Story Overview, World Bible, and initial Character sheets (`doc/00_concept/`, `doc/01_story/`).
- [x] **B-04b:** Run `/puzzle-designer` to design the Vertical Slice Puzzle Dependency Graph (`doc/02_puzzles/`) and sync `assets/shared/inventory/items.yaml` and `assets/shared/story/common.ink`.
- [x] **B-05b:** Run `/art-bible-designer` to lock `doc/03_art_bible/style_bible.md`, `parallax_matrix.md`, palettes, and visually approved master **Anchor Images**.

### Stage 2: Storyboard, Cutscenes & Asset Production *(Vertical Slice Media)*
**Tooling & Skills Provisioning:**
- [x] **B-06a:** Build `scene-storyboarder` (`SKL-04`) with `world_map.md`, `zone_overview.md`, `scene_brief.md`, and Two-Tier Cutscene templates *(Completed in `TASK-330`)*.
- [x] **B-07a:** Build `scene-parallax-generator` (`SKL-05`, Dual-Mode) + Pillow post-processing helper (prototyping `CLI-04`) *(Completed in `TASK-330`)*.
- [x] **B-08a:** Build `object-sheet-builder` (`SKL-06`, prototyping `CLI-03`) and upgrade `lpc-sprite-builder` (`SKL-07`) *(Completed in `TASK-330`)*.

**Execution in `pac-demo-project`:**
- [x] **B-06b:** Author `world_map.md`, `zone_overview.md`, `scene_brief.md` for the 2–3 Vertical Slice scenes, plus 1 sample in-scene cutscene choreography *(Completed in `pac-demo-project`)*.
- [ ] **B-07b:** Generate and post-process parallax layers into `assets/scenes/<zone>/<scene_id>/backgrounds/`.
- [ ] **B-08b:** Produce scene props (`Object Sheet` + manifest) and player/NPC LPC sprites + credits.

### Stage 3: Scene Assembly, Cutscenes, Ink & QA *(Playable Vertical Slice)*
**Tooling & Skills Provisioning:**
- [ ] **B-09a:** Implement `pac story compile` (`CLI-02`) in `pointAndClick` (`src/paccli/`) *(Note: `pac docs` / `CLI-05` already completed in `TASK-327`)*.
- [ ] **B-10a:** Build `scene-assembler` (`SKL-08`), `ink-narrative-writer` (`SKL-09`), and `game-qa-validator` (`SKL-10`).

**Execution in `pac-demo-project`:**
- [ ] **B-10b:** Assemble the 2–3 Vertical Slice scenes (`scene.yaml` + `story.ink` + cutscene), refine visually in `pacdesigner`, and playtest via `run_game`.
- [ ] **B-11b:** Author `shared/i18n/` + `<scene_id>/i18n/`, verify `pytest -p pacframework.testing.pytest_plugin --pac-game-root=.`, and complete `doc/06_production/playtest_walkthrough.md`.

### Stage 4: Productization *(Promote Proven Tools into `PACFramework` & Reusable Template)*
**Framework CLI & Plugin Provisioning (`pointAndClick`):**
- [ ] **B-12a:** Promote proven Pillow utilities into `pac image process` (`CLI-04`) and `pac object-sheet pack` (`CLI-03`) in `pointAndClick`.
- [ ] **B-13a:** Implement `pac init <project_name>` (`CLI-01`) in `pointAndClick` generating the proven `TPL-01`..`TPL-06` layout directly.
- [ ] **B-14a:** Package the proven `SKL-00a`..`SKL-10` skills into a reusable Antigravity Game-Dev Plugin (or synced template pack) and update `docs/user/gamedev/` with final lessons learned.

**Verification via Fresh Project Bootstrap:**
- [ ] **B-14b:** Smoke-test `pac init` + Game-Dev Plugin end-to-end on a fresh sandbox project (and verify parity with `pac-demo-project`).
