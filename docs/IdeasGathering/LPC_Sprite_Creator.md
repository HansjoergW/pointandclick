---
id: DOC-LPC-SPRITE-CREATOR
title: LPC Sprite Creator — Concept, Constraints & UI Design
type: architecture
status: draft
description: Design concept, CLI/PacDesigner integration, LPC spritesheet constraints, layer hierarchy, output artifacts, and UI layout for the LPC Sprite Creator.
tags: [concept, lpc-sprite-creator, pacdesigner, cli, lpc, spritesheet, ui-design]
---

# LPC Sprite Creator (Concept & Constraints)

This document captures the requirements, technical constraints, and UI design for the **LPC Sprite Creator**, a tool for assembling Liberated Pixel Cup (LPC) character spritesheets and generating framework-ready manifests.

---

## 1. Entry Points & Integration

1. **CLI Asset Setup Helper:**
   - Automates the manual steps currently documented in `localtools/README.md` (cloning `lpcg` / `Universal-LPC-Spritesheet-Character-Generator`, running `import_from_ulpcscg.py`, handling `CREDITS.csv` and Python 3.13+ compatibility, and populating `localtools/lpc-spritesheets/`).
   - Example command: `pac lpc setup` (or `pac sprite-creator setup`).
2. **Standalone CLI Launch:**
   - Launches the Sprite Creator directly as a standalone window: `pac editor sprite` (or `pac sprite-creator`).
3. **PacDesigner Integration:**
   - **Menu:** Accessible via `Tools -> LPC Sprite Creator...`.
   - **Inspector:** Accessible via a **Create Sprite** button directly inside the Sprite/Entity Inspector (next to or alongside the existing Sprite Browser), allowing newly created sprites to be immediately assigned to the active entity/scene.

---

## 2. Output Artifacts

When exporting/saving a character `<id>` (e.g., `player` under `demo_game/assets/sprites/<id>/`), the creator generates **three** files:

1. **`<id>_sheet.png`** — The composited LPC spritesheet PNG (built via `lpcg-build` / `build_lpc_character.py`).
2. **`<id>_definition.yaml`** — The source recipe listing the exact LPC layers used (e.g., `body::bodies::male::light`, `torso::jacket::trench::male::dark_gray`). Allows re-opening and editing the character in the Sprite Creator later or regenerating via `lpcg-builder`.
3. **`<id>.yaml`** — The framework animation manifest consumed directly by `pacframework`, containing `sprite_id`, `image`, `frame_size` (`64x64`), and `animations`:
   - `idle_north`, `idle_west`, `idle_south`, `idle_east`
   - `walk_north`, `walk_west`, `walk_south`, `walk_east`
   - `wait_north`, `wait_west`, `wait_south`, `wait_east`
   - `loop` (360-degree turntable: South → East → North → West)
   - Optional extended animations (if enabled).

---

## 3. LPC Spritesheet Constraints & Variants

### 3.1 Grid & Frame Structure
- **Frame Size:** `64 × 64` pixels per frame.
- **Standard Sheet Width:** `832 px` (13 columns, indices `0..12`).
- **Standard Sheet Height:** `1344 px` (21 rows, indices `0..20`) for classic universal sheets, or taller for extended sheets.

### 3.2 Standard (Universal) Animations
Every standard LPC spritesheet maps specific animations to fixed rows (4 directions: **North = +0, West = +1, South = +2, East = +3**):

| Rows | Animation | Frames (Cols) | Notes |
| :--- | :--- | :--- | :--- |
| `0–3` | **Spellcast** | 7 (`0..6`) | Also used for `wait_*` breathing keyframes (`[0, row]`, `[1, row]`) |
| `4–7` | **Thrust** | 8 (`0..7`) | Polearm / spear thrusting |
| `8–11` | **Walk** | 9 (`0..8`) | Col `0` = `idle_*`; Cols `0..8` = `walk_*`; `[0,10], [0,11], [0,8], [0,9]` = `loop` |
| `12–15` | **Slash** | 6 (`0..5`) | Melee swing |
| `16–19` | **Shoot** | 13 (`0..12`) | Bow / ranged |
| `20` | **Hurt** | 6 (`0..5`) | Single direction (South) |

