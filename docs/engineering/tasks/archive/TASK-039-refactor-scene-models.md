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
Vollständige Entkopplung der Rendering-Verantwortlichkeiten und des Ressourcen-Caching aus dem `SceneManager`.
Alle Rendering-Aufrufe (Hintergrund, Vordergrund, Drawings und Debug-Layer) sowie das Instanziieren und Cachen der `StaticImageSceneryRenderer`-Objekte (und deren Texturen) werden von `SceneManager` in `SceneSection` (oder den composition root) verlagert. Damit fungiert der `SceneManager` as reiner State- und Data-Manager der Szene, und `SceneSection` hält den Rendering-Zustand.

### 2. Functional & Technical Acceptance Criteria
- [x] `SceneManager` besitzt keine `draw_background()`, `draw_foreground()`, oder `draw_debug()` Methoden mehr.
- [x] `SceneManager` hält keine `background_texture` oder `foreground_texture` mehr. Er lädt nur das Modell und stellt Pfade bereit.
- [x] `SceneSection` instanziiert die `StaticImageSceneryRenderer` (und lädt die Hintergrund-/Vordergrund-Texturen) **nur einmalig bei Szenenwechsel** (z.B. nach `load_scene`), nicht im `on_draw`-Loop.
- [x] Die `StaticImageSceneryRenderer`-Objekte (und die Hintergrund-/Vordergrund-Texturen) werden für die aktive Szene in `SceneSection` gecacht.
- [x] Alle bestehenden Tests verifizieren das korrekte Verhalten.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Vorgeschlagenes Ziel-Klassendiagramm (Erweitert)
```mermaid
classDiagram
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
55 passed, 116 warnings in 6.11s
All checks passed!
Ruff Format Check: PASSED
Ruff Lint Check: PASSED
Pyright Type Check: PASSED
Pytest + Coverage: PASSED
```

---

## IV. Post-Implementation & Archiving
- [ ] Archivierung nach Abschluss durchführen.
