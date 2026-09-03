---
id: TASK-035
title: Implement Drawable Protocol
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Einführung eines `Drawable`-Protocols zur Abstraktion von Objekten, die gezeichnet werden können und eine z-order-relevante Bodenposition besitzen. Sowohl die Spielfigur (`PlayerCharacter`) als auch Z."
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
Einführung eines `Drawable`-Protocols zur Abstraktion von Objekten, die gezeichnet werden können und eine z-order-relevante Bodenposition besitzen. Sowohl die Spielfigur (`PlayerCharacter`) als auch Zeichnungsobjekte (`DrawingBaseModel`) sollen diesem Protocol folgen, indem sie `draw()` und `get_ground_pivot()` implementieren.

### 2. Functional & Technical Acceptance Criteria
- [ ] Definition des `Drawable`-Protocols in einem passenden Modul (z. B. `src/pacframework/navigation/geometry.py` oder direkt in `geometry.py`).
- [ ] `DrawingBaseModel` deklariert die Methode `draw(self) -> None`.
- [ ] `StaticImageDrawingModel` implementiert `draw(self) -> None`, um sein Bild via arcade innerhalb der `drawbox` zu zeichnen.
- [ ] `PlayerCharacter` implementiert die Methode `get_ground_pivot(self) -> int` (Y-Koordinate der Füße der Spielfigur).
- [ ] Unit-Tests verifizieren die Korrektheit des `Drawable`-Bezugs.
- [ ] Keine automatischen Commits durch den Agenten.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Drawable Protocol**:
  ```python
  from typing import Protocol

  class Drawable(Protocol):
      def draw(self) -> None: ...
      def get_ground_pivot(self) -> int: ...
  ```
- **PlayerCharacter**:
  - `get_ground_pivot(self) -> int`: Gibt `int(self.y)` zurück (die Füße repräsentieren den Bodenkontakt).
- **StaticImageDrawingModel**:
  - Hält geladene Texturen oder lädt diese bei Bedarf und rendert sie mittels `arcade.draw_texture_rect` über das Koordinaten-Rechteck der `drawbox`.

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