### 3.3 Extended Animations & Mode Filtering
- Newer Universal LPC assets include **additional animations** (e.g., `run`, `climb`, `sit`, `emote`, `combat_idle`, `1h_slash`, `backslash`).
- **Not all assets support extended animations.**
- **Editor Mode Toggle:** The Sprite Creator must provide a mode selector (e.g., **"Standard Animations Only"** vs. **"Include Extended Animations"**).
  - When **Extended Animations** is enabled, the asset catalog filters out layers/items that lack the required extended rows (or clearly marks/disables incompatible items) so the exported sheet never has missing/blank frames.

---

## 4. Layer Hierarchy, Sub-Layers & Filtering

### 4.1 Complete Z-Order & Sub-Layers (`localtools/lpc-spritesheets/`)
The final spritesheet is composited in strict bottom-to-top Z-order. Below are all **23 top-level categories** and their actual sub-layers from `localtools/lpc-spritesheets/` in canonical rendering order:

1. **`shadow`** — `adult`, `child`
2. **`cape` (behind)** — `solid_behind`, `tattered_behind` *(renders behind body)*
3. **`quiver`** — *(no sub-folders; back-mounted)*
4. **`backpack` (back)** — `backpack`, `basket`, `basket_contents`, `squarepack`, `jetpack`, `jetpack_fins` *(renders behind body)*
5. **`body`** — `bodies` *(base)* → `wound` → `prosthesis` → `tail` → `wings`
6. **`head`** — `heads` *(base)* → `ears` → `fins` → `nose` → `wrinkles` → `horns`
7. **`eyes`** — `human`, `cyclops`, `eyebrows`
8. **`facial`** — `patches`, `earrings`, `glasses`, `monocle`, `masks`
9. **`beards`** — `mustache`, `beard`
10. **`feet`** — `socks`, `shoes`, `shoes2`, `sandals`, `slippers`, `ghillies`, `hoofs`, `boots`, `boots2`, `boots_fold`, `boots_rim`, `boots_plating`, `armour`
11. **`legs`** — `hose`, `leggings`, `leggings2`, `pants`, `pants2`, `pantaloons`, `shorts`, `cuffed`, `formal`, `formal_striped`, `fur`, `skirts`, `armour`
12. **`dress`** — `bodice`, `kimono`, `slit`, `sash`
13. **`torso`** — `bandage` → `clothes` → `chainmail` → `armour` → `jacket` → `aprons` → `waist`
14. **`arms`** — `hands`, `gloves`, `bracers`, `armour`
15. **`wrists`** — `cuffs`, `lace`
16. **`shoulders`** — `leather`, `epaulets`, `mantal`, `legion`, `plate`
17. **`bauldron`** — `male`, `female`
18. **`backpack` (front)** — `straps` *(shoulder straps rendered over torso)*
19. **`cape` (front)** — `solid`, `tattered`, `trim` *(front clasps/draping over shoulders)*
20. **`neck`** — `necklace`, `amulet`, `charm`, `gem`, `tie`, `cravat`, `jabot`, `scarf`, `capeclip`, `capetie`
21. **`hair`** — *(~80+ style subfolders: `buzzcut`, `long`, `afro`, `ponytail`, etc.)*
22. **`hat`** — `headband`, `accessory`, `cloth`, `formal`, `magic`, `pirate`, `holiday`, `helmet`, `visor`
23. **`tools`** — `rod`, `thrust`, `whip`
24. **`weapon`** — `sword`, `blunt`, `polearm`, `ranged`, `magic`
25. **`shield`** — `crusader`, `heater`, `kite`, `scutum`, `scutum_trim`, `spartan`, `two_engrailed`, `two_engrailed_trim`, `plus`, `male`, `female`

