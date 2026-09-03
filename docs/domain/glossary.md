---
id: DOM-GLOSSARY
title: Domain Glossary (Ubiquitous Language)
type: domain
status: approved
description: Single source of truth for all domain concepts and ubiquitous terms.
tags: [domain, glossary, ubiquitous-language, terminology]
---

# Domain Glossary (Ubiquitous Language)

This glossary defines the single source of truth for all domain terms used in product specifications, coding, and interactions. If a term is not defined here, the agent must halt and ask the user for clarification.

## Core Terms

### Room / Scene
- **Definition:** An individual screen or location within the game world (e.g., street, alley, tavern interior) containing a background image, walkable area (walkbox), and hotspots.
- **Synonyms / Forbidden Terms:** Screen, Stage, Level.
- **Example:** The player exits the Street scene and enters the Alley scene.

### Walkbox
- **Definition:** A polygon defining the walkable area inside a scene where the player character is permitted to move.
- **Synonyms / Forbidden Terms:** Navigation Mesh, Move Zone, Walkmesh.
- **Example:** The pathfinding algorithm constrains the character's movement within the scene's walkbox.

### Hotspot
- **Definition:** An interactive region in a scene defined by a polygon that the player can look at, talk to, walk to, or use items on.
- **Synonyms / Forbidden Terms:** Trigger, Click Zone, Interaction Point.
- **Example:** The tavern door is a hotspot that triggers a transition to the inside scene when unlocked.

### Inventory Item
- **Definition:** An object collected by the player (e.g., rusty key) that is stored in the inventory database and can be used on hotspots.
- **Synonyms / Forbidden Terms:** Object, Loot, Tool.
- **Example:** The player uses the "key" inventory item on the tavern door hotspot.

### Inventory State
- **Definition:** The global data structure and state tracker that stores all collected inventory items and their combinations or states.
- **Synonyms / Forbidden Terms:** Bag State, Inventory Cache.
- **Example:** The UI updates its rendering of the inventory bar whenever the inventory state changes.

### Z-Sorting / Parallax
- **Definition:** A rendering technique that draws background and foreground layers in a specific order (often based on layers or player Y-position) to create a visual sense of 3D depth.
- **Synonyms / Forbidden Terms:** Depth Buffering, Layer Sorting.
- **Example:** Background layers are drawn behind the player, while foreground layers (like lampposts) are drawn in front of the player.

### Verb Coin / Interaction Menu
- **Definition:** A radial or popup UI overlay that appears when clicking a hotspot, allowing the player to select actions such as Look At, Pick Up, Talk To, or Use.
- **Synonyms / Forbidden Terms:** Context Menu, Action Wheel.
- **Example:** Clicking the old man opens the Verb Coin to choose between "Talk" and "Look".

### Sprite-Sheet Manifest
- **Definition:** A JSON/YAML file that maps specific animation states (e.g., walk_left, idle) to coordinates on a combined sprite sheet texture.
- **Synonyms / Forbidden Terms:** Atlas Descriptor, Frame Mapping.
- **Example:** The player's animation manager reads the sprite-sheet manifest to draw the correct frame for walking.

### ActionList / Cutscene Queue
- **Definition:** An asynchronous execution queue for handling sequences of non-interactive events, such as play dialogue, move camera, play sound, or animate character.
- **Synonyms / Forbidden Terms:** Event Sequence, Script Queue.
- **Example:** After unlocking the door, the engine runs an ActionList that locks player input, plays an unlocking sound, animates the door opening, and then loads the tavern scene.

### Pathfinding (A*)
- **Definition:** The algorithm used by the engine to calculate a collision-free path for the player character from their current position to a target destination within the walkbox.
- **Synonyms / Forbidden Terms:** Route Finding, Navigation.
- **Example:** A* pathfinding computes the points the player character must walk through to get around an obstacle in the street.

### Point
- **Definition:** A 2D coordinate Value Object representing a discrete position `(x, y)` in scene or screen space.
- **Synonyms / Forbidden Terms:** Coordinate Pair, Pos, Vector2D.
- **Example:** The player character walks towards the target Point(x=320, y=140).

### Dimension
- **Definition:** A 2D size Value Object representing the spatial extent `(width, height)` of an entity, viewport, or bounding region.
- **Synonyms / Forbidden Terms:** Size, Extent, Bounds Size.
- **Example:** The virtual canvas has a fixed Dimension(width=1920, height=1080).


