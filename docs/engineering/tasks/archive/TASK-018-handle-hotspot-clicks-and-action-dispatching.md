---
id: TASK-018
title: Handle Hotspot Clicks & Action Dispatching
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement hotspot interaction and action dispatching logic in `GameplayView` and `SceneSection`. When a player clicks a hotspot, the character moves to the hotspot's `walk_to` position. Upon arrival,."
tags: [task, feature_implementation, handle, hotspot, clicks, action]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-018: Handle Hotspot Clicks & Action Dispatching

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md) (ARC-GAM-003)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-018-logs.zip](./TASK-018-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement hotspot interaction and action dispatching logic in `GameplayView` and `SceneSection`. When a player clicks a hotspot, the character moves to the hotspot's `walk_to` position. Upon arrival, the associated action (evaluating an Ink narrative knot via `InkRunner`, displaying dialogue overlay via `DialogUI`, adding items to `Inventory`, or triggering a scene transition) is executed. Update `module_dependencies.md` upon completion.

### 2. Functional & Technical Acceptance Criteria
- [x] `PlayerCharacter` supports an `on_arrival: Callable[[], None] | None` callback executed when reaching the target destination.
- [x] Clicking a hotspot in `SceneSection` retrieves its `walk_to` coordinates and action payload.
- [x] Character walks to `walk_to` (clamped inside walkbox if needed) before executing the action.
- [x] Action dispatcher supports:
  - Narrative knot execution (`InkRunner.evaluate_knot(knot)` -> displays dialogue overlay via `DialogUI`).
  - Item reward events (`give_item: item_id` -> adds item to `Inventory`).
  - Scene transition events (`change_scene: scene_id` -> loads new scene via `SceneManager`).
- [x] Clicking "Alter Mann" walks player to him and triggers `npc_talk` Ink knot dialogue.
- [x] `module_dependencies.md` is updated to reflect event flow between Hotspots, InkRunner, and UI.
- [x] Headless unit tests verify hotspot click detection, walk_to movement queueing, and action evaluation.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (uses existing scene JSON structure and Ink story knots).
- **Interface & API Changes:**
  - `PlayerCharacter`: add `on_arrival: Callable[[], None] | None` property/attribute.
  - `SceneSection`: add `on_hotspot_action: Callable[[dict[str, Any]], None] | None` callback or dispatch method.
  - `GameplayView`: connect `InkRunner`, `SceneManager`, `Inventory`, and `DialogUI` in `handle_hotspot_action(hotspot)`.
- **Design Decisions & Patterns:**
  - Event-driven callback mechanism: `PlayerCharacter.set_destination(..., on_arrival=...)`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (including ARC-GAM-003).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Navigation, Scene, & Game Views**
  - [MODIFY] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/character.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Added `on_arrival` callback mechanism to `PlayerCharacter` in `src/pacframework/navigation/character.py`.
- Integrated `walk_to` movement queueing and `on_hotspot_action` dispatching in `SceneSection`.
- Implemented `handle_hotspot_action` in `GameplayView` evaluating Ink knots via `InkRunner`, displaying dialogue via `DialogUI`, and dispatching events.
- Updated sequence diagram in `module_dependencies.md`.
- Added `TestHotspotActions` unit test suite in `tests/functional/unit/test_gameplay.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [x] **Compliance & Static Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Ruff lint, Ruff format, Pyright, Pytest pass with 100% success rate.

### 3. Test & Verification Output
```text
====================== 39 passed in 2.69s ======================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-018-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-018-handle-hotspot-clicks-and-action-dispatching.md`.