### 4.2 Body-Type & Gender Filtering Rules
- **Body-Mesh Dependent Layers (`body`, `torso`, `legs`, `feet`, `arms`, `shoulders`, `bauldron`, `dress`, `shield`):**
  - Filtered strictly by the selected **Body Type** (`male`, `female`, `teen`, `muscular`, `pregnant`, `child`) so clothing meshes match the character silhouette.
- **Head-Mounted Layers (`hair`, `hat`, `eyes`, `facial`, `beards`):**
  - **Shared across `male` and `female`:** Most LPC hair/hat/eye assets live under `adult` or are unisex. When `male` is selected, `adult` + `male` (and optionally `female` hairstyles, since LPC heads share dimensions) are shown.
- **Species / Skin Variants (`alien`, `orc`, `skeleton`, `lizard`, etc.):**
  - In LPC, `alien` is a **skin/head variant** (e.g., `body::bodies::male::green`, `head::heads::alien::...`), not a separate clothing mesh. Clothing and hair still filter by the underlying **body shape** (`male`, `female`, etc.), while `body` and `head` expose the species/skin options.

---

## 5. UI Layout & Interaction Concept

See the accompanying SVG mockup: [LPC_Sprite_Creator_UI.svg](file:///c:/ieu/projects/pointAndClick/docs/IdeasGathering/assets/LPC_Sprite_Creator_UI.svg).

1. **Top Toolbar:**
   - Character ID input (`player`), Animation Mode toggle (`Standard` / `Extended`), Body Type/Gender filter (`male` / `female` / `teen`), `Load Definition...`, and `Export Sprite` button.
2. **Column 1 (Left) — Main Layers (Z-Order):**
   - Displays the 23 top-level LPC categories in bottom-to-top Z-order (`shadow`, `cape`, `quiver`, `backpack`, `body`, `head`, ..., `torso`, ..., `hair`, `hat`, `weapon`, `shield`), with an indicator showing how many sub-layers are active.
3. **Column 2 (Mid-Left) — Sub-Layers:**
   - Dynamically populated when a Main Layer is selected (e.g., selecting `torso` lists `bandage`, `clothes`, `chainmail`, `armour`, `jacket`, `aprons`, `waist`).
   - Shows the currently selected asset name (or `<Not Selected>`) for each sub-layer.
4. **Column 3 (Mid-Right) — Asset Selector:**
   - Dynamically populated when a Sub-Layer is selected (e.g., `torso.jacket`).
   - First entry is always **`<Not Selected>`** (to clear/disable that sub-layer).
   - Search/filter bar + scrollable list of matching LPC assets (filtered by body type and animation mode).
5. **Column 4 (Right) — Live Animation Preview:**
   - Renders the composited character in real time.
   - **Default Animation:** `loop` (360° turntable, matching the PacDesigner Sprite Selector).
   - **Animation Dropdown:** Switch between `loop`, `walk_south/north/east/west`, `idle_*`, `wait_*`, and any enabled extended animations.
   - **Playback Controls:** Play/Pause, FPS slider/spinner, and zoom level.

---

## 6. References

- **Universal LPC Spritesheet Character Generator (Upstream Assets & `zPos` / `sheet_definitions`):** `https://github.com/sanderfrenken/Universal-LPC-Spritesheet-Character-Generator`
- **LPCG (`lpcg-build` / `import_from_ulpcscg.py`):** `https://github.com/buxx/lpcg`
- **Local Asset Setup Guide:** [localtools/README.md](file:///c:/ieu/projects/pointAndClick/localtools/README.md)
- **LPCG Builder Skill:** [.agents/skills/lpcg-builder/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/lpcg-builder/SKILL.md)
- **Example Output Manifests:**
  - [player_definition.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/sprites/player/player_definition.yaml)
  - [player.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/sprites/player/player.yaml)


