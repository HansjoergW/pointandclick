---
id: TASK-030
title: Implement Scene Pydantic Models
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: The previous scene JSON structure was read via untyped dicts. The goal is to type and model this structure using Pydantic classes to increase robustness and enable type safety.
tags: [task, feature_implementation, implement, scene, pydantic, models]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-030: Implement Scene Pydantic Models

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [Link to docs/product/requirements/...] (Optional)
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md) (Implicitly linked)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-030-thoughts.md](../../../scratch/TASK-030-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-030-logs.zip](./TASK-030-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
The previous scene JSON structure was read via untyped dicts. The goal is to type and model this structure cleanly using Pydantic classes. This improves robustness during data access (e.g. hotspots, polygons, walkboxes) and enables IDE autocompletion and type safety.

### 2. Functional & Technical Acceptance Criteria
- [x] All scene data (scene, hotspots) are instantiated as Pydantic models after loading.
- [x] The `SceneManager` class utilizes these classes internally and exposes them with proper typing.
- [x] The `SceneManager` instantiates the models, and the engine accesses attributes in a typed manner without dict lookups.
- [x] All existing tests continue to pass without functional regressions.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic Models:**
  - `HotspotModel`: Contains `id` (str), `polygon` (list[tuple[float, float]]), `name` (Optional[str]), `walk_to` (Optional[tuple[float, float]]) and `actions` (dict[str, str]).
  - `SceneModel`: Contains `id` (str), `background_image` (str), `foreground_image` (Optional[str]), `bgm` (Optional[str]), `walkbox` (list[tuple[float, float]]), `hotspots` (list[HotspotModel]), and `player_start` (Optional[tuple[float, float]]).
- **Integration into SceneManager:**
  - `SceneManager.load_scene(scene_id)` returns an instance of `SceneModel` instead of `dict`.
  - Internal methods such as `is_walkable`, `get_hotspot_at`, `draw_debug` etc. access attributes (`scene.walkbox`, `hotspot.polygon`, etc.) instead of keys (`scene["walkbox"]`).
- **Dependencies:** Pydantic is already installed via `poetry`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Scene Definition Models**
  - [NEW] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
[Developer/Agent notes]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
53 passed, 116 warnings in 21.48s

========================================================================
  Point & Click Adventure — QA Check
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip logs to `TASK-030-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
