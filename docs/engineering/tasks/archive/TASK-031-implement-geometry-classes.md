---
id: TASK-031
title: Implement Geometry Classes
type: task
status: completed
task_type: REFACTORING
description: "Einführung einer dedizierten Geometrie-Komponente (`src/pacframework/navigation/geometry.py`). Ersetzung aller bisherigen Ad-hoc `tuple[int, int]` oder `tuple[float, float]` für Punkte und Listen von."
tags: [task, refactoring, implement, geometry, classes]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-031: Implement Geometry Classes

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-031-thoughts.md](../../../scratch/TASK-031-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-031-logs.zip](./TASK-031-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Einführung einer dedizierten Geometrie-Komponente (`src/pacframework/navigation/geometry.py`). Ersetzung aller bisherigen Ad-hoc `tuple[int, int]` oder `tuple[float, float]` für Punkte und Listen von Punkten für Polygone (wie z. B. in Walkboxen, Hotspot-Polygonen und Positionen) durch Klassen wie `Point` und `Polygon`. Diese Klassen erhalten nützliche geometrische Methoden wie `inside(polygon)`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Erstellung der Geometrie-Klassen `Point` und `Polygon` in `geometry.py`.
- [ ] Pydantic-Modelle (`SceneModel`, `HotspotModel`) nutzen `Point` und `Polygon`.
- [ ] Der SceneManager, die Character-Klassen und das Pathfinding arbeiten mit diesen Geometrie-Objekten.
- [ ] Die Ray-Casting Polygon-Inklusionsprüfung wird als Methode auf `Polygon` bzw. `Point` implementiert und die alten Helper-Funktionen werden konsolidiert.
- [ ] Alle Tests werden angepasst und laufen erfolgreich durch.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Point Klasse:**
  - `x`: `int` (oder `float` für flüssige Bewegungen im Player)
  - `y`: `int` (oder `float`)
  - Unterstützt Serialisierung/Deserialisierung für Pydantic.
- **Polygon Klasse:**
  - `vertices`: `list[Point]`
  - `inside(self, point: Point) -> bool`: Prüft, ob ein Punkt im Polygon liegt.
- **Datenmodelle:**
  - `walkbox` in `SceneModel` wird zu `Polygon`.
  - `polygon` in `HotspotModel` wird zu `Polygon`.
  - `walk_to` und `player_start` werden zu `Point`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Geometry**
  - [NEW] [geometry.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/geometry.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/pathfinding.py)
  - [MODIFY] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/character.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)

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
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Terminal output here
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip logs to `TASK-031-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
