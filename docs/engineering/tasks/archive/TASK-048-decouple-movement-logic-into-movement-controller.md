---
id: TASK-048
title: Decouple Movement Logic into Movement Controller
type: task
status: completed
task_type: REFACTORING
description: "Decouple the movement logic (kinetics, target-chasing, path-patrolling) from the visual representation of moving entities (Player, NPC scenery characters). By defining a generic `MovementController` i."
tags: [task, refactoring, decouple, movement, logic, into]
conversation_id: aa293e05-a675-4e7b-87cb-df20e8600c21
---

# TASK-048: Decouple Movement Logic into Movement Controller

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/](../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `aa293e05-a675-4e7b-87cb-df20e8600c21`
  - **Design & Thought Log:** [TASK-048-thoughts.md](../../../scratch/TASK-048-thoughts.md)
  - **Execution Logs Archive:** [TASK-048-logs.zip](./TASK-048-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple the movement logic (kinetics, target-chasing, path-patrolling) from the visual representation of moving entities (Player, NPC scenery characters). By defining a generic `MovementController` interface, we allow characters to dynamically switch their movement behavior (e.g., swapping to a mouse/click-based pathfinding controller, a patrol controller, or custom cutscene movement controllers) without changing the core entity or rendering code.

### 2. Functional & Technical Acceptance Criteria
- [ ] A generic `MovementController` abstraction is created.
- [ ] The `SceneryCharacter` uses a `PatrolMovementController` to execute its path patrolling logic.
- [ ] The `PlayerCharacter` uses a `DestinationMovementController` (or similar) to handle clicking on walkable areas or hotspots.
- [ ] The cutscene system or manual controls can temporarily replace an entity's movement controller (e.g. to pause movement or force walking to a specific target).
- [ ] Existing scene configurations (like `room_street.json`'s old man patrolling) continue to function exactly as before, mapped onto the new controller structures.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Interface & API Changes:**
  - Create a new module `src/pacframework/core/navigation/movement_controller.py` defining the `MovementController` interface.
  - Expose concrete implementations: `PatrolMovementController`, `DestinationMovementController`, and `StaticMovementController`.
  - Refactor `MovingEntity`, `PlayerCharacter`, and `SceneryCharacter` to hold and delegate to a `movement_controller: MovementController`.
- **JSON Compatibility:**
  - Map the scene config's `"patrol"` block onto the `PatrolMovementController` when building scenery characters.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Navigation**
  - [NEW] [movement_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/movement_controller.py)
- [x] **Component: Entities**
  - [MODIFY] [entities.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/entities.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_movement_controllers.py](file:///c:/ieu/projects/pointAndClick/tests/functional/test_movement_controllers.py)

### 3. Execution Log / Notes
Successfully decoupled movement logic from player/scenery entities into Static, Destination, and Patrol movement controllers. Kept entity attribute backward compatibility by introducing properties.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Functional Tests:** `poetry run pytest tests/`
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements.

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
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-048-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
