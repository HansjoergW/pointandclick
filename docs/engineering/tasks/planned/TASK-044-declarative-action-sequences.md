# TASK-044: Declarative Action Sequences (Cutscenes)

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [Link to doc/product/requirements/...] (None yet)
  - Bug Report: (None)
  - ADR (Architecture Decision Record): (None yet)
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
- [ ] Support declaring an action sequence under a hotspot action in the scene JSON.
- [ ] Support the following sequential steps in the sequence definition:
  - `pause_entity`: Pauses a moving entity's behavior (e.g. patrolling).
  - `resume_entity`: Resumes a moving entity's behavior.
  - `face_entity`: Forces an entity to look left or right.
  - `walk_to`: Orders an entity (including the player) to walk to a coordinate or relative offset and blocks the sequence until arrival.
  - `start_dialog`: Triggers a dialog box (directly or via Ink knot) and blocks the sequence until closed/advanced.
- [ ] During the execution of a sequence, block normal player input (exploration mode) to prevent the player from interrupting the sequence.
- [ ] In `room_street.json`, the `talk` action on the `old_man` hotspot must trigger a sequence that:
  1. Pauses the old man's movement.
  2. Turns the old man to the right.
  3. Moves the player to the right side of the old man (e.g. offset `[32, 0]` relative to old man) and faces them left.
  4. Triggers the conversation (Ink knot `npc_talk`).
  5. Once the dialog ends, moves the player back out of the old man's patrol path (e.g. to `[440, 50]`).
  6. Turns the old man back to his direction and resumes his patrol.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Scene Schema Changes:**
  - Define a syntax for sequences in scene JSONs. Instead of just a string action mapping (e.g., `"talk": "ink:npc_talk"`), allow an array of steps or a special action key structure.
  - Let's support an action format: `"talk": { "sequence": [ { "step": "pause_entity", "entity_id": "old_man" }, ... ] }`.
- **Engine Logic Changes:**
  - Implement a `SequenceManager` or add sequence-running capabilities to `GameplayView` / `SceneSection` / `SceneManager`.
  - Maintain a sequence execution pointer/state (current step, waiting status, blocked input state).
  - Update `on_update(delta_time)` to advance the sequence steps if active.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene & Interaction**
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [models.py / loader.py] (Update pydantic model definitions to accept sequence structures)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Integration Tests**
  - [NEW] [test_cutscenes.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_cutscenes.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/test_cutscenes.py`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (e.g., no direct DB access from the Interface Layer).
- [ ] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-044-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
