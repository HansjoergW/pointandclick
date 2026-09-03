---
id: TASK-039
title: Refactor Scene Models and Rendering Responsibilities
type: task
status: completed
task_type: REFACTORING
description: "Entkopplung von Datenladung, Gameplay-Zuständen und Rendering im Framework. - Einführung eines zustandslosen `SceneLoader` in `pacframework.json.loader` zum Parsen und Validieren von JSON-Szenen. - `S."
tags: [task, refactoring, refactor, scene, models]
conversation_id: 0187c8d9-05e9-4160-a825-9ddef56ce2b0
---

# TASK-039: Refactor Scene Models and Rendering Responsibilities

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Active Guidelines: [COD-PYT-001](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0187c8d9-05e9-4160-a825-9ddef56ce2b0`
  - **Design & Thought Log:** [TASK-039-thoughts.md](../../../scratch/TASK-039-thoughts.md)
  - **Execution Logs Archive:** [TASK-039-logs.zip](./TASK-039-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Entkopplung von Datenladung, Gameplay-Zuständen und Rendering im Framework.
- Einführung eines zustandslosen `SceneLoader` in `pacframework.json.loader` zum Parsen und Validieren von JSON-Szenen.
- `SceneManager` behält das Gameplay-Zustandsmanagement (aktive Szene, Kollisionsabfragen `is_walkable`, `get_hotspot_at`).
- `debug_mode` (zuvor im `SceneManager`) wird in die Visualisierungs-Schicht (`SceneSection`) verschoben, da es rein die Debug-Darstellung steuert.
- Caching von `StaticImageSceneryRenderer` und Texturen in `SceneSection` zur Vermeidung von Frame-in-Frame-Ladevorgängen.

### 2. Functional & Technical Acceptance Criteria
- [x] `SceneManager` besitzt keine `draw_background()`, `draw_foreground()`, oder `draw_debug()` Methoden mehr.
- [x] `SceneManager` delegiert das JSON-Laden an einen zustandslosen `SceneLoader` im `json`-Package.
- [x] `SceneManager` besitzt kein `debug_mode` Flag mehr. Dieses Flag wird durch `SceneSection` verwaltet.
- [x] `SceneSection` instanziiert die `StaticImageSceneryRenderer` und lädt Texturen nur bei Szenenwechsel (Caching).
- [x] Alle bestehenden Tests verifizieren das korrekte Verhalten.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Vorgeschlagenes Ziel-Klassendiagramm (Erweitert)
```mermaid
    class SceneModel {
        +id: str
        +player: PlayerSceneModel
        +scenery: SceneryModel
        +hotspots: List~HotspotModel~
    }
    class Drawable {
        <<interface>>
        +get_ground_pivot() int
        +draw() void
    }
    class StaticImageSceneryRenderer {
        -model: StaticImageDrawingModel
        -texture: arcade.Texture
        +get_ground_pivot() int
        +draw() void
    }
    class SceneManager {
        +current_scene: SceneModel
        +load_scene(scene_id)
    }
    class SceneSection {
        +scene_manager: SceneManager
        +background_texture: arcade.Texture
        +foreground_texture: arcade.Texture
        +scenery_renderers: List~Drawable~
        +on_draw()
        +update_scene_assets()
    }

    SceneModel *-- SceneryModel
    StaticImageSceneryRenderer ..|> Drawable
    SceneSection --> Drawable
    SceneSection --> SceneManager
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Die Implementierung entspricht dem oben spezifizierten Diagramm.
- [x] Die Schichtentrennung zwischen Datenstruktur, State-Management und Visualisierung ist strikt eingehalten.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.json**
  - [NEW] [loader.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/json/loader.py)
- [x] **Component: pacframework.scene**
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Compliance Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis:** `poetry run ruff check src/ tests/` und `poetry run pyright src/`

### 2. Compliance Check
- [x] `SceneManager` hat keine Abhängigkeiten zu arcade-Rendering-Methoden mehr.
- [x] Caching in `SceneSection` funktioniert performant.

### 3. Test & Verification Output
```bash
55 passed, 116 warnings in 6.17s
All checks passed!
Ruff Format Check: PASSED
Ruff Lint Check: PASSED
Pyright Type Check: PASSED
Pytest + Coverage: PASSED
```

---

## IV. Post-Implementation & Archiving
- [ ] Archivierung nach Abschluss durchführen.
