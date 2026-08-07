# TASK-039: Refactor Scene Models and Rendering Responsibilities

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Active Guidelines: [COD-PYT-001](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0187c8d9-05e9-4160-a825-9ddef56ce2b0`
  - **Design & Thought Log:** [TASK-039-thoughts.md](../../../scratch/TASK-039-thoughts.md)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Entkopplung von Datenstrukturen (Pydantic-Modelle) und aktiver Rendering-Logik (Arcade) im Point & Click Framework.
Das JSON-Parsing und die Pydantic-Datenmodelle werden in ein eigenes Subpackage `pacframework.json` extrahiert. Zudem werden alle Zeichen-Aufrufe (`draw()`) und das Texture-Caching aus den Datenmodellen entfernt und in Rendering-Komponenten (bzw. Interfaces) verlagert, um eine saubere Separation of Concerns herzustellen.

### 2. Functional & Technical Acceptance Criteria
- [ ] Pydantic-Klassen in `pacframework.json` sind reine Datenobjekte (keine Importe von `arcade`, kein Puffer von `arcade.Texture`, kein aktives Zeichnen).
- [ ] Das Auslesen/Laden der JSON-Szenen läuft über ein dediziertes Serialisierungs-Modul (z. B. `pacframework/json/scenes.py`).
- [ ] Es wird ein `Drawable`-Protokoll definiert (z. B. in `pacframework/scene/interfaces.py` oder `pacframework/navigation/geometry.py`), welches `get_ground_pivot()` und eine rein anzeigende Render-Funktionalität beschreibt.
- [ ] Eine Rendering-Komponente oder der `SceneManager` / `SceneSection` übernimmt die Verknüpfung zwischen dem reinen Datenmodell und dem tatsächlichen Zeichnen (z. B. durch Umwandlung/Adapter oder dedizierte Renderer-Klassen).
- [ ] Alle bestehenden Tests laufen fehlerfrei durch und verifizieren das korrekte Verhalten.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Vorherige Abhängigkeiten (Klassendiagramm)
```mermaid
classDiagram
    class SceneModel {
        +id: str
        +player: PlayerSceneModel
        +scenery: SceneryModel
        +hotspots: List~HotspotModel~
    }
    class StaticImageDrawingModel {
        +draw_type: str
        +image: str
        +drawbox: BoundingBox
        +ground_offset: int
        -_texture: arcade.Texture
        +get_ground_pivot() int
        +draw() void
    }
    class SceneManager {
        +current_scene: SceneModel
        +load_scene(scene_id)
        +draw_background()
        +draw_foreground()
    }
    class SceneSection {
        +scene_manager: SceneManager
        +on_draw()
    }

    SceneModel *-- SceneryModel
    SceneryModel *-- StaticImageDrawingModel
    StaticImageDrawingModel --|> DrawingBaseModel
    SceneManager --> SceneModel
    SceneSection --> SceneManager
    StaticImageDrawingModel --> arcade
    SceneManager --> arcade
```

#### Vorgeschlagenes Ziel-Klassendiagramm
```mermaid
classDiagram
    class SceneModel {
        +id: str
        +player: PlayerSceneModel
        +scenery: SceneryModel
        +hotspots: List~HotspotModel~
    }
    class StaticImageDrawingModel {
        +draw_type: str
        +image: str
        +drawbox: BoundingBox
        +ground_offset: int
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
    class SceneSection {
        +scene_manager: SceneManager
        +render_list: List~Drawable~
        +on_draw()
    }

    SceneModel *-- SceneryModel
    SceneryModel *-- StaticImageDrawingModel
    StaticImageSceneryRenderer ..|> Drawable
    StaticImageSceneryRenderer --> StaticImageDrawingModel
    StaticImageSceneryRenderer --> arcade
    SceneSection --> Drawable
```

- **Neues Package `pacframework.json`:**
  - Verschiebung der Pydantic-Modelle aus [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py) in ein neues Package `src/pacframework/json/models.py` (oder aufgeteilt).
  - Pydantic-Modelle importieren **kein** `arcade` mehr.
- **Rendering & Caching:**
  - `StaticImageDrawingModel` wird zu einem reinen Datenmodell.
  - Das Laden der Texturen für Drawings und das Zeichnen wird durch eine separate Renderer-Klasse (z. B. `StaticImageSceneryRenderer`) durchgeführt, welche die `Drawable`-Schnittstelle implementiert.
  - Der `SceneManager` oder `SceneSection` instanziiert diese Renderer bei der Szenen-Initialisierung und speichert sie in einer Render-Liste ab.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] Die Implementierung entspricht den oben spezifizierten Diagrammen und Beschreibungen.
- [ ] Die Schichtentrennung zwischen Datenstruktur und Visualisierung ist strikt eingehalten.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: pacframework.json**
  - [NEW] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/json/models.py)
- [ ] **Component: pacframework.scene**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/models.py) (Entfernung der Arcade-Abhängigkeiten oder Umstrukturierung)
  - [NEW] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/renderers.py) (Für die `Drawable`-Wrapper/Renderer)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py) (Anpassung an die neuen Renderer und reinen Datenmodelle)

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit & Compliance Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis:** `poetry run ruff check src/ tests/` und `poetry run pyright src/`

### 2. Compliance Check
- [ ] Keine imports von `arcade` in `pacframework.json`.
- [ ] Pydantic-Modelle sind frei von Logik bezüglich Grafikdarstellung.

### 3. Test & Verification Output
```bash
# Platzhalter für die Ausgabe
```

---

## IV. Post-Implementation & Archiving
- [ ] Archivierung nach Abschluss durchführen.
