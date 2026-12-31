---
id: UG-GD-ART-ASSETS
title: Art Bible, Parallax & Asset Pipeline
type: userguide
status: active
description: How to lock visual consistency with a Technical Art Bible and Anchor Images, generate multi-layer parallax backgrounds, build Object Sheets, create LPC sprites, and track audio assets.
tags: [userguide, gamedev, art-bible, parallax, sprites, audio]
---

# Art Bible, Parallax & Asset Pipeline (Phases 3 & 5)

Visual consistency across 50–100+ Scenes—especially when combining AI image generation with pixel art and LPC sprites—requires a **locked Technical Art Bible** before producing any final assets.

---

## 1. Phase 3 — Technical Art Bible (`doc/03_art_bible/`)

### `style_bible.md` (6 Mandatory Blocks)
1. **Art Style & Rendering:** Exact style lock (e.g., 16-bit LucasArts/Sierra pixel art, clean 1px dark outlines, no painterly blur, no modern anti-aliased gradients).
2. **Target Resolution & Pixel Grid:** Virtual resolution (e.g., `640×360`), crisp nearest-neighbor pixel grid, consistent character-to-door height ratio.
3. **Hex Color Palette:** Locked primary, shadow, highlight, and accent hex codes (with per-Zone variations under `doc/03_art_bible/palettes/`).
4. **Global Lighting & Mood:** Fixed light direction (e.g., warm low sun from West, cool purple ambient shadows) so exterior layers and sprites blend naturally.
5. **2D Camera & Perspective Lock:** Eye-level 2D side-scrolling projection (`0°` camera tilt), consistent horizon height (`40–45%`), walkable ground band in the lower third, and **flat front-facing orthogonal elevations** (avoiding strong central vanishing points that distort edges during scrolling).
6. **Master Anchor Images (`doc/03_art_bible/anchors/`):** Generate and visually approve 1–2 master Anchor Images (exterior & interior) *first*. Every subsequent prompt references these anchors.

### `parallax_matrix.md` (5-Layer Parallax & Alpha Rules)
Define standardized Z-layer rules for wide scrolling Scenes (e.g., `1920×360` or `2560×360` in a `640×360` viewport):

| Layer | Z-Role | Scroll Factor | Alpha / Transparency Rule | Negative Constraints |
| :--- | :--- | :--- | :--- | :--- |
| **Layer 1** | Sky, clouds, far mountains/mesas | `0.15 – 0.25` | **100% opaque** | No foreground buildings or walkable road |
| **Layer 2** | Mid-background (dunes, water tower, trees) | `0.40 – 0.55` | Continuous undulating ground + **strict PNG alpha** above horizon | No sky, no far mountains; darken/warm ground to blend with L1 |
| **Layer 3** | Main interactive buildings & walkable street | `1.00` | Walkable floor + **strict PNG alpha** above rooflines | No sky, no horizon hills/windmills behind buildings |
| **Layer 4** | Street-level props & depth-sorted objects | `1.00` | Individual transparent props / `Object Sheet` | Placed as drawables with `anchor_offset_y` / `elevation` for Y-sorting |
| **Layer 5** | Foreground framing overlay (posts, branches) | `1.20 – 1.40` | Isolated foreground elements on **strict PNG alpha** | Never obstructs core `Walkbox` readability |

> **Parallax Width Rule (`DOC-PRX-001` / `ADV-PRX-001`):** For any non-repeating layer (`repeat_x: false`, `offset_x: 0`), its effective scaled width must satisfy `scaled_w >= virtual_width + scroll_factor_x * (world_width - virtual_width)` (e.g., for a `640×360` viewport and `1920×360` world: `960 px` at `0.25`, `1280 px` at `0.50`, `1920 px` at `1.00`, `2240 px` at `1.25`). The `pacframework.testing` pytest plugin enforces this as a hard failure (`DOC-PRX-001`) for full-span background layers (`z_index < 0`) and as a non-blocking advisory (`ADV-PRX-001`) for foreground, offset, or conditional layers.

---

## 2. Phase 5 — Asset Production Pipeline

### A. Parallax Backgrounds (`assets/scenes/<zone>/<scene_id>/backgrounds/`)
1. Assemble prompts from 5 fixed blocks: `[Style Anchor]` + `[Camera/Perspective Lock]` + `[Left→Right Layer Content from scene_brief.md]` + `[Transparency & Negative Framing]` + `[Color/Lighting Sync]`.
2. **Deterministic Post-Processing (Pillow — Never Re-Run Through AI):**
   - Always use Python/Pillow scripts for exact cropping, target-height scaling, and alpha-channel verification. Re-feeding finished images into an image generator solely to crop or resize degrades pixel crispness and corrupts signage text.

### B. Static Scenery Props & Object Sheets (`objects/`)
- Pack related static props into a composite **`Object Sheet`** PNG + **`Object-Sheet Manifest`** YAML (`x`, `y`, `width`, `height` per `object_id`).
- Place scene-exclusive sheets in `assets/scenes/<zone>/<scene_id>/objects/` and reusable sheets in `assets/shared/objects/`.
- `pacdesigner`'s `ScopedAssetPicker` automatically expands `Object-Sheet Manifest` regions into individual selectable tiles.

### C. Characters & Sprites (`sprites/`)
- Generate layered Liberated Pixel Cup (LPC) characters via `pac sprite build` or `pac lpc-creator` (see [`pac` CLI Reference](../framework/cli-reference.md) and [LPC Sprite Creator Guide](../designer/lpc-sprite-creator.md)).
- Every exported character automatically writes `<char_id>.png`, `<char_id>.yaml` (`Sprite-Sheet Manifest`), `<char_id>_credits.csv`, and `<char_id>_credits.txt`.
- Store recurring characters (player, travelling NPCs) in `assets/shared/sprites/` and 1-scene-only animations/NPCs in `assets/scenes/<zone>/<scene_id>/sprites/`.

### D. Audio Direction & Cue Sheet (`doc/05_audio/`)
- Author `audio_bible.md` (musical themes, ambience, SFX palette) and `audio_cue_sheet.md` mapping every cue to `assets/shared/audio/{music,ambience,sfx,ui,jingles}/` or scene-unique `assets/scenes/<zone>/<scene_id>/audio/`.

---

## 3. Phases 3 & 5 Exit Gate

- [ ] `style_bible.md`, `parallax_matrix.md`, and master Anchor Images are locked.
- [ ] Every Scene in the active Zone has crisp, alpha-verified parallax layers, packed Object Sheets, credited character sprites, and mapped audio cues in its `Scene Bundle` / `Shared Core`.
