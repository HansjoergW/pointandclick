---
id: UG-DSN-INDEX
title: PAC Scene Designer User Documentation
type: userguide
status: active
description: Modular user documentation hub for authoring Scenes, Walkboxes, Hotspots, Cutscenes, LPC sprites, and previews in PAC Scene Designer (pacdesigner).
tags: [userguide, designer, index, pacdesigner]
---

# PAC Scene Designer User Documentation

Welcome to the **PAC Scene Designer (`pacdesigner`)** user documentation. Scene Designer is a standalone **PySide6** visual authoring application for creating and editing declarative **PACFramework** game Scenes (`room_*.yaml`), `Walkbox` polygons, `Hotspot` boundaries, scenery drawables, positional audio emitters, Cutscene `ActionList`s, and Liberated Pixel Cup (`LPC`) character spritesheets.

This documentation maps directly to the authoritative Scene Designer specification catalog under [docs/product/specs/dsn/README.md](../../product/specs/dsn/README.md). For engine runtime configuration, Python extensibility, and CLI tooling, see [PACFramework User Documentation](../framework/README.md).

---

## Start Here

- **[Quickstart: Authoring Your First Scene](./quickstart.md)** — End-to-end walkthrough anchored to `demo_game/`: launching `pac-designer`, navigating the 3-pane canvas, editing a `Walkbox` and `Hotspot`, undoing/saving, and running an isolated `Scene Debug View` preview.

---

## Authoring Guides by Workflow

| Guide | Topics Covered |
| :--- | :--- |
| [Workspace, Shell & Undo History](./workspace-and-shell.md) | Dockable window layout, 6-menu bar, 6-zone toolbar, project root discovery, YAML flow-sequence I/O, `.pac/` session/scene preferences, shadow staging, and atomic `QUndoStack` undo/redo. |
| [3-Pane Canvas & Direct Manipulation](./canvas-and-manipulation.md) | `GamePane`, `GuidePane`, and `EditorPane` architecture, zoom/pan, viewport clipping & `Pin GamePane` parallax scrollbars, and selection-exclusive handle dragging & keyboard nudging. |
| [Scene Hierarchy & Entity Management](./hierarchy-and-entities.md) | Structured hierarchy tree (`Environment`, `Player & Navigation`, `Drawings`, `Cutscenes`), dual `GamePane`/`GuidePane` visibility columns, entity lifecycle, parallax layers, and static audio emitters. |
| [Property Inspectors & Asset Pickers](./property-inspectors.md) | Context-sensitive property forms, reusable polygon vertex tables, component-composed drawing cards, movement & component registries, scoped image/sprite/audio pickers, and emitter inspectors. |
| [Cutscene Sequencer & Choreography](./cutscene-editor.md) | Scene cutscene discovery, nested `parallel`/`sequential` `ActionList` editing, contextual step forms, canvas trajectory picking, and in-editor choreography preview. |
| [LPC Sprite Creator](./lpc-sprite-creator.md) | 4-column Z-order layer stack, body-type & animation-mode filtering, live `loop` animation preview, definition reload, and spritesheet + `Sprite-Sheet Manifest` export. |
| [Gameplay Preview & Debugging](./preview-and-debugging.md) | Non-blocking subprocess `Scene Debug View`, exit hotspot suppression, HUD/menu deactivation, simulation state injection, and per-scene Run Configuration dialog. |

---

## Launching Scene Designer

```bash
# Windows launcher targeting demo_game
.\run_designer.cmd

# Direct CLI launch (auto-detects ./assets or ./demo_game/assets)
poetry run pac-designer

# Explicit project root and initial Scene
poetry run pac-designer -p demo_game -s demo_game/assets/data/scenes/room_street.yaml

# Automated Universal LPC asset library setup
poetry run pac lpc setup

# Standalone LPC Sprite Creator launch
poetry run pac lpc-creator
```

---

## Ubiquitous Language Quick Reference

All guides strictly follow the canonical domain terminology defined in [docs/domain/glossary.md](../../domain/glossary.md):

- **Room / Scene:** An individual game location (`room_*.yaml`) containing background/foreground art, parallax layers, a `Walkbox`, drawables, `Hotspot`s, audio, and cutscenes.
- **Walkbox:** A `PixelPolygon` defining the walkable floor area inside a Scene.
- **Hotspot:** An interactive region (static polygon, entity-attached, or embedded) that the player can inspect, talk to, walk to, or use an `Inventory Item` on.
- **Canvas Pane (`GamePane`, `GuidePane`, `EditorPane`):** Autonomous rendering layers on the central canvas — passive game preview (`Z=1`), neutral reference guides (`Z=2`), and selection-exclusive interactive handles (`Z=3`).
- **Gizmo:** An interactive visual manipulator rendered on `EditorPane` (vertex handle, ground anchor crosshair, walk-to pin, trajectory handle, or emitter position handle).
- **Scene Debug View:** Isolated subprocess runtime preview mode launched from Scene Designer with injected variables, `Inventory State`, and spawn overrides.
- **Perspective Scaling:** Linear depth-based sprite scaling between near (`y_near`) and far (`y_far`) vertical horizons.
- **Sprite-Sheet Manifest:** A declarative YAML document (`SpriteManifestModel`) defining frame dimensions and named animation clips (`walk_*`, `idle_*`, `wait_*`, `loop`).
