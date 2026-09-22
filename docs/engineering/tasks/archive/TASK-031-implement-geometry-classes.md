---
id: TASK-031
title: Implement Geometry Classes
type: task
status: completed
task_type: REFACTORING
description: Introduce a dedicated geometry component (`src/pacframework/navigation/geometry.py`), replacing ad-hoc `tuple[float, float]` points and polygon vertex lists with explicit `Point` and `Polygon` classes.
tags: [task, refactoring, implement, geometry, classes]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-031: Implement Geometry Classes

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-031-thoughts.md](../../../scratch/TASK-031-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-031-logs.zip](./TASK-031-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce a dedicated geometry component (`src/pacframework/navigation/geometry.py`). Replace all previous ad-hoc `tuple[int, int]` or `tuple[float, float]` for points and lists of points for polygons (such as in walkboxes, hotspot polygons, and positions) with classes like `Point` and `Polygon`. These classes provide geometric methods such as `inside(polygon)`.

### 2. Functional & Technical Acceptance Criteria
- [x] Creation of geometry classes `Point` and `Polygon` in `geometry.py`.
- [x] Pydantic models (`SceneModel`, `HotspotModel`) use `Point` and `Polygon`.
- [x] `SceneManager`, character classes, and pathfinding operate with these geometry objects.
- [x] Ray-casting polygon inclusion check is implemented as a method on `Polygon` or `Point` and legacy helper functions are consolidated.
- [x] All tests are adapted and pass successfully.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Point Class:**
  - `x`: `int` (or `float` for smooth movements in player)
  - `y`: `int` (or `float`)
  - Supports serialization/deserialization for Pydantic.
- **Polygon Class:**
  - `vertices`: `list[Point]`
  - `inside(self, point: Point) -> bool`: Checks whether a point lies within the polygon.
- **Data Models:**
  - `walkbox` in `SceneModel` becomes `Polygon`.
  - `polygon` in `HotspotModel` becomes `Polygon`.
  - `walk_to` and `player_start` become `Point`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Geometry**
  - [NEW] [geometry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/geometry.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/pathfinding.py)
  - [MODIFY] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/character.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
[Developer/Agent notes]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Terminal output here
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip logs to `TASK-031-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
