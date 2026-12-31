---
id: UG-FW-AUTHOR-NAVIGATION
title: Walkboxes, A* Pathfinding & Movement Controllers
type: userguide
status: active
description: Authoring guide for Walkbox polygons, geometric Value Objects, A* pathfinding with obstacle avoidance, destination walking, and autonomous movement controllers.
tags: [userguide, framework, content-author, walkbox, pathfinding, movement]
---

# Walkboxes, A* Pathfinding & Movement Controllers

PACFramework's navigation subsystem runs completely headlessly on strongly-typed 2D geometric Value Objects, providing non-convex **Walkbox** navigation, obstacle avoidance, and declarative autonomous NPC/scenery movement.

---

## 1. Coordinate Value Objects & Walkbox Clamping

PACFramework strictly separates declarative authoring coordinates from continuous runtime simulation coordinates:

| Context | Value Objects | Coordinate Type |
| :--- | :--- | :--- |
| **Declarative Scene YAML/JSON** | `PixelPoint`, `PixelPolygon`, `PixelBoundingBox` | Exact `int` virtual pixels |
| **Runtime Simulation & Math** | `Point`, `Dimension`, `Polygon`, `BoundingBox` | Continuous `float` coordinates |

- **Walkbox Clamping (`clamp_point_to_walkbox`):** When a player clicks outside the Scene's `Walkbox`, the target is projected onto the nearest reachable point on the Walkbox boundary.
- **Cardinal Orientation (`Direction`):** Movement vectors resolve deterministically into `NORTH`, `SOUTH`, `EAST`, or `WEST` to drive directional `walk_*` / `idle_*` / `wait_*` animations.

```yaml
scenery:
  walkbox:
    points:
      - [100, 90]
      - [1820, 90]
      - [1820, 320]
      - [1100, 320]
      - [980, 240]
      - [100, 240]
```

---

## 2. Visibility-Graph A* Pathfinding & Obstacle Avoidance

`find_path` constructs a visibility graph over the non-convex `Walkbox` vertices and active obstacle footprints, executing **Pathfinding (A\*)** with a Euclidean distance heuristic:

- **Blocking Obstacles:** Mark any scenery drawable with `blocks_movement: true` and configure its footprint (`obstacle_width`, `obstacle_depth_y`).
- **Target Clamping:** Click targets inside an obstacle footprint are automatically pushed outside (`clamp_point_outside_obstacles`) before routing.
- **Line-of-Sight Smoothing:** Redundant intermediate waypoints are collapsed whenever an unobstructed straight segment connects two non-adjacent path nodes.

```yaml
drawings:
  - type: "static_image"
    id: "crate"
    image: "props/crate.png"
    drawbox:
      bottom_left: [760, 180]
      top_right: [860, 290]
    blocks_movement: true
    obstacle_width: 100
    obstacle_depth_y: 40
```

---

## 3. Point-and-Click Destination Movement & Entrance Transitions

The player character uses `DestinationMovementController` (`DestinationMovementConfig`):
- Advances smoothly along queued A* waypoints at the configured walking speed, updating `Direction` automatically and halting cleanly on arrival.
- Clicking a scene-transition `Hotspot` walks the player to the hotspot's `walk_to` coordinate before triggering the transition to the target scene's `EntranceModel`.
- Clicking a new location mid-walk interrupts the active path immediately and recomputes a fresh path from the character's current position.

---

## 4. Autonomous Movement Controllers

All movement controllers implement `MovementController` and register polymorphically in the movement registry so you can configure NPCs, creatures, and animated props declaratively in scene YAML:

### Patrol (`patrol` / `PatrolMovementConfig`)
Moves an entity along ordered waypoints with `loop` or `ping_pong` traversal and optional waypoint pause intervals:

```yaml
movement:
  type: "patrol"
  speed: 90.0
  mode: "ping_pong"
  pause_duration: 1.5
  waypoints:
    - [400, 210]
    - [920, 210]
    - [1250, 260]
```

### Elliptical Orbit (`ellipse` / `EllipseMovementConfig`)
Drives ambient creatures (e.g., insects, birds, floating wisps) along elliptical orbits with configurable center, radii, and optional stochastic vertical drift (`elevation_drift: int = 0`, oscillating in `[-elevation_drift, +elevation_drift]` around the drawing's `elevation`):

```yaml
elevation: 110
movement:
  type: "ellipse"
  center: [960, 620]
  radius_x: 180
  radius_y: 45
  elevation_drift: 15
```

### Stationary (`stationary` / `StationaryMovementConfig`)
Anchors a fixed-position entity in place while playing its configured animation action (defaulting to `loop`):

```yaml
movement:
  type: "stationary"
  action: "loop"
```

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-NAVIGATION-MOVEMENT-001` | [FW-NAVIGATION-MOVEMENT](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) | Geometric Value Objects, `clamp_point_to_walkbox`, and 4-way `Direction` resolution. |
| `F-FW-NAVIGATION-MOVEMENT-002` | [FW-NAVIGATION-MOVEMENT](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) | Visibility-graph A* `find_path`, blocking obstacle avoidance, and line-of-sight smoothing. |
| `F-FW-NAVIGATION-MOVEMENT-003` | [FW-NAVIGATION-MOVEMENT](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) | `DestinationMovementController`, `walk_to` entrance routing, and mid-walk interruption. |
| `F-FW-NAVIGATION-MOVEMENT-004` | [FW-NAVIGATION-MOVEMENT](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) | Declarative `patrol`, `ellipse`, and `stationary` movement controllers and registry polymorphism. |
