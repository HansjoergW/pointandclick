---
id: SPEC-FW-NAVIGATION-MOVEMENT
context_id: FW-NAVIGATION-MOVEMENT
title: "Framework Walkbox Navigation, A* Pathfinding & Movement Controllers"
type: specification
status: ACTIVE
description: "Defines walkbox geometry Value Objects, visibility-graph A* pathfinding with obstacle avoidance, point-and-click destination walking with entrance transitions, and autonomous movement controllers (patrol, ellipse/orbit, stationary)."
last_updated: 2026-11-29
tags: [specification, framework, navigation, walkbox, pathfinding, astar, movement, controllers]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-VIEWPORT-CAMERA
---

# SPEC-FW-NAVIGATION-MOVEMENT: Framework Walkbox Navigation, A* Pathfinding & Movement Controllers

## Context

### Scope & Boundaries
- **In Scope:** Headless 2D geometric Value Objects (`Point`, `Dimension`, `Polygon`, `BoundingBox`, `PixelPoint`, `PixelPolygon`, `PixelBoundingBox`, `Direction`), `Walkbox` containment and boundary clamping, visibility-graph `Pathfinding (A*)` with obstacle avoidance and line-of-sight smoothing, point-and-click destination movement and entrance routing, and polymorphic movement controllers (`DestinationMovementController`, `PatrolMovementController`, `EllipseMovementController`, `StationaryMovementController`).
- **Out of Scope:** Component registry infrastructure (`SPEC-FW-ENGINE-BOOTSTRAP`), sprite rendering and `Perspective Scaling` (`SPEC-FW-SCENE-RENDERING`), screen-to-world click unprojection (`SPEC-FW-VIEWPORT-CAMERA`), and hotspot action/dialogue execution (covered by gameplay/narrative specifications).

### Narrative Story
> **As a** player clicking through a room or a game developer choreographing NPCs and ambient creatures,
> **I want** characters to navigate smoothly within walkboxes around obstacles using A* pathfinding and support declarative patrol, orbital, and stationary movement controllers,
> **So that** movement feels responsive, never clips through walls or furniture, and requires no custom per-NPC kinematic code.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Registers movement controller configs and factories in the movement `ComponentRegistry`.
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Supplies scene `Walkbox` polygons, obstacle drawables (`blocks_movement`), and `EntranceModel` definitions.
- [SPEC-FW-VIEWPORT-CAMERA](./FW-VIEWPORT-CAMERA.md) — Unprojects mouse clicks into world coordinates consumed by pathfinding.

---

## Features

### F-FW-NAVIGATION-MOVEMENT-001: Walkbox Geometry & Coordinate Value Objects
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `bcbf3`

Navigation operates headlessly on strongly-typed 2D geometric Value Objects, separating discrete declarative authoring coordinates from continuous runtime simulation coordinates and clamping out-of-bounds targets onto the `Walkbox`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NAVIGATION-MOVEMENT-001-C-001` | Runtime simulation uses continuous Value Objects (`Point`, `Dimension`, `Polygon`, `BoundingBox`), while declarative scene definitions use discrete integer virtual-pixel Value Objects (`PixelPoint`, `PixelPolygon`, `PixelBoundingBox`). | `DEFINED` | `false` | `dad1f` |
| `F-FW-NAVIGATION-MOVEMENT-001-C-002` | Point-in-polygon containment and nearest-boundary projection clamp out-of-bounds target clicks (`clamp_point_to_walkbox`) onto the closest reachable edge of the scene's `Walkbox`. | `DEFINED` | `false` | `e95eb` |
| `F-FW-NAVIGATION-MOVEMENT-001-C-003` | `Direction` resolves 4-way cardinal orientations (`NORTH`, `SOUTH`, `EAST`, `WEST`) deterministically from movement vectors and angles to drive character animation facing. | `DEFINED` | `false` | `5661e` |

---

### F-FW-NAVIGATION-MOVEMENT-002: Visibility-Graph A* Pathfinding & Obstacle Avoidance
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `dcc87`

`Pathfinding (A*)` computes shortest collision-free paths across non-convex `Walkbox` polygons while routing around blocking scenery obstacles.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NAVIGATION-MOVEMENT-002-C-001` | `find_path` builds a visibility graph over walkbox vertices and obstacle boundaries and executes `Pathfinding (A*)` with a Euclidean distance heuristic to find shortest collision-free routes. | `DEFINED` | `false` | `d7c10` |
| `F-FW-NAVIGATION-MOVEMENT-002-C-002` | Scene drawables marked `blocks_movement: true` contribute blocking footprints (`obstacle_width`, `obstacle_depth_y`); targets falling inside an obstacle are clamped outside (`clamp_point_outside_obstacles`) prior to routing. | `DEFINED` | `false` | `e6883` |
| `F-FW-NAVIGATION-MOVEMENT-002-C-003` | Visibility-graph line-of-sight smoothing eliminates redundant intermediate waypoints when an unobstructed straight segment connects non-adjacent path nodes. | `DEFINED` | `false` | `aa733` |

---

### F-FW-NAVIGATION-MOVEMENT-003: Point-and-Click Destination Movement & Entrance Transitions
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `96e3d`

The player character follows computed waypoint sequences smoothly to clicked destinations and walks to interaction or entrance coordinates before triggering scene transitions.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NAVIGATION-MOVEMENT-003-C-001` | `DestinationMovementController` (configured via `DestinationMovementConfig`) advances an entity along queued A* waypoints at its configured speed, updates facing direction, and halts cleanly upon arrival. | `DEFINED` | `false` | `faca4` |
| `F-FW-NAVIGATION-MOVEMENT-003-C-002` | Clicking a scene-transition hotspot routes the player to the hotspot's `walk_to` coordinate before dispatching the transition to the target scene's corresponding `EntranceModel`. | `DEFINED` | `false` | `0ba3c` |
| `F-FW-NAVIGATION-MOVEMENT-003-C-003` | Issuing a new walk click interrupts any in-progress destination path immediately and computes a fresh path from the character's current position. | `DEFINED` | `false` | `0e17b` |

---

### F-FW-NAVIGATION-MOVEMENT-004: Autonomous Movement Controllers
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `4738d`

Declarative, plug-and-play movement controllers drive autonomous NPCs, ambient creatures, and stationary animated scenery without custom game-loop boilerplate.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NAVIGATION-MOVEMENT-004-C-001` | `PatrolMovementController` (`PatrolMovementConfig`) moves entities along declarative waypoint lists supporting `loop` and `ping_pong` traversal modes and optional pause intervals at waypoints. | `DEFINED` | `false` | `3f563` |
| `F-FW-NAVIGATION-MOVEMENT-004-C-002` | `EllipseMovementController` (`EllipseMovementConfig`) moves entities along elliptical orbits with configurable center, radii, angular speed, and optional stochastic vertical drift. | `DEFINED` | `false` | `faf5d` |
| `F-FW-NAVIGATION-MOVEMENT-004-C-003` | `StationaryMovementController` (`StationaryMovementConfig`) keeps fixed-position entities anchored in place while playing their configured animation action (defaulting to `loop`). | `DEFINED` | `false` | `c345e` |
| `F-FW-NAVIGATION-MOVEMENT-004-C-004` | All movement controllers implement `MovementController` and register polymorphically in the movement registry so game developers can declare built-in or custom movement behaviors in scene files. | `DEFINED` | `false` | `ea013` |

---

## References

### Ref: Subsystem Architecture
- [Navigation & Movement Subsystem](../../architecture/subsystems/navigation_and_movement.md)
