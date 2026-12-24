---
id: SPEC-DSN-LPC-SPRITE-CREATOR
context_id: DSN-LPC-SPRITE-CREATOR
title: "LPC Sprite Creator UI & PacDesigner Integration"
type: specification
status: ACTIVE
description: "Defines the 4-column LPC Sprite Creator UI, Z-order layer/sub-layer stack, body-type and animation-mode filtering, live preview, PacDesigner integration, and artifact export."
last_updated: 2026-11-13
tags: [specification, designer, lpc, sprite-creator, ui]
related_specs:
  - SPEC-FW-LPC-CLI
---

# SPEC-DSN-LPC-SPRITE-CREATOR: LPC Sprite Creator UI & PacDesigner Integration

## Context

### Scope & Boundaries
- **In Scope:** The visual LPC Sprite Creator dialog/window in PacDesigner, 4-column layer/sub-layer/asset selection UI, body-type and animation-mode filtering, live animation preview, PacDesigner entry points (`Tools` menu and Inspector `Create Sprite` button), and export of `<id>_sheet.png`, `<id>_definition.yaml`, and `<id>.yaml`.
- **Out of Scope:** CLI asset downloading/conversion (`localtools/lpc-spritesheets/`) and standalone CLI launching, which are governed by `SPEC-FW-LPC-CLI`.

### Narrative Story
> **As a** game designer using PacDesigner,
> **I want to** visually assemble LPC character spritesheets from layered assets with live animation preview,
> **So that** I can create, edit, and immediately assign framework-ready character sprites without manual YAML editing or CLI scripting.

### Related Specifications
- [SPEC-FW-LPC-CLI](../fw/FW-LPC-CLI.md) — Provides CLI asset setup (`localtools/lpc-spritesheets/`) and standalone launch entry point.

---

## Features

### F-DSN-LPC-SPRITE-CREATOR-001: PacDesigner Entry Points & Definition Loading
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e2ab5`

The LPC Sprite Creator is accessible directly from PacDesigner via `Tools -> LPC Sprite Creator...` and via a `Create Sprite` button in the Sprite/Entity Inspector. Existing `<id>_definition.yaml` files can be loaded to restore and modify previously created characters.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-LPC-SPRITE-CREATOR-001-C-001` | `Tools -> LPC Sprite Creator...` and a dedicated toolbar button (`sprite-creator.svg` in the Tools zone) open the creator dialog/window; creating from the Inspector `Create Sprite` button (next to Open/Browse for animated drawables) automatically assigns the exported `<id>.yaml` to the active entity upon export. | `IMPLEMENTED` | `true` | `2a8db` |
| `F-DSN-LPC-SPRITE-CREATOR-001-C-002` | `Load Definition...` opens a file dialog (defaulting to `<project>/assets/sprites/` in PacDesigner or the current working directory in CLI mode), parses the selected `<id>_definition.yaml`, and restores the character ID, layers, and sub-layer selections in the UI. | `IMPLEMENTED` | `true` | `a00af` |
| `F-DSN-LPC-SPRITE-CREATOR-001-C-003` | The LPC spritesheet resources directory is configurable via `Tools -> Set LPC Spritesheets Directory...` (not hardcoded) and persisted in PacDesigner's saved configuration (defaulting to `localtools/lpc-spritesheets/` if unset). | `IMPLEMENTED` | `true` | `d7227` |

---

