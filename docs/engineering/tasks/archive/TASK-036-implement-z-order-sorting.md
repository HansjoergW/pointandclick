---
id: TASK-036
title: Implement Z-Order Sorting in SceneSection
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Erweiterung der `SceneSection`, um die in den Szenen-Definitionen deklarierten Scenery-Zeichnungen (`drawings`) zu laden und zusammen mit der Spielfigur (`player`) anhand ihrer Z-Order-Tiefe (`get_gro."
tags: [task, feature_implementation, implement, z, order, sorting]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-036: Implement Z-Order Sorting in SceneSection

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-036-thoughts.md](../../../scratch/TASK-036-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-036-logs.zip](./TASK-036-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Erweiterung der `SceneSection`, um die in den Szenen-Definitionen deklarierten Scenery-Zeichnungen (`drawings`) zu laden und zusammen mit der Spielfigur (`player`) anhand ihrer Z-Order-Tiefe (`get_ground_pivot()`) sortiert darzustellen.

### 2. Functional & Technical Acceptance Criteria
- [ ] Übergabe/Erfassung der `drawings` (aus `current_scene.scenery.drawing`) in `SceneSection`.
- [ ] In der `on_draw`-Methode der `SceneSection` werden `player` (falls vorhanden) und `drawings` in einer einzigen Liste zusammengefasst.
- [ ] Sortierung dieser Liste nach `get_ground_pivot()` absteigend (höchster Y-Wert zuerst, damit weiter entfernte Objekte zuerst gezeichnet und vom Vordergrund überdeckt werden).
- [ ] Rufen der `draw()` Methode auf allen Elementen in der sortierten Liste.
- [ ] Unit-Tests zur Prüfung der Z-Order-Sortierreihenfolge.
- [ ] Keine automatischen Commits.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Sortierlogik**:
  - `drawables: list[Drawable] = []`
  - Falls `player` vorhanden: Füge `player` hinzu.
  - Falls eine Szene aktiv ist: Füge alle `scene.scenery.drawing` Objekte hinzu.
  - Sortiere: `drawables.sort(key=lambda d: d.get_ground_pivot(), reverse=True)`
  - Zeichne jedes Objekt der Reihe nach.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene Section**
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)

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
- [ ] Zip logs to `TASK-036-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
