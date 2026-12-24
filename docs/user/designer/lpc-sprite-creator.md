---
id: UG-DSN-LPC-CREATOR
title: LPC Sprite Creator
type: userguide
status: active
description: User guide for the visual 4-column LPC Sprite Creator in Scene Designer, covering entry points, layer Z-order, body-type/animation filtering, live loop animation preview, and spritesheet/manifest export.
tags: [userguide, designer, lpc, sprite-creator, spritesheet]
---

# LPC Sprite Creator

The **LPC Sprite Creator** lets you visually assemble layered Liberated Pixel Cup (`LPC`) character spritesheets with real-time animation preview and export framework-ready `Sprite-Sheet Manifest`s without manual YAML authoring.

---

## 1. Entry Points, Configuration & Loading Definitions (`F-DSN-LPC-SPRITE-CREATOR-001`)

Open the LPC Sprite Creator from any of three entry points:

1. **Menu / Toolbar:** **Tools → LPC Sprite Creator...** or the dedicated **LPC Sprite Creator** toolbar button in Zone 6.
2. **Drawing Inspector (`Create Sprite`):** Next to the sprite manifest picker on animated drawables. Exporting from this entry point automatically assigns the newly exported `<id>.yaml` `Sprite-Sheet Manifest` to the active entity.
3. **Standalone CLI:** `poetry run pac lpc-creator` (see [`pac` CLI Reference](../framework/cli-reference.md)).

### Spritesheet Resources Directory & Reloading Definitions
- **Automated Asset Setup (`pac lpc setup`):** Before first use, run `poetry run pac lpc setup` to download, flatten, verify, and license the Universal LPC spritesheet catalog into `localtools/lpc-spritesheets/` (including `CREDITS.csv`, license files, `background.png`, and initial example spritesheets).
- **Configure LPC Asset Library:** Set the local LPC spritesheet catalog directory via **Tools → Set LPC Spritesheets Directory...** (persisted in Scene Designer configuration; defaults to `localtools/lpc-spritesheets/`).
- **Edit Existing Characters (`Load Definition...`):** Opens a file dialog (defaulting to `<project>/assets/sprites/` inside Scene Designer, or the current working directory in CLI mode), loads any previously exported `<id>_definition.yaml`, and restores the character ID and all layer/sub-layer selections.

---

## 2. 4-Column Z-Order Selection Interface (`F-DSN-LPC-SPRITE-CREATOR-002`)

The dialog presents four side-by-side columns from left to right:

1. **Column 1 — Main Layers (Bottom-to-Top Z-Order):** Lists all top-level LPC categories in strict compositing order (`shadow`, `cape (behind)`, `quiver`, `backpack (back)`, `body`, `head`, `eyes`, `facial`, `beards`, `feet`, `legs`, `dress`, `torso`, `arms`, `wrists`, `shoulders`, `bauldron`, `backpack (front)`, `cape (front)`, `neck`, `hair`, `hat`, `tools`, `weapon`, `shield`) along with active sub-layer counts.
2. **Column 2 — Sub-Layers:** Dynamically displays all sub-layers of the selected main layer (for example `torso`: `bandage`, `clothes`, `chainmail`, `armour`, `jacket`, `aprons`, `waist`; `body`: `bodies`, `wound`, `prosthesis`, `tail`, `wings`) and their current selection or `<Not Selected>`.
3. **Column 3 — Asset Selector:** Provides a live search/filter bar and all matching assets for the selected sub-layer, always starting with `<Not Selected>` at the top to clear or disable that sub-layer.
4. **Column 4 — Live Animation Preview:** Renders the composited character sprite in real time as you toggle layers.

---

## 3. Body-Type & Animation-Mode Filtering (`F-DSN-LPC-SPRITE-CREATOR-003`)

Use the top filter controls to guarantee compatible layer combinations:

