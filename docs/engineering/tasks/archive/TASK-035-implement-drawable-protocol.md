---
id: TASK-035
title: Implement Drawable Protocol
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Introduce a `Drawable` protocol to abstract objects that can be rendered and possess a z-order-relevant ground pivot position.
tags: [task, feature_implementation, implement, drawable, protocol]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-035: Implement Drawable Protocol

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-035-thoughts.md](../../../scratch/TASK-035-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-035-logs.zip](./TASK-035-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce a `Drawable` protocol to abstract renderable objects that possess a z-order-relevant ground position. Both player characters (`PlayerCharacter`) and scenery drawing objects (`DrawingBaseModel`) conform to this protocol by implementing `draw()` and `get_ground_pivot()`.

### 2. Functional & Technical Acceptance Criteria
- [x] Define `Drawable` protocol in an appropriate module (e.g. `src/pacframework/navigation/geometry.py` or dedicated drawables module).
- [x] `DrawingBaseModel` declares method `draw(self) -> None`.
- [x] `StaticImageDrawingModel` implements `draw(self) -> None` to render its image via arcade inside its `drawbox`.
- [x] `PlayerCharacter` implements `get_ground_pivot(self) -> int` (Y-coordinate of the character's feet).
- [x] Unit tests verify correct behavior conforming to `Drawable`.
- [x] No automatic git commits by the agent.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Drawable Protocol**:
  ```python
  from typing import Protocol

  class Drawable(Protocol):
      def draw(self) -> None: ...
      def get_ground_pivot(self) -> int: ...
  ```
- **PlayerCharacter**:
  - `get_ground_pivot(self) -> int`: Returns `int(self.y)` (feet represent ground contact point).
- **StaticImageDrawingModel**:
  - Holds loaded textures or loads on demand, rendering via `arcade.draw_texture_rect` across `drawbox` coordinate rectangle.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Geometry**
  - [MODIFY] [geometry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/geometry.py)
- [ ] **Component: Scene Models**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
- [ ] **Component: Navigation (Character)**
  - [MODIFY] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/character.py)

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
- [ ] Zip logs to `TASK-035-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
