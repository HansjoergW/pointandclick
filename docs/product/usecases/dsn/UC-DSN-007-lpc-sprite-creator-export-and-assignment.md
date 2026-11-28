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
| 4 | `export_lpc_character` | `export_dir="assets/sprites"` | Exporter writes `hero_lpc.yaml`, `hero_lpc_sheet.png`, and `hero_lpc_definition.yaml`. |
| 5 | `verify_drawable_auto_assigned` | `drawing_id="hero"` | `drawing.image` and `DrawingVisualSection` image field update automatically to `assets/sprites/hero_lpc.yaml`. |

---

## 3. Boundary & Error Scenarios
- Exporting overwrites or creates all three companion artifacts (`<id>.yaml`, `<id>_sheet.png`, `<id>_definition.yaml`) atomically relative to the project root.
- Exported paths assigned to the drawable are stored as project-relative POSIX paths (`assets/sprites/...`).
