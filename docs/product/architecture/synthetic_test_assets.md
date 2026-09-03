---
id: ARC-SYNTHETIC-TEST-ASSETS
title: Synthetic Test Assets
type: architecture
status: approved
description: Architecture specification for Synthetic Test Assets.
tags: [architecture, subsystem, synthetic, test, assets]
---

# Synthetic Test Assets & Color-Coded Frame Verification

This document specifies the testing methodology, directory layout, color encoding scheme, and mathematical pixel assertion architecture used to decouple automated tests from production game artwork.

---

## 1. Motivation & Principles

1. **Artwork Invariance:** Test suites must not break or require baseline snapshot updates when production artwork, art styles, or asset resolutions evolve under `assets/`.
2. **Deterministic Mathematical Verification:** Render results are mathematically predictable down to exact RGBA color tuples. Tests assert on exact values rather than heuristic image comparison with arbitrary fuzz thresholds.
3. **Hermetic Test Resources:** All test scenes (`tests/resources/data/scenes/`) and item definitions (`tests/resources/data/items.json`) exclusively reference synthetic resources in `tests/resources/`.
4. **Semantic Test Naming:** Asset names explicitly communicate their test purpose (`scene_primary`, `scene_secondary`, `player_char`, `npc_char`, `item_key_primary`, `static_box`, etc.) rather than demo story lore.

---

## 2. Streamlined Directory Layout

All synthetic test resources, generator scripts, and assertions are located under `tests/`:

```text
tests/
├── helpers/
│   └── pixel_assert.py           # Pixel color getters, assertions, and LPC math predictors
├── resources/
│   ├── generator.py              # Reproducible batch generator for synthetic test PNGs
│   ├── test_constants.py         # Standardized color palette & dimension constants
│   ├── backgrounds/              # Solid backgrounds & cutout overlays (bg_scene_primary, bg_scene_secondary, fg_scene_primary)
│   ├── sprites/
│   │   ├── player/               # LPC player spritesheet (player_sheet.png, player.json)
│   │   ├── characters/           # LPC NPC spritesheet (npc_sheet.png)
│   │   └── animated/             # Dynamic manifest sprites (ellipse_sprite, patrol_sprite, stationary_sprite, pickup_sprite)
│   ├── objects/                  # Static scenery objects (static_box.png)
│   └── data/
│       ├── items.json            # Test item database referencing synthetic icons
│       └── scenes/               # Test scene definitions (scene_primary.json, scene_secondary.json)
└── functional/
    └── integration/
        └── pacframework/
            └── rendering/
                └── test_synthetic_resources.py  # Tests verifying generator and pixel assertions
```

---

## 3. Color Encoding Specification

The single source of truth for color constants is [`tests/resources/test_constants.py`](file:///c:/ieu/projects/pointAndClick/tests/resources/test_constants.py).

### A. Scene Layers & Scenery Objects

| Element | Constant | RGBA Value | Purpose / Semantics |
|---|---|---|---|
| **Background: Primary Scene** | `COLOR_BG_PRIMARY` | `(40, 60, 90, 255)` | Dark Slate Blue base layer (Layer 0) |
| **Background: Secondary Scene**| `COLOR_BG_SECONDARY` | `(50, 40, 60, 255)` | Dark Purple base layer (Layer 0) |
| **Foreground: Primary Scene** | `COLOR_FG_PRIMARY` | `(30, 30, 30, 255)` | Charcoal foreground overlay with transparent opening |
| **Cutout / Openings** | `COLOR_TRANSPARENT` | `(0, 0, 0, 0)` | Alpha=0 cutout to test foreground occlusions |
| **Static Box Obstacle** | `COLOR_OBJECT_STATIC_BOX` | `(255, 200, 0, 255)` | Gold/Yellow static scenery object |
| **Primary Key Icon** | `COLOR_ITEM_KEY_PRIMARY` | `(180, 100, 40, 255)` | Bronze key inventory icon |
| **Secondary Key Icon** | `COLOR_ITEM_KEY_SECONDARY` | `(120, 180, 220, 255)` | Silver/Cyan key inventory icon |
| **Collectible Item Icon** | `COLOR_ITEM_COLLECTIBLE` | `(0, 220, 100, 255)` | Emerald Green pickup inventory icon |

### B. LPC Spritesheet Grid Encoding (64x64 Frame Cells)

Character spritesheets follow the standard Liberated Pixel Cup (LPC) layout (21 rows $\times$ 13 columns). Each frame cell is split into deterministic functional halves:

```text
+-------------------+-------------------+
|                   |                   |
|     LEFT HALF     |    RIGHT HALF     |
|   Row / Action    |   Column / Frame  |
|     Encoding      |     Encoding      |
|                   |                   |
|  R = (row+1)*10   |  G = (col+1)*15   |
|  G = 0            |  R = 0            |
|  B = base_blue    |  B = base_blue    |
|                   |                   |
+-------------------*-------------------+
                    ^ (cell_x=32, cell_y=63)
                      Ground Pivot Anchor: (255, 255, 255, 255)
```

- **Row Encoding (Left Half, `x < 32`):**
  $$\text{Red} = \min(255, (\text{row} + 1) \times 10)$$
  $$\text{Green} = 0, \quad \text{Blue} = \text{base\_blue}$$
- **Column/Frame Encoding (Right Half, `x \ge 32`):**
  $$\text{Red} = 0, \quad \text{Green} = \min(255, (\text{col} + 1) \times 15)$$
  $$\text{Blue} = \text{base\_blue}$$
- **Character Entity Discriminator (`base_blue`):**
  - Player: `CHARACTER_BLUE_PLAYER = 180`
  - NPC Character: `CHARACTER_BLUE_NPC = 50`
- **Ground Pivot Anchor:**
  - Pixel at `(cell_x=32, cell_y=63)` is set to `(255, 255, 255, 255)`.

---

## 4. Verification Workflow & Helper Usage

### Reading & Asserting Pixel Colors
Use [`assert_pixel_color`](file:///c:/ieu/projects/pointAndClick/tests/helpers/pixel_assert.py) in test cases:

```python
from tests.helpers.pixel_assert import assert_pixel_color, calculate_lpc_expected_color
from tests.resources.test_constants import CHARACTER_BLUE_PLAYER

# Predict expected color for Walk North (Row 8), Frame index 2 (Col 2)
expected_left_half = calculate_lpc_expected_color(
    row=8,
    col=2,
    cell_x=10,
    cell_y=10,
    base_blue=CHARACTER_BLUE_PLAYER
)

# Assert on actual rendered frame or saved PNG
assert_pixel_color("tests/resources/sprites/player/player_sheet.png", x=138, y=522, expected_color=expected_left_half)
```

### Visual Debug Export on Failure
When `debug_export_path` is passed to `assert_pixel_color`, a mismatch automatically writes the actual rendering to disk for immediate inspection:

```python
assert_pixel_color(
    frame_image,
    x=320,
    y=180,
    expected_color=(40, 60, 90, 255),
    debug_export_path=Path("scratch/failed_render.png"),
)
```

### Regenerating Test Assets
Run the generator script at any time to regenerate all standard test assets deterministically:

```bash
poetry run python -m tests.resources.generator
```
