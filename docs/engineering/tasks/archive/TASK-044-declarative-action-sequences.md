---
id: TASK-044
title: Declarative Action Sequences (Cutscenes)
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Introduce a declarative framework for Action Sequences (Cutscenes/Interactions) configured in scene JSON files. Instead of immediately evaluating a dialogue knot or moving the player avatar to a hotsp.
tags: [task, feature_implementation, declarative, action, sequences]
conversation_id: 8b2b6960-0a38-4c06-b697-16629cffd7bc
---

# TASK-044: Declarative Action Sequences (Cutscenes)

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: (None)
  - Bug Report: (None)
  - ADR (Architecture Decision Record): (None)
  - Active Guidelines: [narrative_integration_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/narrative_integration_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `8b2b6960-0a38-4c06-b697-16629cffd7bc`
  - **Design & Thought Log:** [TASK-044-thoughts.md](../../../scratch/TASK-044-thoughts.md)
  - **Execution Logs Archive:** [TASK-044-logs.zip](./TASK-044-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce a declarative framework for Action Sequences (Cutscenes/Interactions) configured in scene JSON files.
Instead of immediately evaluating a dialogue knot or moving the player avatar to a hotspot, the engine will run a list of sequence steps (e.g., pausing entities, facing entities in a specific direction, walking to a target location, initiating a dialog, restoring entity states, and resuming gameplay).
The primary target implementation is the "Talk" action with the patrolling "Old Man" in the street scene, but the architecture must support general sequences (such as using an item on an object, triggering machinery, picking up items, etc.).

### 2. Functional & Technical Acceptance Criteria
- [ ] Support declaring a top-level `"cutscenes"` dictionary in the scene JSON definitions.
- [ ] Support referencing cutscenes from hotspots using `"cutscene:<cutscene_id>"` as well as executing initial cutscenes on scene entry (`initial_cutscene`).
- [ ] Support the following sequential steps in the cutscene definition:
  - `pause_entity`: Pauses a moving entity's behavior (e.g. patrolling).
  - `resume_entity`: Resumes a moving entity's behavior.
  - `face_entity`: Forces an entity to look left or right.
  - `walk_to`: Orders an entity (including the player) to walk to a coordinate or relative offset and blocks the sequence until arrival.
  - `start_dialog`: Triggers a dialog box (directly or via Ink knot) and blocks the sequence until closed/advanced.
- [ ] During the execution of a sequence, block normal player input (exploration mode) to prevent the player from interrupting the sequence.
- [ ] In `room_street.json`, the `"talk"` action on the `old_man` hotspot must reference `"cutscene:talk_to_old_man"`, executing the sequence:
  1. Pauses the old man's movement.
  2. Turns the old man to the right.
  3. Moves the player to the right side of the old man (offset `[32, 0]` relative to old man) and faces them left.
  4. Triggers the conversation (Ink knot `npc_talk`).
  5. Once the dialog ends, moves the player back out of the old man's patrol path (e.g. to `[440, 50]`).
  6. Turns the old man back to his direction and resumes his patrol.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Scene JSON Schema Changes:**
  - Introduce a top-level `"cutscenes"` dictionary/list in the scene JSON file (e.g. `room_street.json`):
    ```json
    "cutscenes": {
      "talk_to_old_man": [
        { "action": "pause_entity", "entity_id": "old_man" },
        { "action": "face_entity", "entity_id": "old_man", "direction": "right" },
        { "action": "walk_to", "entity_id": "player", "target": "relative_entity", "target_entity_id": "old_man", "offset": [32, 0] },
        { "action": "face_entity", "entity_id": "player", "direction": "left" },
        { "action": "start_dialog", "dialog": "ink:npc_talk" },
        { "action": "walk_to", "entity_id": "player", "target": "absolute", "position": [440, 50] },
        { "action": "resume_entity", "entity_id": "old_man" }
      ],
      "intro_street": [ ... ]
    }
    ```
  - **Action Linking on Hotspots:** Hotspot actions can reference a cutscene using the prefix `cutscene:<id>` (e.g. `"talk": "cutscene:talk_to_old_man"`).
  - **Initial Cutscenes on Scene Entry:** `player.initial_action` or `scene.initial_cutscene` can reference a cutscene ID (e.g. `"initial_cutscene": "intro_street"`), allowing entrance/intro cutscenes to run automatically upon loading a scene.
- **Engine Logic Changes:**
  - Implement a dedicated `CutsceneRunner` or sequence interpreter in `pacframework`.
  - Maintain an internal state machine (Active Step Index, Blocked Input State, Step Wait Condition).
  - Update `on_update(delta_time)` to tick the active cutscene step by step.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Scene & Interaction**
  - [NEW] [cutscene_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/cutscene_runner.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Integration Tests**
  - [NEW] [test_cutscenes.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_cutscenes.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_cutscenes.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (e.g., no direct DB access from the Interface Layer).
- [x] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed! (61 passed)
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-044-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
