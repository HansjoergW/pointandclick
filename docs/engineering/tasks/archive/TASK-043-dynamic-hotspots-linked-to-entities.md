---
id: TASK-043
title: Dynamic Hotspots Linked to Entities via IDs
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement dynamic hotspots that can be linked to core entities (such as player or NPC characters, or interactive scene objects) using a `target_entity_id`. When a hotspot is linked, its interaction po."
tags: [task, feature_implementation, dynamic, hotspots, linked, entities]
conversation_id: 18095052-03db-44c7-8bd3-6e7e1fb27a34
---

# TASK-043: Dynamic Hotspots Linked to Entities via IDs

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `18095052-03db-44c7-8bd3-6e7e1fb27a34`
  - **Design & Thought Log:** [TASK-043-thoughts.md](../../../scratch/TASK-043-thoughts.md)
  - **Execution Logs Archive:** [TASK-043-logs.zip](./TASK-043-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement dynamic hotspots that can be linked to core entities (such as player or NPC characters, or interactive scene objects) using a `target_entity_id`. When a hotspot is linked, its interaction polygon and walk-to target coordinates are calculated dynamically as relative offsets to the target entity's current position, allowing the hotspot to automatically move with the entity.

### 2. Functional & Technical Acceptance Criteria
- [x] Extend the scene JSON schema to support an optional unique `id` for drawings/scenery objects.
- [x] Extend the hotspot JSON schema to support an optional string field `target_entity_id`.
- [x] If `target_entity_id` is defined on a hotspot, the engine resolves the target entity (e.g. from the SceneManager's active scenery characters or player) at runtime.
- [x] When checking if a point is inside a hotspot, or when obtaining the `walk_to` destination, the hotspot's polygon coordinates and `walk_to` coordinates are offset by the target entity's current `(x, y)` position.
- [x] Add integration/functional tests verifying that a hotspot linked to a moving NPC correctly changes its interaction zone and walk-to coordinates as the NPC patrols.
- [x] Ensure all existing tests pass and schemas remain valid.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **JSON Schema Changes:**
  - Update `data/schemas/scene.schema.json` to allow `id` string properties on drawings.
  - Update `data/schemas/scene.schema.json` to allow `target_entity_id` string properties on hotspots.
- **Model Modifications:**
  - Update Pydantic models in `src/pacframework/core/json/models.py` to include `id` and `target_entity_id`.
- **Runtime Resolution:**
  - Modify `SceneManager` to index/locate active scene entities (including the player and scenery characters) by their `id`.
  - In `SceneManager.get_hotspot_at(x, y)` and hotspot click handlers: if a hotspot has `target_entity_id`, locate the entity and offset the check coordinate or the hotspot polygon by `(-entity.x, -entity.y)`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Functional Tests**
  - [x] [test_dynamic_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_dynamic_hotspots.py)
  - [x] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Successfully implemented coordinate offset transformations in SceneManager.
- Eagerly initialized characters in SceneSection to ensure registration is available at setup.
- Updated gameplay views and tests to dynamically resolve clicking paths.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] JSON files validate against modified schema.
- [x] Layer boundaries are respected.

### 3. Test & Verification Output
```bash
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-043-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
