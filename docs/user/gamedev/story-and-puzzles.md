---
id: UG-GD-STORY-PUZZLES
title: Story, World & Puzzle Design
type: userguide
status: active
description: How to author Concept, Story Bible, Characters, Puzzle Dependency Graphs, Inventory Items, and Ink state flags before producing art or code.
tags: [userguide, gamedev, story, puzzles, ink, inventory]
---

# Story, World & Puzzle Design (Phases 1 & 2)

Great Point & Click Adventures lock **story beats**, **puzzle dependencies**, and **global state variables** *before* generating backgrounds or writing dialogue scripts. Fixing a puzzle softlock in Markdown takes minutes; fixing it after painting 10 parallax scenes takes days.

---

## 1. Phase 1 — Concept, Story & Cast (`doc/00_concept/`, `doc/01_story/`)

### Concept (`doc/00_concept/`)
- **`pitch.md`:** 1-paragraph logline, genre/tone, 3–5 core pillars, target playtime, and key inspirations.
- **`game_scope.md`:** Hard production budget — number of Acts, Zones, target Scene count, virtual resolution (e.g. `640×360` pixel-perfect or `1920×1080`), supported `i18n` languages, and Vertical Slice Zone selection.

### Story & World (`doc/01_story/`)
- **`story_overview.md`:** High-level 3-act synopsis, inciting incident, midpoint turn, climax, and ending(s).
- **`world_bible.md`:** Setting, lore, world rules, chronology, and a concise table of **Zones** (each mapping to `assets/scenes/<zone>/`).
- **`characters/<char_id>.md`:** One sheet per major character (`player.md`, `sheriff.md`, etc.) covering role, motivation, speech/voice style, visual appearance (used directly by `lpc-character-builder`), and which Scenes they appear in (`shared/sprites/` vs. scene-local `sprites/`).
- **`acts/act_XX_<slug>.md`:** Dramatic beat sheet per Act, explicitly flagging any **major multi-scene cutscenes** (Intro, Act transitions, Finale).

---

## 2. Phase 2 — Puzzle Dependency Graphs & State SSOT (`doc/02_puzzles/`)

### Backward Puzzle Design (`puzzle_overview.md`, `chains/*.md`)
Design every puzzle chain **backwards from the Act goal** using Mermaid flowcharts (Ron Gilbert's Puzzle Dependency Chart method):

```mermaid
flowchart TD
    G["Goal: Enter Sheriff's Office"]
    G --> P1["Unlock Office Door"]
    P1 --> I1["Obtain item.brass_key"]
    P1 --> F1["Distract Deputy (flag: deputy_distracted)"]
    I1 --> P2["Trade Coffee with Bartender"]
    F1 --> P3["Ring Church Bell"]
```

For every chain, verify:
- **No Unwinnable States (Softlocks):** Consumed items cannot be needed later; locked-out Scenes never hold required items.
- **Fair Signposting:** Every non-obvious solution has at least two diegetic clues (visual prop, `Look` text, or NPC dialogue).
- **Parallelism:** Avoid long strictly linear corridors; give the player 2–3 open sub-goals per Act.

### Master Inventory Item Catalog (`items_design.md`)
Document every `Inventory Item` before creating `assets/shared/inventory/items.yaml`. Strictly follow **`DR-006`** (Inventory Item Naming & Narrative Variable Duality):
- Canonical Item ID: `item.<identifier>` (e.g. `item.brass_key`)
- Matching Ink boolean variable: `VAR has_item_<identifier> = false` (e.g. `VAR has_item_brass_key = false`)
- Record: **Item ID**, **Display Name**, **Found In (`scene_id`)**, **Used On (`scene_id` / `hotspot_id`)**, **Consumed?**, **Icon Asset Path**.
- **Item Consumption & Trades:** Use `# EVENT: REMOVE_ITEM(item.<identifier>)` in Ink to remove consumed/traded items and synchronize `has_item_<identifier> = false` in one line.
- **Item-on-Item Combining:** Declare symmetric item crafting recipes under top-level `combinations:` in `assets/shared/inventory/items.yaml` (`items: [item.a, item.b]`, `action: "ink:<knot>"`).

### Master Ink State Flags (`state_flags.md`)
Maintain a single registry of every global Ink `VAR` (booleans, counters, enums) with initial values, which Scene sets it, and which Scene/Walkbox `enabled_if` reads it. Sync this directly into `assets/shared/story/common.ink` so Scene Ink writers never invent conflicting variable names.

---

## 3. Phases 1–2 Exit Gate

- [ ] `pitch.md`, `game_scope.md`, `story_overview.md`, `world_bible.md`, and core character sheets are approved.
- [ ] All Vertical Slice puzzle chains are diagrammed in Mermaid with zero softlocks.
- [ ] `assets/shared/inventory/items.yaml` and `assets/shared/story/common.ink` are synchronized with `items_design.md` and `state_flags.md` (`DR-006`).
