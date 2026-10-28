---
id: ARC-ADR-013-EMBEDDED-HOTSPOTS-ON-SCENERY-DRAWINGS
title: "ADR-013: Embedded Hotspot Components on Scenery Drawings"
type: architecture
status: approved
description: Architectural Decision Record establishing direct embedding of hotspot interaction models on Scenery Drawings (DrawingBaseModel), replacing mandatory split target_entity_id references while preserving backwards compatibility for standalone polygon hotspots.
date: 2026-10-28
tags: [adr, architecture, scene, drawings, hotspots, interactions, data-model, pacdesigner, pacframework]
---

# ADR-013: Embedded Hotspot Components on Scenery Drawings

## Context & Problem Statement

In the Point & Click Adventure engine, interactive scene objects (such as NPCs, animated machinery, or static props) currently require two disconnected top-level definitions in scene files (`scene.yaml` / `*.json`):
1. **Visual / Physical Entity:** Defined under `scenery.drawings` as a `DrawingBaseModel` subclass (`static_image`, `animated_sprite`, or `moving_image`).
2. **Interactive Surface:** Defined separately under the global `hotspots` list as a `HotspotModel`, pointing back to the drawing using `target_entity_id: <drawing_id>`.

This historical split causes significant friction across the engine and tooling:
- **Redundant Identification & Desynchronization Risk:** Renaming or deleting an entity in a scene file or authoring tool easily causes dangling references or orphaned hotspots.
- **Duplicated Conditional Logic:** State conditions (`visible_if: "!has_key"`) must be manually duplicated across both the drawing and the separate hotspot to prevent invisible clickable areas or visible non-interactive sprites.
- **Tooling Indirection:** Authoring tools (`pacdesigner`) have to run heuristic matching across separate lists to display composite component hierarchies (`TreeBuilder`) and property forms.
- **Manual Geometry Overhead:** Entity hotspots either required manually digitizing redundant polygon coordinates or complex runtime bounding-box bindings.

---

## Decision Drivers

- **Entity-Component Cohesion:** An interactive character or object in a scene should be declared and configured as a single cohesive entity.
- **Automatic Bounding Box Resolution:** Embedded drawing hotspots should automatically derive their interactive hit area from the drawing's sprite dimensions and drawbox without manual polygon definition.
- **Unified Visibility Lifecycle:** When a drawing is hidden (via `visible_if` or disabled state), its interaction surface must automatically be disabled.
- **Backwards Compatibility:** Standalone environment hotspots (doors, windows, background scenery regions without sprite drawings) must remain fully supported as top-level `scene.hotspots` items with polygon geometry.
- **Clean Tooling Synchronization:** Allow `pacdesigner`'s Scene Tree and Property Inspectors to manipulate drawing interactions directly without reconciling foreign list items.

---

## Decision Outcome

We extend `DrawingBaseModel` (and the corresponding JSON schema) to support an optional embedded hotspot definition:

```yaml
# Example: Embedded Hotspot on Scenery Drawing
scenery:
  drawings:
    - id: old_man
      draw_type: animated_sprite
      spritesheet: characters/old_man.json
      position: [320, 180]
      hotspot:
        name: "Old Man"
        name_key: "CHAR_OLD_MAN"
        walk_to: [290, 180]
        actions:
          talk: "story_old_man.start"
          look: "story_old_man.look"
```

### Architectural Rules & Invariants:

1. **Model Composition:**
   - `DrawingBaseModel` receives an optional field `hotspot: HotspotModel | None = None`.
   - The embedded hotspot inherits its identity (`id`) from the parent drawing (`f"hs_{drawing.id}"` or explicit `id`).
   - If `hotspot.polygon` is omitted, the runtime automatically derives the clickable area from the drawing's active `drawbox` / sprite bounds.
   - The embedded hotspot inherits the visibility condition (`visible_if`) of the parent drawing.

2. **Runtime Registration (`SceneManager` / `HotspotManager`):**
   - During scene initialization, the framework registers both standalone `scene.hotspots` and embedded `drawing.hotspot` components into the active interaction registry.
   - For moving or dynamic drawings, hit testing dynamically tracks the drawing's current world-space bounding box.

3. **Taxonomy & Tooling (`pacdesigner`):**
   - `SceneTreeModel` binds the child `Hotspot` node directly to the drawing's embedded hotspot.
   - `DrawingInspector` exposes direct property controls for editing the embedded hotspot (name, walk-to target, verb actions) without navigating away from the selected entity.
   - Standalone `scene.hotspots` are strictly reserved for environment features without dedicated sprite drawings (e.g. background doors, windows, decorative archways).

---

## Consequences & Trade-offs

### Positive:
- **Zero Synchronization Friction:** Drawings and interactions have a unified lifecycle, eliminating orphaned target IDs and conflicting visibility states.
- **Lean Scene Definitions:** Eliminates boilerplate polygon coordinates for sprites; authoring YAML/JSON becomes dramatically more concise and human-readable.
- **Simpler Designer Codebase:** Removes multi-list lookup heuristics in `pacdesigner` hierarchy and canvas projection builders.

### Negative / Mitigations:
- **Dual Representation during Transition:** Engine loaders and inspectors must handle both legacy standalone hotspots with `target_entity_id` and newly embedded `drawing.hotspot`.
  - *Mitigation:* The framework's loader normalizes or accepts both representations seamlessly, maintaining 100% backwards compatibility with existing scene files (e.g. `room_street.yaml`).
