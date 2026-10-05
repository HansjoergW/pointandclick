---
id: GDL-DESIGNER-ARCHITECTURE
title: Guidelines for Standalone Scene Designer Architecture
type: guideline
status: approved
description: Guidelines and architectural invariants for the Standalone Scene Designer (pacdesigner).
tags: [guidelines, engineering, designer, pacdesigner, pyside6]
enforcement: [test, agent]
prefix: DES-ARC
---

# Standalone Scene Designer Architecture Guidelines

## DES-ARC-001 Layer & Package Isolation
**Description:** The `pacdesigner` package must remain strictly isolated from `pacframework`. `pacframework` and `demo_game` must NEVER import any symbol from `pacdesigner`. `pacdesigner` may import from `pacframework` (schema models, data structures) but never vice versa.

### Checklist
- [ ] No file in `src/pacframework/` or `demo_game/` imports `pacdesigner`.
- [ ] Automated compliance test `test_designer_layer_isolation.py` passes.

## DES-ARC-002 Decoupled State / DocumentContext Pattern
**Description:** Qt widgets and GraphicsItems must not mutate scene data directly. They must dispatch intentions/signals to `DocumentContext`, which performs mutations and broadcasts change signals to subscribers.

### Checklist
- [ ] UI panels interact with `DocumentContext` instead of raw scene data structures.

## DES-ARC-003 Flow Coordinates Persistence
**Description:** All 2D coordinate pairs persisted to scene YAML by `pacdesigner` must strictly follow the flow sequence format `[<x>, <y>]` (or `- [<x>, <y>]`).

### Checklist
- [ ] Serialized scene YAML files validate against `data/schemas/scene.schema.json`.
- [ ] Coordinate lists use compact flow sequence style.
