---
id: TASK-030
title: Implement Scene Pydantic Models
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Die bisherige Scene-JSON-Struktur wird über untypisierte Dicts eingelesen. Ziel ist es, diese Struktur über Pydantic-Klassen sauber zu typisieren und abzubilden. Dadurch wird die Robustheit bei Datenz.
tags: [task, feature_implementation, implement, scene, pydantic, models]
conversation_id: a2531bf0-c986-4a37-bba9-2b65b77767b2
---

# TASK-030: Implement Scene Pydantic Models

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [Link to docs/product/requirements/...] (Optional)
  - Active Guidelines: [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md) (Implicitly linked)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2531bf0-c986-4a37-bba9-2b65b77767b2`
  - **Design & Thought Log:** [TASK-030-thoughts.md](../../../scratch/TASK-030-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-030-logs.zip](./TASK-030-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Die bisherige Scene-JSON-Struktur wird über untypisierte Dicts eingelesen. Ziel ist es, diese Struktur über Pydantic-Klassen sauber zu typisieren und abzubilden. Dadurch wird die Robustheit bei Datenzugriffen (z. B. auf Hotspots, Polygone, Walkboxen) erhöht und IDE-Autovervollständigung sowie Typsicherheit ermöglicht.

### 2. Functional & Technical Acceptance Criteria
- [ ] Alle Szenendaten (Scene, Hotspots) werden nach dem Laden als Pydantic-Modelle instanziiert.
- [ ] Die `SceneManager`-Klasse verwendet diese Klassen intern und stellt sie nach außen typisiert bereit.
- [ ] Der SceneManager instanziiert die Modelle, und die Engine greift ohne Strings/Dicts typisiert auf Attribute zu.
- [ ] Alle bestehenden Tests laufen weiterhin ohne funktionale Einschränkungen durch.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pydantic-Modelle:**
  - `HotspotModel`: Enthält `id` (str), `polygon` (list[tuple[float, float]]), `name` (Optional[str]), `walk_to` (Optional[tuple[float, float]]) und `actions` (dict[str, str]).
  - `SceneModel`: Enthält `id` (str), `background_image` (str), `foreground_image` (Optional[str]), `bgm` (Optional[str]), `walkbox` (list[tuple[float, float]]), `hotspots` (list[HotspotModel]), und `player_start` (Optional[tuple[float, float]]).
- **Integration in den SceneManager:**
  - `SceneManager.load_scene(scene_id)` gibt statt `dict` nun eine Instanz von `SceneModel` zurück.
  - Interne Methoden wie `is_walkable`, `get_hotspot_at`, `draw_debug` etc. greifen auf Attribute (`scene.walkbox`, `hotspot.polygon`, etc.) statt Keys (`scene["walkbox"]`) zu.
- **Abhängigkeiten:** Pydantic ist bereits über `poetry` installiert (oder muss ggf. validiert werden).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Scene Definition Models**
  - [NEW] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
[Developer/Agent notes]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
53 passed, 116 warnings in 21.48s

========================================================================
  Point & Click Adventure — QA Check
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
- [ ] Zip logs to `TASK-030-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task file and logs.
