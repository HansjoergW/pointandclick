---
id: TASK-068
title: Dynamic Character Clearance Margin for Obstacle Avoidance
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: When navigating around obstacles, characters of different physical sizes (e.g. small animals like rats vs. human player characters or large NPCs) require proportional clearance margins to avoid clippi.
tags: [task, feature_implementation, dynamic, character, clearance, margin]
conversation_id: e91d8653-55f9-41bd-9e0a-2991d8642265
---

# TASK-068: Dynamic Character Clearance Margin for Obstacle Avoidance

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
  - **Design & Thought Log:** [TASK-068-thoughts.md](../../../scratch/TASK-068-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-068-logs.zip](./TASK-068-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
When navigating around obstacles, characters of different physical sizes (e.g. small animals like rats vs. human player characters or large NPCs) require proportional clearance margins to avoid clipping into obstacle boundaries with their sprite visuals.
The goal of this task is to make the clearance margin in pathfinding dynamic and per-entity, computing the obstacle inflation and waypoint clearance based on the entity's active physical radius and current perspective scale factor.

### 2. Functional & Technical Acceptance Criteria
- [x] Dynamic character radius in pathfinding: `find_path` accepts a `character_radius: float` (defaulting to e.g. 12.0px) to dynamically scale obstacle clearance and line-of-sight margins.
- [x] Perspective-scale awareness: `DestinationMovementController` computes the effective collision radius from `entity.radius * entity.current_scale` when requesting a path.
- [x] Entity independence: Path calculation does not alter static scene obstacle definitions; inflation is calculated mathematically during path generation.
- [x] No visual sprite clipping: A character navigating around a blocking scenery object maintains at least `character_radius` distance from the blocking boundary.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
- **Interface & API Changes:**
  - Update `find_path(start: Point, end: Point, walkbox: Polygon | None = None, obstacles: Sequence[Polygon] | None = None, character_radius: float = 12.0) -> list[Point]`
  - In `DestinationMovementController.set_destination`: compute `char_radius = float(entity.radius * getattr(entity, "current_scale", entity.scale))` and pass to `find_path`.
- **Algorithm Adjustments:**
  - `_generate_nav_nodes` uses `character_radius` as the margin for obstacle corner offset and inner walkbox corner clearance.
  - Obstacle line-of-sight checks take `character_radius` into account so straight rays passing closer than `character_radius` to obstacle edges are recognized as obstructed.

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
- [x] **Component: Navigation & Movement**
  - [MODIFY] [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/pathfinding.py) — dynamic obstacle margin & raycast containment check based on `character_radius`
  - [MODIFY] [destination.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/destination.py) — calculates `char_radius = entity.radius * char_scale` and passes it to `find_path`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_pathfinding.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/navigation/test_pathfinding.py) — added test verifying dynamic clearance distance scaling for small vs large entities

### 3. Execution Log / Notes
- Replaced fixed 4px obstacle margin with dynamic `character_radius` in `find_path`, `_generate_nav_nodes`, and `_is_line_of_sight_clear`.
- The visibility graph now tests line-of-sight against inflated obstacle bounding boxes directly proportional to the entity's size.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/navigation/test_pathfinding.py -v` (7/7 PASSED)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (ALL PASSED)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run ruff check src/ tests/` (PASSED)
- [x] **Type Checking:** `poetry run pyright src/` (PASSED)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (>= 90%, actual: 91.63%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (169 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90% -> 91.63%)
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
- [ ] Zip the conversation log folder to `TASK-068-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
