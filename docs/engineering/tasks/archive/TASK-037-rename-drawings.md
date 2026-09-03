---
id: TASK-037
title: Rename Scenery drawing to drawings
type: task
status: completed
task_type: REFACTORING
description: "Refactoring der Szenen-Definitionen zur Verwendung des Plurals `drawings` statt des irreführenden Singulars `drawing` im JSON-Schema, den Pydantic-Modellen, der Z-Order-Rendering-Logik und in den JSON."
tags: [task, refactoring, rename, drawings]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-037: Rename Scenery drawing to drawings

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-037-thoughts.md](../../../scratch/TASK-037-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-037-logs.zip](./TASK-037-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactoring der Szenen-Definitionen zur Verwendung des Plurals `drawings` statt des irreführenden Singulars `drawing` im JSON-Schema, den Pydantic-Modellen, der Z-Order-Rendering-Logik und in den JSON-Dateien selbst.

### 2. Functional & Technical Acceptance Criteria
- [ ] Umbenennung von `drawing` in `drawings` in Pydantic-Modell `SceneryModel`.
- [ ] Aktualisierung von `scene.schema.json` zur Verwendung von `drawings`.
- [ ] Migration der Szenen-JSONs (`room_street.json`, `room_alley.json`).
- [ ] Aktualisierung des Zugriffs in `SceneSection` (`current_scene.scenery.drawings`).
- [ ] Aktualisierung aller Unittests.
- [ ] Keine automatischen Commits.

### 3. Architecture & Design Specification (The "Design-Freeze")
- Alle Vorkommen der Listen-Eigenschaft unterhalb von `scenery` werden einheitlich von `drawing` zu `drawings` geändert.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene Models**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
- [ ] **Component: Scene Section**
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
- [ ] **Component: Data & Schema**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_alley.json)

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
- [ ] Zip logs to `TASK-037-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