### F-DSN-LPC-SPRITE-CREATOR-002: 4-Column Layer, Sub-Layer & Asset Selection UI
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `cf987`
- **References:** [Ref: UI Mockup 01](#ref-ui-mockup-01)

The editor presents a 4-column layout: (1) Main Layers in canonical bottom-to-top Z-order, (2) Sub-Layers for the selected main layer, (3) Asset Selector for the selected sub-layer, and (4) Live Animation Preview.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-LPC-SPRITE-CREATOR-002-C-001` | Column 1 lists all 23 top-level LPC categories in strict bottom-to-top Z-order (`shadow`, `cape (behind)`, `quiver`, `backpack (back)`, `body`, `head`, `eyes`, `facial`, `beards`, `feet`, `legs`, `dress`, `torso`, `arms`, `wrists`, `shoulders`, `bauldron`, `backpack (front)`, `cape (front)`, `neck`, `hair`, `hat`, `tools`, `weapon`, `shield`) with active sub-layer counts. | `IMPLEMENTED` | `true` | `7c193` |
| `F-DSN-LPC-SPRITE-CREATOR-002-C-002` | Column 2 dynamically displays all sub-layers of the selected main layer (e.g., `torso`: `bandage`, `clothes`, `chainmail`, `armour`, `jacket`, `aprons`, `waist`; `body`: `bodies`, `wound`, `prosthesis`, `tail`, `wings`) and their current selection or `<Not Selected>`. | `IMPLEMENTED` | `true` | `c0ef6` |
| `F-DSN-LPC-SPRITE-CREATOR-002-C-003` | Column 3 displays a search/filter bar and all matching assets for the selected sub-layer, always starting with `<Not Selected>` as the first entry to disable/clear that sub-layer. | `IMPLEMENTED` | `true` | `ee159` |

---

### F-DSN-LPC-SPRITE-CREATOR-003: Body-Type & Animation-Mode Filtering
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `17c45`

The asset catalog filters available layers by the selected Body Type (`male`, `female`, `teen`, `muscular`, `pregnant`, `child`) and Animation Mode (`Standard Only` vs. `Include Extended Animations`).

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-LPC-SPRITE-CREATOR-003-C-001` | Body-mesh dependent layers (`body`, `torso`, `legs`, `feet`, `arms`, `shoulders`, `bauldron`, `dress`, `shield`) filter strictly by the selected Body Type; head-mounted layers (`hair`, `hat`, `eyes`, `facial`, `beards`) include `adult`/unisex styles shared across `male` and `female`. | `IMPLEMENTED` | `true` | `c2a6e` |
| `F-DSN-LPC-SPRITE-CREATOR-003-C-002` | Species/skin variants (e.g., `alien`, `orc`, `skeleton`) are exposed as `body` and `head` variants while clothing continues to filter by the underlying body shape. | `IMPLEMENTED` | `true` | `aa4d1` |
| `F-DSN-LPC-SPRITE-CREATOR-003-C-003` | Standard mode targets the 21-row (`832x1344`, `64x64` frames) universal LPC layout (`spellcast` 0-3, `thrust` 4-7, `walk` 8-11, `slash` 12-15, `shoot` 16-19, `hurt` 20); Extended mode filters out assets lacking the required extended animation rows. | `IMPLEMENTED` | `true` | `4db7f` |

---

### F-DSN-LPC-SPRITE-CREATOR-004: Live Animation Preview
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e7e39`
- **References:** [Ref: UI Mockup 01](#ref-ui-mockup-01)

Column 4 renders the composited character sprite in real time, defaulting to the `loop` turntable animation while allowing inspection of all standard and extended animations.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-LPC-SPRITE-CREATOR-004-C-001` | Preview defaults to `loop` (360-degree turntable: South `[0,10]`, East `[0,11]`, North `[0,8]`, West `[0,9]`) at 2.0 FPS, matching the PacDesigner Sprite Selector. | `IMPLEMENTED` | `true` | `94d64` |
| `F-DSN-LPC-SPRITE-CREATOR-004-C-002` | An animation dropdown allows switching between `loop`, `idle_*`, `walk_*`, `wait_*`, and enabled extended animations, with Play/Pause and Zoom controls. | `IMPLEMENTED` | `true` | `36d97` |

---

### F-DSN-LPC-SPRITE-CREATOR-005: Spritesheet & Manifest Export
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `93856`

Exporting generates the composited PNG spritesheet, the layer recipe YAML, and the framework animation manifest YAML in the target character directory.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-LPC-SPRITE-CREATOR-005-C-001` | Export produces three files: `<id>_sheet.png` (composited via `lpcg-build`), `<id>_definition.yaml` (`character_id`, `assets_dir`, `output_path`, ordered `layers` list), and `<id>.yaml` (`sprite_id`, `image`, `frame_size: 64x64`, `animations`). | `IMPLEMENTED` | `true` | `4fe1e` |
| `F-DSN-LPC-SPRITE-CREATOR-005-C-002` | `<id>.yaml` must define `idle_north/west/south/east`, `walk_north/west/south/east`, `wait_north/west/south/east`, and `loop` using canonical LPC row/column coordinates. | `IMPLEMENTED` | `true` | `a3262` |
| `F-DSN-LPC-SPRITE-CREATOR-005-C-003` | `Export Sprite` opens a target directory dialog (supporting directory navigation and creation) defaulting to `<project>/assets/sprites/` in PacDesigner or the current working directory in CLI mode (unless `--output` is given). | `IMPLEMENTED` | `true` | `d6ace` |
| `F-DSN-LPC-SPRITE-CREATOR-005-C-004` | Export resolves selected `::` layer paths against `<assets_dir>/CREDITS.csv` and writes `<id>_credits.csv` and `<id>_credits.txt` in the target directory (warning and skipping if `CREDITS.csv` is missing/invalid, and listing any unmatched layers in `<id>_credits.txt`), reporting exported credit files in the completion dialog. | `IMPLEMENTED` | `true` | `4723e` |

---

## References

### Ref: UI Mockup 01
![LPC Sprite Creator 4-Column UI Mockup](./assets/LPC_Sprite_Creator_UI.svg)

