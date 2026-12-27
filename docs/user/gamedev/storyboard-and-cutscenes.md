---
id: UG-GD-STORYBOARD-CUTSCENES
title: Storyboard, Scene Briefs & Cutscenes
type: userguide
status: active
description: How to map Zone connectivity, author per-Scene briefs mirroring Scene Bundles 1:1, and choreograph in-scene and multi-scene Cutscenes.
tags: [userguide, gamedev, storyboard, scenes, cutscenes]
---

# Storyboard, Scene Briefs & Cutscenes (Phase 4)

Phase 4 bridges high-level story/puzzles into concrete, buildable **Scene Specifications**. Every folder under `doc/04_storyboard/zones/<zone>/<scene_id>/` mirrors its runtime `Scene Bundle` (`assets/scenes/<zone>/<scene_id>/`) 1:1.

---

## 1. World Map & Zone Continuums

### `doc/04_storyboard/world_map.md`
Maintain a master Mermaid graph showing every `Zone`, `scene_id`, and bidirectional transition (`entrance_id` ↔ exit `Hotspot`). Use this to verify that no Scene is orphaned or unreachable.

### `doc/04_storyboard/zones/<zone>/zone_overview.md`
For each Zone (5–15 Scenes), document:
- **Atmosphere & Palette:** Reference palette from `doc/03_art_bible/palettes/` and time of day.
- **Spatial Continuum:** For side-scrolling multi-screen exteriors (e.g., West → East main street), document building order, sightlines, and exterior–interior door/window correlation so interiors match exteriors visually.
- **Zone-Shared Props & Audio:** Reusable `shared/objects/` sheets and `shared/audio/` ambience/music tracks.

---

## 2. Per-Scene Brief (`zones/<zone>/<scene_id>/scene_brief.md`)

Every Scene gets one structured `scene_brief.md` containing everything needed by artists, AI generators (`scene-parallax-generator`, `scene-assembler`, `ink-narrative-writer`), and `pacdesigner`:

1. **Identity & Canvas:** `scene_id`, `zone`, world dimensions (static vs. wide parallax strip, e.g. `1920×360` in a `640×360` viewport), perspective scaling (`y_near`, `y_far`, `scale_near`, `scale_far`).
2. **Entrances & Exits:** Entrance IDs, arrival `PixelPoint`, facing direction, and target Scenes.
3. **Walkbox Plan:** Walkable floor area(s), any narrative-gated `enabled_if` Walkboxes, and ground obstacles.
4. **Parallax Layers & Visual Breakdown:** Left-to-right content description for each Z-layer (`L1` opaque sky/far → `L2` mid → `L3` main interactive buildings/ground → `L4` foreground).
5. **Props, Object Sheets & Sprites:** Table distinguishing `objects/` (scene-local props), `sprites/` (scene-exclusive animations/1-scene NPCs), and `shared/` (recurring NPCs/props).
6. **Hotspots & Interactions:** Table of `hotspot_id`, display name, supported verbs (`look`, `use`, `talk`, `pickup`, `use_item`), `walk_to` intent, and target Ink knot (`ink:<knot>`).
7. **Audio Cues:** Music, ambience, and positional audio emitters (`shared/audio/` vs. local `audio/`).
8. **In-Scene Cutscenes:** Summary or beat table of any single-scene `ActionList` choreography.

*(Store rough layout sketches, walkbox doodles, and image generation prompt logs in `zones/<zone>/<scene_id>/sketches/`.)*

---

## 3. Two-Tier Cutscene Choreography

PACFramework executes cutscenes as declarative `ActionList / Cutscene Queue` sequences authored in `scene.yaml` and visually edited in `pacdesigner`'s **Cutscene Sequencer**. Document them at the scope where they belong:

| Tier | Location | When to Use |
| :--- | :--- | :--- |
| **In-Scene Cutscene** | `zones/<zone>/<scene_id>/scene_brief.md` *(or sibling `cutscenes.md` if complex)* | Single-scene sequences triggered by a Hotspot, Ink event, or scene entry (e.g., door unlocks, NPC walks over and hands an item). |
| **Multi-Scene / Story Cutscene** | `doc/04_storyboard/cutscenes/<cutscene_id>.md` | Major narrative sequences spanning multiple Scenes or Act boundaries (Intro, Act transitions, Climax, Ending). |

### Standard Cutscene Beat Table
Author every cutscene as a deterministic step table that maps 1:1 into `pacdesigner`'s Cutscene Sequencer:

| Step | Mode | Actor / Target | Action | Parameters / Ink Knot | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `serial` | `camera` | `pan_to` | `target: [960, 180], duration: 1.5` | Focus on saloon doors |
| 2 | `parallel` | `npc_sheriff` | `walk_to` | `target: [820, 110]` | Enters from porch |
| 3 | `parallel` | `audio` | `play_sfx` | `shared/audio/sfx/door_creak.ogg` | Synced with entrance |
| 4 | `serial` | `ink` | `dialogue` | `ink:saloon_sheriff_intro` | Blocks until dismissed |

---

## 4. Phase 4 Exit Gate

- [ ] `world_map.md` has zero unreachable Scenes or broken transitions.
- [ ] Every Scene in the current Zone/Vertical Slice has a complete `scene_brief.md`.
- [ ] All cutscenes have step-by-step beat tables referencing valid actors, audio cues, and Ink knots.
