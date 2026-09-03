---
id: TASK-033
title: Implement Scenery Drawings & BoundingBox
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Einführung der Geometrie-Klasse `BoundingBox` sowie polymorpher `Drawing`-Modelle (mit dem ersten Typ `StaticImageDrawingModel`). Diese Objekte werden unter dem Node `scenery.drawing` in den Szenen-De."
tags: [task, feature_implementation, implement, scenery, drawings]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-033: Implement Scenery Drawings & BoundingBox

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-033-thoughts.md](../../../scratch/TASK-033-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-033-logs.zip](./TASK-033-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Einführung der Geometrie-Klasse `BoundingBox` sowie polymorpher `Drawing`-Modelle (mit dem ersten Typ `StaticImageDrawingModel`). Diese Objekte werden unter dem Node `scenery.drawing` in den Szenen-Definitionen eingebunden. 

### 2. Functional & Technical Acceptance Criteria
- [ ] Erstellung der Geometrieklasse `BoundingBox` (mit `bottom_left: Point` und `top_right: Point`) in `geometry.py`.
- [ ] Implementierung der Pydantic-Modelle für polymorphe Zeichnungen (`DrawingModel` als Union, `StaticImageDrawingModel` mit `type = "static_img_object"`).
- [ ] Aktualisierung des JSON-Schemas `scene.schema.json` zur Abdeckung der `static_img_object`-Daten.
- [ ] Die Szenen-JSONs validieren fehlerfrei gegen das geänderte Schema.
- [ ] Alle Tests (QA-Gate) laufen erfolgreich durch.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **BoundingBox**:
  - `bottom_left: Point`
  - `top_right: Point`
  - Pydantic Core Schema parst Listen von zwei Punkten `[[x1, y1], [x2, y2]]` automatisch.
- **Drawing Models** (polymorph über Union/Discriminator):
  - Basisklasse: `DrawingBaseModel` (mit `type: str`, `ground_offset: int = 0`)
  - Subklasse: `StaticImageDrawingModel` (mit `type: Literal["static_img_object"]`, `image: str`, `drawbox: BoundingBox`)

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
- [ ] **Component: Data & Schema**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)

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
- [ ] Zip logs to `TASK-033-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
