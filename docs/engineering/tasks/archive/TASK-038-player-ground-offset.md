---
id: TASK-038
title: Define and apply Player Ground Offset
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Hinzufügen eines einstellbaren Boden-Offsets (Standardwert `-10.0`) für die Spielfigur, damit ihre Tiefe (Sortierung) bei Z-Order genau mit der gezeichneten Textur-Unterkante übereinstimmt."
tags: [task, feature_implementation, player, ground, offset]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-038: Define and apply Player Ground Offset

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-038-thoughts.md](../../../scratch/TASK-038-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-038-logs.zip](./TASK-038-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Hinzufügen eines einstellbaren Boden-Offsets (Standardwert `-10.0`) für die Spielfigur, damit ihre Tiefe (Sortierung) bei Z-Order genau mit der gezeichneten Textur-Unterkante übereinstimmt. 

### 2. Functional & Technical Acceptance Criteria
- [ ] Konstruktor-Parameter `ground_offset: float = -10.0` in `PlayerCharacter.__init__`.
- [ ] Nutzung dieser Konstante anstelle des hartcodierten `-10.0` in der `draw()` Methode des `PlayerCharacter`.
- [ ] Berücksichtigung von `ground_offset` in `get_ground_pivot(self) -> int` des `PlayerCharacter` (`int(self.y + self.ground_offset)`).
- [ ] Anpassung/Ergänzung der Unittests.
- [ ] Keine automatischen Commits.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **PlayerCharacter**:
  - `ground_offset: float = -10.0`
  - `get_ground_pivot(self) -> int`: Gibt `int(self.y + self.ground_offset)` zurück.
  - `draw()`: Nutzt `self.y + self.ground_offset` statt `self.y - 10.0`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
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
- [ ] Zip logs to `TASK-038-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
