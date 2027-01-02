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
- **Definition:** A named polygon defining a walkable area inside a scene where the player character is permitted to move; a scene may compose its walkable space from one or more overlapping or edge-touching walkboxes, optionally gated by an `enabled_if` narrative condition.
- **Synonyms / Forbidden Terms:** Navigation Mesh, Move Zone, Walkmesh.
- **Example:** The pathfinding algorithm constrains the character's movement within the scene's walkbox.

### Hotspot
- **Definition:** An interactive region in a scene defined by a polygon that the player can look at, talk to, walk to, or use items on.
- **Synonyms / Forbidden Terms:** Trigger, Click Zone, Interaction Point.
- **Example:** The tavern door is a hotspot that triggers a transition to the inside scene when unlocked.

### Inventory Item
- **Definition:** An object collected by the player (e.g., rusty key) that is stored in the inventory database and can be used on hotspots. Canonical IDs follow `item.<identifier>`.
- **Synonyms / Forbidden Terms:** Object, Loot, Tool.
- **Example:** The player uses the "item.key" inventory item on the tavern door hotspot.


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
- **Definition:** A declarative YAML/JSON document (`SpriteManifestModel`) that defines frame dimensions, image paths, and named animation sequences (`walk_*`, `idle_*`, `wait_*`, `loop`) for an entity or object spritesheet.
- **Synonyms / Forbidden Terms:** Atlas Descriptor, Frame Mapping, Spritesheet Config.
- **Example:** The player's animation manager reads `player.yaml` to resolve animation frames uniformly without inspecting raw image files.

### Object Sheet
- **Definition:** A single composite image asset containing multiple distinct static scenery objects packed into rectangular regions (e.g. `wild_west_shop_objectsheet.png`).
- **Synonyms / Forbidden Terms:** Tile Atlas, Prop Sheet, Static Atlas.
- **Example:** The wild west shop props are stored together in a single Object Sheet image instead of dozens of separate PNG files.

### Object-Sheet Manifest
- **Definition:** A declarative YAML/JSON document (`ObjectSheetManifestModel`) paired with an `Object Sheet` image that maps named object identifiers (`object_id`) to their top-left pixel bounding regions (`x`, `y`, `width`, `height`) for cropped sub-region rendering and unified Scene Designer selection.
- **Synonyms / Forbidden Terms:** Atlas JSON, Crop Map, Region Config.
- **Example:** Selecting `barrel` from `wild_west_shop_objectsheet.yaml` loads only the `(x, y, width, height)` sub-region of `wild_west_shop_objectsheet.png`.

### Idle Keyframe (`idle_<direction>`)
- **Definition:** A discrete, single-frame static posture of an entity in a specific orientation (`idle_south`, `idle_east`, `idle_north`, `idle_west`) representing its resting or standing pose.
- **Synonyms / Forbidden Terms:** Static Frame, Freeze Frame, Stand Pose.
- **Example:** When the player stops moving and has no active wait animation, the renderer falls back to the `idle_south` keyframe.

### Wait Animation (`wait_<direction>`)
- **Definition:** A multi-frame animation sequence played while an entity remains inactive in an orientation (e.g. subtle breathing, fidgeting, or looking around) before or between player interactions.
- **Synonyms / Forbidden Terms:** Idle Animation, Breathing Loop, Fidget Sequence.
- **Example:** While waiting for the user's next command, the NPC plays its `wait_south` animation cycle.

### Loop Animation (`loop`)
- **Definition:** The canonical continuous playback animation sequence for stationary/scenery objects (e.g. fire flickering, smoke drifting) and the standard 360-degree turntable preview sequence (`South -> East -> North -> West`) for characters in editor dialogs.
- **Synonyms / Forbidden Terms:** Run (when applied to stationary objects), Continuous Playback, Turntable Preview.
- **Example:** The smoke scenery object continuously loops its `loop` animation, and the animation chooser previews characters using their turntable `loop`.

### ActionList / Cutscene Queue
- **Definition:** An asynchronous execution queue for handling sequences of non-interactive events, such as play dialogue, move camera, play sound, or animate character.
- **Synonyms / Forbidden Terms:** Event Sequence, Script Queue.
- **Example:** After unlocking the door, the engine runs an ActionList that locks player input, plays an unlocking sound, animates the door opening, and then loads the tavern scene.