- **Body Type (`male`, `female`, `teen`, `muscular`, `pregnant`, `child`):**
  - Body-mesh dependent layers (`body`, `torso`, `legs`, `feet`, `arms`, `shoulders`, `bauldron`, `dress`, `shield`) filter strictly to the chosen body type.
  - Head-mounted layers (`hair`, `hat`, `eyes`, `facial`, `beards`) include unisex/`adult` styles shared across `male` and `female`.
  - Species/skin variants (such as `alien`, `orc`, `skeleton`) appear under `body` and `head` while clothing continues filtering by the underlying body mesh.
- **Animation Mode:**
  - **`Standard Only`:** Targets the canonical 21-row (`832×1344`, `64×64` frames) universal LPC layout (`spellcast` rows 0–3, `thrust` 4–7, `walk` 8–11, `slash` 12–15, `shoot` 16–19, `hurt` 20).
  - **`Include Extended Animations`:** Filters out assets that lack the required extended animation rows.

---

## 4. Live Animation Preview (`F-DSN-LPC-SPRITE-CREATOR-004`)

Column 4 displays your composited character immediately:
- **Default `loop` Animation:** Plays the 360-degree `loop` sequence (South `[0, 10]` → East `[0, 11]` → North `[0, 8]` → West `[0, 9]`) at `2.0 FPS`, matching the Scene Designer Sprite Manifest Picker.
- **Animation Controls:** Switch between `loop`, `idle_*`, `walk_*`, `wait_*`, and enabled extended animations via the dropdown, with **Play/Pause** and **Zoom** controls.

---

## 5. Exporting Spritesheet & Manifest Artifacts (`F-DSN-LPC-SPRITE-CREATOR-005`)

Click **Export Sprite** to choose a target directory (defaulting to `<project>/assets/sprites/` in Scene Designer, or the current working directory / `--output` in CLI mode). Export writes synchronized character and attribution artifacts:

| File | Contents |
| :--- | :--- |
| `<id>_sheet.png` | Final composited LPC spritesheet rendered via `lpcg-build`. |
| `<id>_definition.yaml` | Reproducible layer recipe (`character_id`, `assets_dir`, `output_path`, ordered `layers` list) that can be reopened later via `Load Definition...`. |
| `<id>.yaml` | Framework `Sprite-Sheet Manifest` (`sprite_id`, `image`, `frame_size: 64×64`, `animations`) defining `idle_north/west/south/east`, `walk_north/west/south/east`, `wait_north/west/south/east`, and `loop` using canonical LPC row/column coordinates. |
| `<id>_credits.csv` | Per-character LPC attribution rows (`filename,notes,authors,licenses,urls`) matched from `<assets_dir>/CREDITS.csv` (skipped with a warning if `CREDITS.csv` is missing/invalid). |
| `<id>_credits.txt` | Human-readable attribution summary for the character, including an `Unmatched Layers` section if any selected layers had no match in `CREDITS.csv`. |

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-LPC-SPRITE-CREATOR-001` | [DSN-LPC-SPRITE-CREATOR](../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) | `Tools` menu, toolbar, Inspector `Create Sprite` auto-assignment, LPC dir config, and `Load Definition...` |
| `F-DSN-LPC-SPRITE-CREATOR-002` | [DSN-LPC-SPRITE-CREATOR](../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) | 4-column bottom-to-top Z-order main layers, sub-layers, searchable asset list, and preview |
| `F-DSN-LPC-SPRITE-CREATOR-003` | [DSN-LPC-SPRITE-CREATOR](../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) | Body-type, species/skin, and Standard vs. Extended animation-mode catalog filtering |
| `F-DSN-LPC-SPRITE-CREATOR-004` | [DSN-LPC-SPRITE-CREATOR](../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) | Real-time composited `loop` animation preview with clip selector, Play/Pause, and Zoom |
| `F-DSN-LPC-SPRITE-CREATOR-005` | [DSN-LPC-SPRITE-CREATOR](../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) | Export of `<id>_sheet.png`, `<id>_definition.yaml`, and canonical `<id>.yaml` `Sprite-Sheet Manifest` |
