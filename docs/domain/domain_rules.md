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

## 2. Workflows & Computations
- **Point-in-Polygon Check:** The engine uses the Ray-Casting algorithm to check if a player's destination is walkable.
- **Pathfinding:** The engine calculates a path from the player's current location to the target point within the walkbox boundaries.