### Pathfinding (A*)
- **Definition:** The algorithm used by the engine to calculate a collision-free path for the player character from their current position to a target destination within the walkbox.
- **Synonyms / Forbidden Terms:** Route Finding, Navigation.
- **Example:** A* pathfinding computes the points the player character must walk through to get around an obstacle in the street.

### Point
- **Definition:** A continuous 2D coordinate Value Object (`x: float, y: float`) representing a sub-pixel position or spatial offset in runtime simulation, kinematics, interpolation, camera scrolling, and pathfinding math.
- **Synonyms / Forbidden Terms:** Coordinate Pair, Pos, Vector2D.
- **Example:** During frame updates, the player character interpolates smoothly towards `Point(x=320.5, y=140.25)`.

### PixelPoint
- **Definition:** A discrete 2D coordinate Value Object (`x: int, y: int`) representing an exact integer virtual-pixel position in declarative scene and authoring definitions (e.g., walkbox vertices, hotspot polygons, `walk_to`, `start_point`, entrances, static drawing `position`, patrol waypoints, ellipse centers).
- **Synonyms / Forbidden Terms:** IntPoint, GridPos, PixelCoord.
- **Example:** The hotspot defines its interaction target at `PixelPoint(x=320, y=140)`.

### PixelPolygon
- **Definition:** A 2D polygon Value Object defined by an ordered sequence of `PixelPoint` vertices representing declarative scene geometry such as a walkbox or hotspot boundary.
- **Synonyms / Forbidden Terms:** IntPolygon, GridPoly.
- **Example:** The scene walkbox is authored as a `PixelPolygon` on the integer virtual-pixel grid.

### PixelBoundingBox
- **Definition:** A 2D axis-aligned bounding box Value Object defined by `bottom_left: PixelPoint` and `top_right: PixelPoint` representing integer virtual-pixel rectangular bounds.
- **Synonyms / Forbidden Terms:** IntRect, PixelRect, GridBox.
- **Example:** A static scenery drawing specifies its placement using `PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=160, y=130))`.

### Dimension
- **Definition:** A 2D size Value Object representing the spatial extent `(width, height)` of an entity, viewport, or bounding region.
- **Synonyms / Forbidden Terms:** Size, Extent, Bounds Size.
- **Example:** The virtual canvas has a fixed Dimension(width=1920, height=1080).

### Scene Editor
- **Definition:** An Arcade-native visual authoring tool launched via CLI to inspect, create, and modify scene definitions (`room_*.yaml`), walkboxes, hotspots, and entities.
- **Synonyms / Forbidden Terms:** Level Editor, Room Builder, Map Editor.
- **Example:** The developer launches the Scene Editor via `pac editor scene demo_game/assets/data/scenes/room_street.yaml`.

### Gizmo
- **Definition:** An interactive visual manipulator rendered on the editor viewport canvas representing geometric shapes (vertices, edges, polygons, bounding boxes, or directional arrows) that can be clicked and dragged.
- **Synonyms / Forbidden Terms:** Handle, Widget (in rendering context), Manipulator Control.
- **Example:** The walkbox gizmo displays draggable vertex handles along the polygon boundary.

### Scene Debug View
- **Definition:** A lightweight runtime gameplay mode within the Scene Editor window that executes a single scene with injected story flags and inventory state, while hiding non-essential HUD elements (menu button, inventory bar).
- **Synonyms / Forbidden Terms:** Test Screen, Sandbox Mode, Preview Window.
- **Example:** In Scene Debug View, the developer tests the door unlocking interaction directly without loading the full game or title screen.

### LPC Sprite Creator
- **Definition:** An authoring tool used to search, composite, preview, and export layered Liberated Pixel Cup (LPC) sprite sheets and their animation manifests.
- **Synonyms / Forbidden Terms:** Character Generator, Paperdoll Maker.
- **Example:** The LPC Sprite Creator generates the final walking sprite sheet for an NPC and writes its manifest.

### Canvas Pane
- **Definition:** An autonomous rendering and interaction layer within the Scene Designer canvas implementing the `CanvasPane` protocol (`is_active`, `draw()`, `on_mouse_...`).
- **Synonyms / Forbidden Terms:** Canvas Layer, Overlay Widget, Subview.
- **Example:** The Scene Designer coordinates three Canvas Panes: GamePane, GuidePane, and EditorPane.

### GamePane
- **Definition:** The bottom canvas pane (Z=1) rendering a 100% passive, game-accurate visual representation of the game world (background, depth-sorted scenery and character drawables, player character preview, and disabled-by-default foreground). It has 0% interactivity and unconditionally ignores mouse events.
- **Synonyms / Forbidden Terms:** Background Layer, Game View, Play Layer.
- **Example:** The lantern art, old man sprite, and background bitmap are drawn on the GamePane.

