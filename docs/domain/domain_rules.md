---
id: DOM-DOMAIN-RULES
title: Core Domain Rules & Policies
type: domain
status: approved
description: Core business policies, rules, and mathematical formulas of the game domain.
tags: [domain, rules, policies, walkbox, interaction]
---

# Domain Rules

This document details the core business policies, rules, and mathematical formulas of the domain. Any changes here require product alignment and user review.

## 1. Core Policies
- **DR-001 (Walkbox Constancy):** A player's coordinate $(x, y)$ must always lie within the union of the active scene's enabled `Walkbox` polygons to be considered valid for movement.
- **DR-002 (Single Interaction):** The player can only interact with one hotspot at a time. The player must walk to the hotspot's defined `walk_to` point before the action is executed, except for `look` actions when `GameplayConfig.walk_to_on_look` is `False` (default), which execute immediately without walking.
- **DR-003 (Inventory Exclusivity):** An item can only exist in the inventory once. Duplicate additions must be ignored by the engine.
- **DR-004 (Scene Editor Isolation):** The authoring tools (`pacframework.editor`) operate strictly as an outward consumer of engine domain models and must never introduce backward dependencies from engine subsystems into the editor.
- **DR-005 (Debug View HUD Suppression):** When executing a scene in Scene Debug View, ambient game HUD elements (specifically main menu buttons and the inventory bar) are suppressed by default to maintain an unobstructed view of the scene geometry and hotspot interactions.
- **DR-006 (Inventory Item Naming & Narrative Variable Duality):** Every inventory item ID must canonically follow the prefix pattern `item.<identifier>` (e.g. `item.small_key`). Each inventory item must possess a corresponding boolean story variable in the compiled Ink narrative, formatted as `has_<item_id_with_underscores>` (e.g. `has_item_small_key`). Default possession is declared via the variable's initial value in Ink (`VAR has_item_<id> = true`). The engine maintains the invariant that an item is in inventory if and only if its narrative variable is true ($item \in inventory \iff has\_item\_<id> = true$).
- **DR-007 (Discrete Authoring Pixel Grid vs. Continuous Runtime Simulation):** Declarative scene authoring data and fixed virtual-pixel geometry operate strictly on the integer pixel grid (`int`, `PixelPoint`, `PixelPolygon`, `PixelBoundingBox`). This covers all scene coordinates, polygon vertices, bounding boxes, and fixed pixel offsets/extents (`walkboxes`, `hotspot.polygon`, `walk_to`, `start_point`, `entrances`, static drawing `position`, `waypoints`, `center`, `target`, `radius_x`, `radius_y`, `width`, `height`, `anchor_offset_y`, `elevation`, `y_near`, `y_far`, `obstacle_depth_y`, `obstacle_width`, `offset_x`, `offset_y`, `render_y_offset`, `render_y_offset_random`, audio emitter `position`/`min_distance`/`max_distance`, and cutscene walk-to `position`/`offset`). Whole-number floats (e.g. `65.0`) may coerce to `int` at validation time, while fractional floats (e.g. `65.5`) are strictly rejected. Continuous, dimensionless, or time-based parameters (`scale_near`, `scale_far`, `scroll_factor_x`, `scroll_factor_y`, `speed`, `volume`, `fade_in_sec`, `fade_out_sec`, `fps`, `zoom`, `duration`) and runtime simulation state (entity kinematics, `Point` interpolation, pathfinding graphs, camera scrolling, `AudioEmitterStateModel`) remain floating-point (`float`, `Point`). Authoring tools (`pacdesigner`) must enforce integer controls (`QSpinBox`) and integer pixel-snapping (`round()`) on canvas manipulations for all discrete pixel properties.
- **DR-008 (Canonical Type-First i18n Key Taxonomy):** All localization keys follow a uniform dot-separated, type-first hierarchy `<type>.<scope>.<object>[.<field>]` so keys remain compatible with YAML nesting flattening (`LocalizationManager`) and deterministic across content validators and authoring tools:
  - **Hotspots:** `hotspot.<scene_id>.<hotspot_id>.<field>` (e.g. `hotspot.room_street.door.name`, `hotspot.room_street.door.look`).
  - **Dialogues:** `dialogue.<scene_id>.<knot_id>.<line_id>` (or `dialogue.common.<id>` for shared fallbacks).
  - **Inventory Items:** `item.<item_id>.<field>` (e.g. `item.key.name`, `item.key.description`).
  - **Scenes:** `scene.<scene_id>.<field>` (e.g. `scene.room_street.title`).
  - **UI:** `ui.<section>.<key>` (e.g. `ui.inventory.title`).


## 2. Workflows & Computations
- **Point-in-Polygon Check:** The engine uses the Ray-Casting algorithm to check if a player's destination is walkable.
- **Pathfinding:** The engine calculates a path from the player's current location to the target point within the walkbox boundaries.

