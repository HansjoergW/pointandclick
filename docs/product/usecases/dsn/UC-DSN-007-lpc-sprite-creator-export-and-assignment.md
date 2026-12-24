---
id: UC-DSN-007
title: LPC Sprite Creator Configuration, Export, and Drawable Auto-Assignment
type: usecase
status: approved
description: "End-to-End Use Case: Configuring the LPC spritesheets directory in PacDesigner, opening LpcSpriteCreatorDialog, selecting character layers, exporting manifest/spritesheet/definition artifacts, and auto-assigning the exported manifest to an animated drawable."
subsystem: pacdesigner
category: ENTITY_AND_HOTSPOT_AUTHORING
actor: Game Designer
tags: [pacdesigner, lpc, sprite_creator, export, drawable, inspector, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py
  test_marker: UC-DSN-007
---

# UC-DSN-007: LPC Sprite Creator Configuration, Export, and Drawable Auto-Assignment

## Metadata
- **Category:** `ENTITY_AND_HOTSPOT_AUTHORING`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped in `docs/product/usecases/dsn/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial Document State:** Scene with an `AnimatedSpriteDrawingModel` (`id="hero"`) referencing an existing sprite manifest.
- **LPC Assets Directory:** Synthetic LPC spritesheet directory available on disk.
- **Export Target:** Project `assets/sprites/` directory exists.

---

## 2. Declarative Workflow Steps (Action-State DSL)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `configure_lpc_assets_dir` | `path=lpc_assets` | `WorkspaceCoordinator` stores the LPC spritesheets directory for the workspace. |
| 2 | `open_lpc_sprite_creator` | `drawing_id="hero"` | `LpcSpriteCreatorDialog` opens bound to the configured assets tree and `DrawingVisualSection` export slot. |
| 3 | `select_lpc_layer` | `char_id="hero_lpc"`, `layer="body/bodies/male/light.png"` | Layer selection updates the character composition model. |
| 4 | `export_lpc_character` | `export_dir="assets/sprites"` | Exporter writes `hero_lpc.yaml`, `hero_lpc_sheet.png`, `hero_lpc_definition.yaml`, `hero_lpc_credits.csv`, and `hero_lpc_credits.txt`. |
| 5 | `verify_drawable_auto_assigned` | `drawing_id="hero"` | `drawing.image` and `DrawingVisualSection` image field update automatically to `assets/sprites/hero_lpc.yaml`. |

### Scenario B: 4-Column Layer Stack, Body-Type & Animation-Mode Filtering, and Live Preview
- **ACTION**: Open `LpcSpriteCreatorDialog` with multi-body/species synthetic assets (`male`, `female`, `skeleton`, `hair`, `torso`), inspect Column 1 Z-order layers and active counts, Column 2 sub-layers, Column 3 search bar + `<Not Selected>`, switch Body Type and Animation Mode, and exercise Column 4 `loop`/animation dropdown, Play/Pause, and Zoom controls.
- **STATE**: Column 1 lists Z-ordered layers with active counts; Column 2 updates sub-layers; Column 3 filters by search text and body type while preserving unisex head layers and species variants; Column 4 defaults to `loop` and responds to animation, playback, and zoom changes.

### Scenario C: Tools Configuration, Definition Reloading, and Manifest Validation
- **ACTION**: Configure LPC spritesheets directory via `Tools -> Set LPC Spritesheets Directory...`, export `<id>.yaml`, `<id>_sheet.png`, and `<id>_definition.yaml`, verify canonical `idle_*`/`walk_*`/`wait_*`/`loop` animations, then invoke `Load Definition...` into a fresh dialog.
- **STATE**: Configured directory persists in `QSettings`; exported manifest contains all 13 canonical animations; `Load Definition...` restores `character_id`, layer selections, and sub-layer counts.

---

## 3. Boundary & Error Scenarios
- Exporting overwrites or creates the synchronized artifacts (`<id>.yaml`, `<id>_sheet.png`, `<id>_definition.yaml`, and per-character `<id>_credits.csv` / `<id>_credits.txt` when `<assets_dir>/CREDITS.csv` is present) relative to the project root.
- Exported paths assigned to the drawable are stored as project-relative POSIX paths (`assets/sprites/...`).