### GuidePane
- **Definition:** The middle canvas pane (Z=2) rendering neutral, non-interactive visual reference guides, boundaries, and trajectories for all scene entities (walkbox wireframes, hotspot triggers, obstacle footprints, patrol lines, orbital rings). Toggled globally via the "Show Guides" toolbar action.
- **Synonyms / Forbidden Terms:** Helper Layer, Wireframe Overlay, Debug Grid.
- **Example:** Walkbox outlines and waypoint dotted lines are visible on the GuidePane without intercepting clicks.

### EditorPane
- **Definition:** The top canvas pane (Z=3) hosting interactive manipulation handles and gizmos strictly for the single entity currently selected in the Scene Hierarchy tree. It has exclusive event priority for handle drags and clicks.
- **Synonyms / Forbidden Terms:** Tool Layer, Interaction Layer, Gizmo Layer.
- **Example:** Selecting the walkbox in the tree displays solid vertex handles on the EditorPane for dragging.

### Perspective Scaling
- **Definition:** A rendering calculation that dynamically scales sprites based on their vertical depth (ground Y coordinate) between a near horizon (`y_near`) and far horizon (`y_far`), matching human optical perspective.
- **Synonyms / Forbidden Terms:** Depth Scaling, Y-Scaling, Distance Shrink.
- **Example:** The player character sprite on GamePane uses perspective scaling to shrink as it walks towards the top of the street.

### Anchor Offset Y (`anchor_offset_y`)
- **Definition:** The vertical distance in pixels from the bottom edge of a sprite frame or image up to the object's true ground-contact base line (e.g., character feet or prop base). Used to compensate for transparent bottom padding without distorting ground Z-order sorting; scales vertically with `draw_height / native_height` (including `Perspective Scaling` on entity-driven drawables and the `Player`).
- **Synonyms / Forbidden Terms:** Foot Offset, Bottom Padding, Pivot Shift.
- **Example:** An LPC character with 10 pixels of transparent padding below its feet sets `anchor_offset_y: 10` so its feet align with its ground anchor point at all perspective scales.

### Elevation (`elevation`)
- **Definition:** The vertical height in unscaled virtual pixels above the ground plane (`ground_y`) at which a drawable or the `Player` hovers or flies, shifting rendered visuals and interactive hitboxes upward without altering ground-plane Z-order sorting or ground drop-shadow placement.
- **Synonyms / Forbidden Terms:** Ground Offset (legacy), Altitude Y-Offset, Float Height.
- **Example:** A flying bat orbiting above the street sets `elevation: 110` with `elevation_drift: 15` so it hovers 110 pixels above its ground anchor while sorting behind foreground objects at the correct ground depth.

### Scene Bundle
- **Definition:** A self-contained directory (`assets/scenes/[<zone>/]<scene_id>/`) co-locating a Scene's declarative definition (`scene.yaml`) together with its scene-exclusive media (`backgrounds/`, `objects/`, `sprites/`, optional `audio/`, `story.ink`, and `i18n/`).
- **Synonyms / Forbidden Terms:** Room Package, Level Folder, Scene Pack.
- **Example:** Moving the `saloon_int` Scene Bundle into the `town` Zone preserves all scene-local background and object references without editing `scene.yaml`.

### Shared Core
- **Definition:** The centralized directory (`assets/shared/`) holding game-wide, cross-scene runtime assets reused across two or more Scenes (inventory items and icons, player and recurring NPC sprites, shared Object Sheets, shared music/ambience/UI audio, global UI art, global i18n catalogs, and the root Ink story entrypoint).
- **Synonyms / Forbidden Terms:** Global Dump, Common Assets, Root Resources.
- **Example:** The player spritesheet and global inventory database live in the Shared Core under `assets/shared/`.

### Zone
- **Definition:** An optional single-level organizational grouping folder (`assets/scenes/<zone>/<scene_id>/`) used to cluster related Scene Bundles by location, region, or chapter for filesystem and Scene Designer navigation without altering runtime `scene_id` lookup.
- **Synonyms / Forbidden Terms:** Act Folder, World Bucket, Map Group.
- **Example:** `town_street_west` and `town_saloon_int` are grouped under the `town` Zone so the Scene Designer toolbar displays `town / town_saloon_int`.




