---
id: TASK-067
title: Enhance Pathfinding for Obstacles and Non-Convex Walkboxes
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "The current pathfinding implementation in `find_path` returns a direct straight line `[start, target]` (clamped to the walkbox boundary). This fails in two key scenarios: 1. When navigating non-convex."
tags: [task, feature_implementation, enhance, pathfinding, obstacles, non]
conversation_id: e91d8653-55f9-41bd-9e0a-2991d8642265
---

# TASK-067: Enhance Pathfinding for Obstacles and Non-Convex Walkboxes

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: 
  - Bug Report: 
  - ADR (Architecture Decision Record): 
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `e91d8653-55f9-41bd-9e0a-2991d8642265`
  - **Design & Thought Log:** [TASK-067-thoughts.md](../../../scratch/TASK-067-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-067-logs.zip](./TASK-067-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
The current pathfinding implementation in `find_path` returns a direct straight line `[start, target]` (clamped to the walkbox boundary). This fails in two key scenarios:
1. When navigating non-convex walkable areas (e.g. L-shaped or U-shaped walkboxes), a direct straight line cuts through non-walkable territory outside the polygon.
2. Obstacles (static scene objects, lamps, furniture, or other dynamic characters/entities) that block movement are ignored, allowing characters to walk straight through them.

The goal of this task is to enhance the navigation system and pathfinding algorithm using a Visibility Graph with A* search and String Pulling (Line-of-Sight optimization), so characters navigate smoothly around concave walkbox corners and ground-referenced obstacle bounds.

### 2. Functional & Technical Acceptance Criteria
- [x] Non-convex walkbox pathing: Moving between two points inside an L-shaped or concave polygon routes around concave inner corners without leaving the walkbox polygon.
- [x] Obstacle / Blocker support: Pathfinding supports defining non-walkable obstacle bounds / exclusion zones (e.g. bounding boxes/polygons of scenery objects, lamps, or character baseline exclusion areas) that paths must navigate around.
- [x] Ground-Pivot reference for Obstacles: Obstacle blocking areas relate directly to the base/ground pivot line ($Y_{\text{base}} = Y + \text{ground\_offset}$) used for Z-sorting, rather than the entire visual height of the sprite.
- [x] Configurable Blocker Depth / Dimensions: Obstacles occupy a defined horizontal footprint (width / X-span) and a vertical depth along the ground line (e.g. $[Y_{\text{base}} - \text{depth}_y, Y_{\text{base}} + \text{depth}_y]$ with a default of $\pm 3$–$4$ px depth), allowing characters to freely pass in front of or behind the obstacle.
- [x] Declarative `blocks_movement` Flag: Scenery objects / drawings can declare whether they block movement (`blocks_movement: true / false`), defaulting to `false` so non-ground or decorative elements (sky, wall decor, flying entities) do not impede movement.
- [x] Clearance / Safety Offset: Walkway routing incorporates a small clearance margin (e.g. 4px inward from walkbox corners and 4px outward from obstacle perimeters) so character sprites do not visually clip into blocking edges.
- [x] Direct Line-of-Sight Fast-Path & String Pulling: If there is an unobstructed direct line of sight between start and target (or intermediate waypoints), paths are simplified/shortened.
- [x] Target out-of-bounds / Obstacle handling: If the target destination is outside the walkbox or inside an obstacle, the target is clamped to the closest reachable valid point within the walkbox.
- [x] Decoupled & pure logic: The pathfinding logic in `pacframework.core.navigation.pathfinding` remains pure Python/geometry without direct UI/rendering dependencies, enabling fast headless unit testing.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
- **Data Model & Schema Changes:**
  - Add optional fields to `DrawingBaseModel` (and `data/schemas/scene.schema.json`):
    - `blocks_movement: bool = False`
    - `obstacle_depth_y: float = 6.0` (Total depth $\Delta Y$, default $\pm 3.0$ px around ground pivot)
    - `obstacle_width: float | None = None` (Default: width derived from drawbox/texture)
  - Add obstacle geometric representation in `pacframework.core.navigation.geometry`:
    - Helper to construct obstacle `Polygon` from ground pivot $(x, y_{\text{base}})$, width, and depth $y$.
- **Algorithm & Navigation Design:**
  - **Visibility Graph with A\* Search:**
    1. Nodes: Start point, Clamped End point, Concave inner vertices of the walkbox, and outer vertices of all active obstacle polygons (expanded by 4px clearance margin).
    2. Visibility / Line-of-Sight: An edge $(A, B)$ exists if segment $AB$ lies entirely inside the walkbox polygon and does not intersect any obstacle polygon interior.
    3. A* Search: Find the shortest path through the visibility graph from start to end.
    4. String Pulling / Post-Processing: Prune collinear or direct-LOS intermediate nodes.
  - **Fast-Path:** If direct raycast from `start` to `clamped_end` is valid, immediately return `[start, clamped_end]`.
- **Interface & API Changes:**
  - Update `find_path(start: Point, end: Point, walkbox: Polygon | None, obstacles: Sequence[Polygon] | None = None) -> list[Point]`.
  - Update `SceneManager` to collect active obstacle polygons (filtering for `blocks_movement=True` and evaluating `visible_if`).
  - Update `DestinationMovementController` to pass scene obstacle polygons into `find_path`.
- **Performance / Caching:**
  - Static obstacles and walkbox visibility graph can be cached per scene instance and invalidated only if dynamic obstacles change.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Navigation / Pathfinding & Scene**
  - [MODIFY] [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/pathfinding.py) — Visibility Graph, A* Search, Raycasting, String Pulling, Obstacle Clamping
  - [MODIFY] [geometry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/geometry.py) — `BoundingBox.to_obstacle_polygon`, `create_ground_obstacle`, polygon raycasting
  - [MODIFY] [base.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/base.py) — `NavigableMovementController` Protocol extended with `obstacles`
  - [MODIFY] [destination.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/destination.py) — `DestinationMovementController` passes obstacles to `find_path`
  - [MODIFY] [drawings.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/drawings.py) — `blocks_movement`, `obstacle_depth_y`, `obstacle_width` fields in `DrawingBaseModel`
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py) — `get_active_obstacles()`, obstacle-aware `is_walkable()`
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py) — passes active scene obstacles to destination navigation
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py) — `MovingEntity.set_destination` obstacles parameter
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json) — Schema validation for obstacle properties

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_pathfinding.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/navigation/test_pathfinding.py) — Added test cases for L-shaped walkbox pathing, obstacle avoidance, and obstacle clamping

### 3. Execution Log / Notes
- Replaced direct straight-line pathing with a Visibility Graph + A* algorithm.
- Implemented raycasting line-of-sight checks with segment intersection and dense interior sampling to prevent cutting through concave walkbox holes or obstacle boxes.
- Integrated `get_active_obstacles()` in `SceneManager` which calculates obstacle footprints around the ground baseline ($Y_{\text{base}} = Y + \text{ground\_offset}$).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/navigation/test_pathfinding.py -v` (6/6 PASSED)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (ALL PASSED)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run ruff check src/ tests/` (PASSED)
- [x] **Type Checking:** `poetry run pyright src/` (PASSED)

### 2. Compliance Check
- [x] Layer boundaries are respected (pure navigation core in pacframework.core.navigation).
- [x] Test coverage meets the framework's threshold requirements (>= 90%, actual: 92.04%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (162 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90% -> 92.04%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-067-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
