---
id: PRD-DYNAMIC-ENTITY-NAVIGATION
title: Dynamic Entity Navigation
type: prd
status: approved
description: Product design and feature specification for Dynamic Entity Navigation.
tags: [product, feature, design, dynamic, entity, navigation]
---

# Dynamic Entity Navigation & Arrival Lifecycle

## 1. Overview & Core Concept

In `pacframework`, movement and navigation capabilities are fully unified across all movable scene objects (`PlayerCharacterEntity`, NPCs, animals, companions, vehicles) via the `MovingEntity` base class and the `@runtime_checkable` `NavigableMovementController` protocol.

Rather than coupling destination-based pathfinding exclusively to the player avatar, any `MovingEntity` can navigate to target coordinates, follow walkboxes, and trigger sequential arrival callbacks (`on_arrival` / `on_destination_reached`).

```mermaid
graph TD
    Trigger["Action / Cutscene / Game Logic"] -->|"entity.set_destination(target, on_arrival)"| MovingEntity["MovingEntity (Player / NPC / Companion)"]
    MovingEntity -->|"delegates to"| NavCtrl["NavigableMovementController (e.g. DestinationMovementController)"]
    NavCtrl -->|"computes path"| Pathfinding["A* / Visibility Graph (find_path)"]
    NavCtrl -->|"advances waypoints on update()"| MovingEntity
    NavCtrl -->|"waypoint queue empty"| OnArrival["on_arrival() Callback & entity.on_destination_reached()"]
```

---

## 2. Key Use Cases & Scenarios

### A. Cutscenes & Scripted NPC Sequences
NPCs can naturally participate in scripted storytelling:
* **Entering the scene:** An NPC walks through the door into the bar, heads over to a counter (`set_destination(counter_pos, on_arrival=start_dialogue)`), and initiates conversation upon arrival.
* **Escaping / Exiting:** When startled, an NPC flees to an exit hotspot and despawns or transitions scenes.

### B. Dynamic Reactions to Player Interactions & Items
NPCs can react dynamically to environmental changes or player actions:
* **Distraction Mechanics:** The player throws a piece of meat to distract a guard dog. The dog entity switches its target (`dog.set_destination(meat_pos, on_arrival=eat_meat)`), clears its patrol state, and begins eating.
* **Fleeing Wildlife:** Birds on a fence fly/walk away when the player approaches within a certain proximity.

### C. Companion & Follower Systems
* **Follow the Leader:** A companion entity continuously updates its destination relative to the player's position (`set_destination(player.position + offset)`).
* **Commandable Actions:** The player orders a companion to interact with a switch on the other side of the room.

---

## 3. Configuration & Declarative Examples

### 3.1 Declarative Cutscene Action Sequence (JSON)

In scene configuration files (`data/scenes/*.json`), declarative cutscene steps can command any entity (not just `player`) to move:

```json
{
  "action_sequences": {
    "distract_guard_sequence": [
      {
        "action": "walk_to",
        "entity_id": "player",
        "target": "absolute",
        "position": [220, 100]
      },
      {
        "action": "walk_to",
        "entity_id": "guard_npc",
        "target": "relative_entity",
        "target_entity_id": "alarm_bell",
        "offset": [-20, 0]
      },
      {
        "action": "face_entity",
        "entity_id": "guard_npc",
        "direction": "up"
      },
      {
        "action": "start_dialog",
        "speaker": "Guard",
        "dialog": "Who rang the alarm?!"
      }
    ]
  }
}
```

### 3.2 Dynamic Scene Entity Definition (JSON)

An NPC defined as an `animated_sprite` in the scenery can start with a `stationary` or `patrol` controller and dynamically receive movement destinations in gameplay:

```json
{
  "id": "bartender_npc",
  "type": "animated_sprite",
  "image": "assets/sprites/bartender.png",
  "scale": 1.5,
  "speed": 120.0,
  "movement": {
    "type": "destination",
    "target": [320, 180]
  },
  "ground_offset": -10,
  "draw_shadow": true
}
```

---

## 4. Python API Usage

### Direct Entity Destination Order

```python
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import MovingEntity

# Assuming 'guard_entity' is resolved from SceneManager
def on_guard_reached_post():
    guard_entity.current_direction = "down"
    print("Guard reached destination and is now standing guard.")

guard_entity.set_destination(
    target=Point(x=450, y=120),
    walkbox=scene_manager.current_scene.walkbox,
    on_arrival=on_guard_reached_post,
)
```

### Checking Movement and Arrival State

```python
# Check if entity is currently traveling
if guard_entity.is_moving:
    print(f"Guard is currently moving along {len(guard_entity.waypoints)} waypoints.")

# Stop movement immediately
guard_entity.set_position(guard_entity.x, guard_entity.y)  # clears waypoints and on_arrival
```

---

## 5. Architectural Benefits

1. **Zero Class Checking (`isinstance` decoupling):** Engine logic tests against `NavigableMovementController` without coupling to specific concrete classes.
2. **Unified Player & NPC Abstraction:** Eliminates code duplication between `PlayerCharacterEntity` and NPC actors.
3. **Flexible Controller Swapping:** An entity can transition from `PatrolMovementController` to `DestinationMovementController` seamlessly at runtime.
