---
id: UG-GD-INDEX
title: Game Production Playbook (PACFramework)
type: userguide
status: active
description: End-to-end game production playbook for designing, authoring, assembling, and validating full Point & Click Adventure games on PACFramework.
tags: [userguide, gamedev, playbook, workflow, index]
---

# Game Production Playbook

Welcome to the **PACFramework Game Production Playbook**. While [PACFramework User Documentation](../framework/README.md) documents engine configuration and Python APIs and [PAC Scene Designer User Documentation](../designer/README.md) covers the visual editor, this playbook describes the **end-to-end production methodology** for building a complete Point & Click Adventure game from initial pitch to playable release (scaling cleanly to 50–100+ Scenes).

For the underlying architectural blueprint and CLI/Skill/Template ownership matrix, see [Game Production Ecosystem Architecture](../../product/architecture/game_production_ecosystem.md).

---

## 1. The 7-Phase Production Lifecycle

> [!TIP]
> **Vertical Slice First:** Complete **Phases 0–3** globally to lock your story, puzzle state, and visual style, then execute **Phases 4–7** on a single **1-Zone Vertical Slice (2–3 Scenes)** to verify art scale, parallax depth, walk speed, and Ink flow before scaling to dozens of Scenes.

| Phase | Guide | Core Outputs | Exit Gate |
| :--- | :--- | :--- | :--- |
| **0. Project Bootstrap** | [Project Setup & Directory Layout](./project-setup.md) | Standalone repo, Poetry `.venv`, canonical `assets/` (`config/`, `shared/`, `scenes/`), `doc/` skeleton | `pac info` & `run_designer` launch cleanly |
| **1. Concept, Story & Cast** | [Story, World & Puzzle Design](./story-and-puzzles.md) | `doc/00_concept/*`, `doc/01_story/*` | Core plot, cast & Zone list frozen |
| **2. Puzzles & State SSOT** | [Story, World & Puzzle Design](./story-and-puzzles.md) | `doc/02_puzzles/*`, `assets/shared/inventory/items.yaml`, `assets/shared/story/common.ink` | Zero softlocks; `DR-006` item/Ink vars aligned |
| **3. Technical Art Bible** | [Art Bible, Parallax & Asset Pipeline](./art-bible-and-assets.md) | `doc/03_art_bible/style_bible.md`, `parallax_matrix.md`, locked Anchor Images | Master Anchor Image visually approved |
| **4. Storyboard & Cutscenes** | [Storyboard, Scene Briefs & Cutscenes](./storyboard-and-cutscenes.md) | `doc/04_storyboard/world_map.md`, `zones/<zone>/<scene_id>/scene_brief.md`, cutscene beat tables | Every Scene has entrances, Hotspots, layers, props & Ink knots |
| **5. Asset Production** | [Art Bible, Parallax & Asset Pipeline](./art-bible-and-assets.md) | Parallax PNGs, Object Sheets + manifests, LPC sprites + credits, audio cues | Assets transparent, pixel-aligned & credited |
| **6. Scene Assembly & Ink** | [Narrative, Scene Assembly & QA](./narrative-assembly-and-qa.md) | `<scene_id>/{scene.yaml,story.ink}`, compiled `assets/shared/story/main_story.json` | Scene runs in `Scene Debug View`; Ink compiles cleanly |
| **7. i18n, QA & Playtest** | [Narrative, Scene Assembly & QA](./narrative-assembly-and-qa.md) | `shared/i18n/` + `<scene_id>/i18n/`, golden-path walkthrough, automated pytest validation | `pytest --pac-game-root=.` green & walkthrough playable |

---

## 2. AI-Assisted Skill Workflow Map

Each phase pairs with dedicated game-authoring skills inside your standalone game repository (`.agents/skills/`):

| Phase | Target Skill | Primary Role |
| :--- | :--- | :--- |
| Phase 1 | `story-architect` | Authors Pitch, Scope, Story Overview, World Bible, Character sheets, and Act beats |
| Phase 2 | `puzzle-designer` | Builds Mermaid Puzzle Dependency Graphs, audits softlocks, syncs `items.yaml` & `common.ink` |
| Phase 3 | `art-bible-designer` | Locks 6-block `style_bible.md`, `parallax_matrix.md`, hex palettes, and master Anchor Images |
| Phase 4 | `scene-storyboarder` | Creates `world_map.md`, `zone_overview.md`, per-Scene `scene_brief.md`, and cutscene beat tables |
| Phase 5 | `scene-parallax-generator` | Generates L1 opaque + L2–L4 transparent parallax PNGs with Pillow post-processing |
| Phase 5 | `object-sheet-builder` | Packs static props into `Object Sheet` PNGs and generates `Object-Sheet Manifest` YAML |
| Phase 5 | `lpc-character-builder` | Builds character spritesheets, manifests, and LPC credits via `pac sprite build` |
| Phase 6 | `scene-assembler` | Scaffolds schema-valid `scene.yaml` (layers, drawables, Hotspots, cutscenes) for `pacdesigner` |
| Phase 6 | `ink-narrative-writer` | Writes `<scene_id>/story.ink`, registers `INCLUDE` in `main.ink`, and compiles Ink |
| Phase 7 | `game-qa-validator` | Audits `i18n` catalogs, executes `pacframework.testing.pytest_plugin`, updates `asset_tracker.md` |

---

## Playbook Chapters

1. **[Project Setup & Directory Layout](./project-setup.md)**
2. **[Story, World & Puzzle Design](./story-and-puzzles.md)**
3. **[Storyboard, Scene Briefs & Cutscenes](./storyboard-and-cutscenes.md)**
4. **[Art Bible, Parallax & Asset Pipeline](./art-bible-and-assets.md)**
5. **[Narrative, Scene Assembly & QA](./narrative-assembly-and-qa.md)**
