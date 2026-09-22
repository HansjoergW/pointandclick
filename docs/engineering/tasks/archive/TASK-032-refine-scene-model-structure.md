---
id: TASK-032
title: Refine Scene Model Structure
type: task
status: completed
task_type: REFACTORING
description: Refine Pydantic scene models (`SceneModel`) by decomposing into two sub-models `PlayerSceneModel` (player node) and `SceneryModel` (scenery node).
tags: [task, refactoring, refine, scene, model, structure]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-032: Refine Scene Model Structure

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-032-thoughts.md](../../../scratch/TASK-032-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-032-logs.zip](./TASK-032-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refine Pydantic scene models (`SceneModel`). Decompose the model into two new sub-models:
1. `PlayerSceneModel` (under `player` node): Encapsulates `start_point` (formerly `player_start`), `walkbox` (formerly at scene root), and a new field `initial_action` (default player action on scene load).
2. `SceneryModel` (under `scenery` node): Encapsulates `background_image` and `foreground_image` and prepares an empty list field `drawing` for future z-order sorting and animations.

### 2. Functional & Technical Acceptance Criteria
- [x] Adapt JSON schema `data/schemas/scene.schema.json` to new format.
- [x] Migrate all scene JSON files (`room_street.json`, `room_alley.json`, `room_inside.json`) to new structure.
- [x] Update Pydantic models (`models.py`).
- [x] Adapt `SceneManager`, `SceneSection`, `GameplayView` and all relevant paths/tests to access nested attributes (e.g. `scene.player.walkbox` instead of `scene.walkbox`).
- [x] All tests pass (including JSON schema validation of scenes).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **PlayerSceneModel**:
  - `start_point`: `Point | None`
  - `walkbox`: `Polygon`
  - `initial_action`: `str | None` (default value e.g. `"wait"`)
- **SceneryModel**:
  - `background_image`: `str`
  - `foreground_image`: `str | None`
  - `drawing`: `list[Any]` (optional / default `[]`)
- **SceneModel**:
  - `id`: `str`
  - `bgm`: `str | None`
  - `player`: `PlayerSceneModel`
  - `scenery`: `SceneryModel`
  - `hotspots`: `list[HotspotModel]`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene Models**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
- [ ] **Component: Data & Schema**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_alley.json)
  - [MODIFY] [room_inside.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_inside.json)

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
- [ ] Test coverage meets requirements.

### 3. Test & Verification Output
```bash
# Terminal output
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip logs to `TASK-032-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
