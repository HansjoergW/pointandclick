---
id: SPEC-SESSION-015
title: "Parallax Scenes, Layers & 3-Pane Viewport Clipping"
status: completed
created: 2026-11-16
target_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
---

# SPEC-SESSION-015: Parallax Scenes, Layers & 3-Pane Viewport Clipping

## 1. Session Goal
Translate the gathered concepts and design decisions from `docs/IdeasGathering/parallax_scenes_and_layers_concept.md` into formal, context-bounded specifications across:
- `docs/product/specs/dsn/DSN-CANVAS.md` (3-pane viewport clipping on `GamePane`, parallax scrollbar, unclipped `GuidePane` & `EditorPane` across `world_bounds`)
- `docs/product/specs/dsn/DSN-HIERARCHY.md` (`Layers` node alongside `Background` and `Foreground` with per-layer visibility toggles)
- `docs/product/specs/dsn/DSN-INSPECTOR.md` (`world_bounds` editing, layer properties, and `layer_id` assignment for drawings/animations)

## 2. Scope & Decisions Captured
- **Level 1 (Foundation):** Static layer authoring (`scenery.layers`), `world_bounds` editing, Hierarchy Tree `Layers` integration, and `GamePane` viewport frame + parallax scrollbar.
- **Level 2 (Layer-Bound Animations & Movement):** Optional `layer_id` on `DrawingModel` / `AnimatedSpriteModel`, including drawables with movement controllers (`Patrol`, `Ellipse`, `Destination`) in layer-local coordinates.
- **Level 3 (Multi-Plane Actor Navigation):** Deferred; coordinate space decision (unified world vs. layer-local) postponed until Level 1 & Level 2 are implemented.

## 3. Progress Log
- Initialized `SPEC-SESSION-015` from `docs/IdeasGathering/parallax_scenes_and_layers_concept.md`.
- Next: Update target `DSN-*` specifications with new features/constraints, compute spec hashes, and verify with `poetry run pytest -m spec_compliance`.
