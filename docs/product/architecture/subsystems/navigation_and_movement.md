---
id: ARC-NAVIGATION-AND-MOVEMENT
title: Navigation And Movement
type: architecture
status: approved
description: Architecture specification for Navigation And Movement.
tags: [architecture, subsystem, navigation, and, movement]
---

# Subsystem: Navigation, Geometry & Movement Controllers

## 1. Overview & Motivation

In a Point & Click adventure, characters do not roam freely across unbounded 3D space; they are constrained to **walkable 2D polygons (walkboxes)**. Static obstacles (furniture, props) must be circumnavigated, and NPCs require autonomous movement behaviors (patrol routes, floating loops).

The subsystem is **100% headless** under `pacframework/core/navigation/` and partitioned into three areas:
1. **Geometric Primitives (`geometry.py`):** Mathematical utilities (point-in-polygon, euclidean distance, line intersection).
2. **Pathfinding (`pathfinding.py`):** Visibility graph construction and A* search traversing non-convex polygons and avoiding obstacles.
3. **Movement Controllers (`controllers/`):** Plug-and-play controllers driving entity kinematics (walk-to, patrol routes, elliptical floating).

```mermaid
graph TD
    subgraph CoreGeometry ["1. Geometry & Data Structures"]
        Point["Point (x, y)"]
        Dimension["Dimension (width, height)"]
        Poly["Polygon (Vertices, Holes)"]
        BBox["BoundingBox (AABB)"]
    end

    subgraph CorePathfinding ["2. Pathfinding Engine"]
        Solver["Pathfinder (Visibility Graph + A*)"]
        Obs["Obstacle Avoidance (blocks_movement)"]
    end

    subgraph MovementControllers ["3. Movement Controllers"]
        Base["BaseMovementController"]
        Dest["DestinationMovementController (Walk-To)"]
        Patrol["PatrolMovementController (Waypoints)"]
        Ellipse["EllipseMovementController (Orbit / Hover)"]
    end

    Poly --> Solver
    Obs --> Solver
    Point --> MovementControllers
    Solver --> Dest
    Base --> Dest
    Base --> Patrol
    Base --> Ellipse
```

---

## 2. Walkboxes & Geometry Engine (`geometry.py`)

* **Polygon Representation:** Walkboxes are defined as 2D polygons using an ordered sequence of vertices.
* **Point-in-Polygon (Ray Casting):** Determines whether target coordinates lie inside the accessible region.
* **Closest Point on Perimeter:** When a player clicks outside the walkbox (e.g. on a wall), the `Pathfinder` clamps the destination to the closest reachable point along the polygon boundary.

---

## 3. Pathfinding Pipeline (`pathfinding.py`)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Player Click (Target X, Y)
    participant Scene as SceneManager
    participant PF as Pathfinder
    participant VisGraph as Visibility Graph
    participant Entity as PlayerCharacterEntity

    Player->>Scene: click(target_x, target_y)
    Scene->>PF: find_path(start, target, walkbox, obstacles)
    Note over PF: 1. Start/target clamping on walkbox
    PF->>VisGraph: Build Visibility Graph (line-of-sight between vertices)
    Note over VisGraph: Edges do not intersect obstacles
    VisGraph-->>PF: Node Graph
    PF->>PF: A* Search (Heuristic: Euclidean Distance)
    PF-->>Scene: Waypoint list [P1, P2, P3]
    Scene->>Entity: set_path([P1, P2, P3])
    Note over Entity: DestinationMovementController follows path
```

### Algorithm Characteristics:
1. **Visibility Graph:** Builds an edge network connecting start, destination, and all convex vertices of walkbox polygons and obstacle outlines.
2. **Ray-Segment Intersection:** Tests whether prospective line-of-sight edges cross walls or obstacle edges.
3. **A* Path Solver:** Computes the shortest path traversing the visibility graph.
4. **String Pulling / Smoothing:** Eliminates redundant waypoints when a clear line of sight connects non-adjacent nodes.

---

## 4. Movement Controller Hierarchy (`controllers/`)

Entity movement is governed by `BaseMovementController`, which calculates updated position and facing direction each frame (`update(dt)`):

```mermaid
classDiagram
    class BaseMovementController {
        <<abstract>>
        +update(entity, dt)*
        +is_moving() bool
    }

    class DestinationMovementController {
        +path: list[Point]
        +speed: float
        +set_destination(target)
        +update(entity, dt)
    }

    class PatrolMovementController {
        +config: PatrolMovementConfig
        +waypoints: list[Point]
        +mode: Loop | PingPong
        +wait_timer: float
        +update(entity, dt)
    }

    class EllipseMovementController {
        +config: EllipseMovementConfig
        +center: Point
        +radius_x: float
        +radius_y: float
        +angular_speed: float
        +update(entity, dt)
    }

    BaseMovementController <|-- DestinationMovementController
    BaseMovementController <|-- PatrolMovementController
    BaseMovementController <|-- EllipseMovementController
```

### Controller Implementations:

| Controller | Configuration (`*Config`) | Behavior & Use Case |
| :--- | :--- | :--- |
| **`DestinationMovementController`** | Direct parameters (`speed`) | Default for the player character. Follows waypoints from pathfinding and halts upon reaching destination. |
| **`PatrolMovementController`** | `PatrolMovementConfig` (Pydantic) | Autonomous NPCs. Follows waypoints sequentially with support for pause intervals (`wait_time`) and `loop`/`ping_pong` cycles. |
| **`EllipseMovementController`** | `EllipseMovementConfig` (Pydantic) | Floating/flying entities (birds, spirits, dust particles). Traverses elliptical orbits with stochastic drift. |
| **`StationaryMovementController`** | None | Stationary entities that remain in place but react to interactions. |

---

## 5. Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Core** | `core/navigation/geometry.py` | `Point`, `Polygon`, `BoundingBox` | Mathematical 2D primitives and intersection tests. |
| **Core** | `core/navigation/pathfinding.py` | `Pathfinder` | Visibility graphs, obstacle avoidance, and A* solver. |
| **Core** | `core/navigation/controllers/base.py` | `BaseMovementController` | Abstract kinematics foundation. |
| **Core** | `core/navigation/controllers/patrol.py` | `PatrolMovementConfig`, `PatrolMovementController` | NPC waypoint patrols. |
| **Core** | `core/navigation/controllers/ellipse.py` | `EllipseMovementConfig`, `EllipseMovementController` | Orbital and floating movement trajectories. |
| **Core** | `core/navigation/controllers/destination.py` | `DestinationMovementConfig`, `DestinationMovementController` | Destination-directed walking. |
| **Debug** | `debug/walkbox_overlay.py` | `WalkboxDebugOverlay` | In-game diagnostic visualization of walkable polygons and paths. |
| **Editor** | `editor/gizmos/navmesh_gizmo.py` | `NavMeshGizmo` | Interactive vertex manipulation for walkboxes in scene editors. |
