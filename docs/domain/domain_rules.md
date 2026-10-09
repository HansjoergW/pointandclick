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
- **DR-001 (Walkbox Constancy):** A player's coordinate $(x, y)$ must always lie within the active scene's walkbox polygon to be considered valid for movement.
- **DR-002 (Single Interaction):** The player can only interact with one hotspot at a time. The player must walk to the hotspot's defined `walk_to` point before the action is executed.
- **DR-003 (Inventory Exclusivity):** An item can only exist in the inventory once. Duplicate additions must be ignored by the engine.
- **DR-004 (Scene Editor Isolation):** The authoring tools (`pacframework.editor`) operate strictly as an outward consumer of engine domain models and must never introduce backward dependencies from engine subsystems into the editor.
- **DR-005 (Debug View HUD Suppression):** When executing a scene in Scene Debug View, ambient game HUD elements (specifically main menu buttons and the inventory bar) are suppressed by default to maintain an unobstructed view of the scene geometry and hotspot interactions.
- **DR-006 (Inventory Item Naming & Narrative Variable Duality):** Every inventory item ID must canonically follow the prefix pattern `item.<identifier>` (e.g. `item.small_key`). Each inventory item must possess a corresponding boolean story variable in the compiled Ink narrative, formatted as `has_<item_id_with_underscores>` (e.g. `has_item_small_key`). Default possession is declared via the variable's initial value in Ink (`VAR has_item_<id> = true`). The engine maintains the invariant that an item is in inventory if and only if its narrative variable is true ($item \in inventory \iff has\_item\_<id> = true$).


## 2. Workflows & Computations
- **Point-in-Polygon Check:** The engine uses the Ray-Casting algorithm to check if a player's destination is walkable.
- **Pathfinding:** The engine calculates a path from the player's current location to the target point within the walkbox boundaries.

