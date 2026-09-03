---
id: TASK-034
title: Refactor Drawing Ground Pivot
type: task
status: completed
task_type: REFACTORING
description: "Entfernung des Feldes `ground_offset` aus der Basisklasse `DrawingBaseModel` (wo es semantisch nicht hingehört). Stattdessen wird eine abstrakte Methode `get_ground_pivot(self) -> int` auf `DrawingBas."
tags: [task, refactoring, refactor, drawing, ground, pivot]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-034: Refactor Drawing Ground Pivot

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-034-thoughts.md](../../../scratch/TASK-034-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-034-logs.zip](./TASK-034-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Entfernung des Feldes `ground_offset` aus der Basisklasse `DrawingBaseModel` (wo es semantisch nicht hingehört). Stattdessen wird eine abstrakte Methode `get_ground_pivot(self) -> int` auf `DrawingBaseModel` deklariert. `StaticImageDrawingModel` implementiert diese Methode und berechnet das Y-Boden-Zentrum des Objekts unter Berücksichtigung von `drawbox.bottom_left.y` und dem dort definierten (und behaltenen) `ground_offset`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Abstrakte Methode `get_ground_pivot(self) -> int` in `DrawingBaseModel` hinzufügen.
- [ ] `ground_offset` aus `DrawingBaseModel` entfernen und in `StaticImageDrawingModel` verschieben.
- [ ] Implementierung der Y-Koordinaten-Rückgabe (`drawbox.bottom_left.y + ground_offset`) in `StaticImageDrawingModel`.
- [ ] Unit-Test in `test_gameplay.py` hinzufügen/anpassen, um `get_ground_pivot()` zu verifizieren.
- [ ] Alle QA-Tests und Linters sind erfolgreich.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **DrawingBaseModel**:
  - `draw_type: str` (mit type alias)
  - `get_ground_pivot(self) -> int`: `raise NotImplementedError`
- **StaticImageDrawingModel**:
  - `image: str`
  - `drawbox: BoundingBox`
  - `ground_offset: int = 0` (für Feinjustierung der Fußposition des Objekts)
  - `get_ground_pivot(self) -> int`: Gibt `self.drawbox.bottom_left.y + self.ground_offset` zurück.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene Models**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)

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
- [ ] Zip logs to `TASK-034-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
