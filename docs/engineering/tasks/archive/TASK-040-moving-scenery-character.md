---
id: TASK-040
title: Implement Moving Scenery Character (Old Man) and Sprite Hierarchy Refactoring
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Hinzufügen eines sich selbstständig bewegenden Charakters ("Alter Mann") in die Spielszene. Um dies sauber und erweiterbar abzubilden (für zukünftige Animationen wie Flammen, statische oder patrouilli.
tags: [task, feature_implementation, moving, scenery, character]
conversation_id: 0187c8d9-05e9-4160-a825-9ddef56ce2b0
---

# TASK-040: Implement Moving Scenery Character (Old Man) and Sprite Hierarchy Refactoring

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Active Guidelines: [COD-PYT-001](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0187c8d9-05e9-4160-a825-9ddef56ce2b0`
  - **Design & Thought Log:** [TASK-040-thoughts.md](../../../scratch/TASK-040-thoughts.md)
  - **Execution Logs Archive:** [TASK-040-logs.zip](./TASK-040-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Hinzufügen eines sich selbstständig bewegenden Charakters ("Alter Mann") in die Spielszene. 
Um dies sauber und erweiterbar abzubilden (für zukünftige Animationen wie Flammen, statische oder patrouillierende Objekte), wird eine modulare Sprite- und Bewegungs-Hierarchie entworfen. Gemeinsame Logik (wie Position, Z-Order-Pivot, Update-Schleifen) von `PlayerCharacter` und dem neuen `SceneryCharacter` wird in abstrakte Basisklassen/Komponenten ausgelagert.

### 2. Functional & Technical Acceptance Criteria
- [x] Szenen-JSONs können dynamische `ScenerySprite`-Einträge im `scenery.drawings`-Array definieren.
- [x] Ein `ScenerySprite` kann einen Bewegungspfad (`path` als Liste von Koordinaten) sowie das Verhalten (`loop` / `pingpong` / `once`) im JSON spezifizieren.
- [x] Der "Alte Mann" patrouilliert im Kreis (Pingpong oder Loop) zwischen den definierten Koordinaten von rechts nach links und zurück.
- [x] Die Engine instanziiert für diese Definitionen ein passendes `Drawable`-Objekt mit einer Update-Schleife (`update(delta_time)`).
- [x] `PlayerCharacter` und `SceneryCharacter` erben von einer gemeinsamen Basisklasse (z. B. `CharacterBase` oder `MovingEntity`), um Redundanz zu reduzieren.
- [x] Alle Klassen implementieren das `Drawable`-Protokoll.
- [x] Automated Tests verifizieren die Bewegung des NPCs und das korrekte Laden aus der Szenendefinition.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Klassen-Hierarchie Entwurf
```mermaid
classDiagram
    class Drawable {
        <<interface>>
        +get_ground_pivot() int
        +draw() void
    }

    class Updatable {
        <<interface>>
        +update(delta_time) void
    }

    class Entity {
        <<abstract>>
        +float x
        +float y
        +float scale
        +get_ground_pivot() int
    }

    class MovingEntity {
        <<abstract>>
        +float speed
        +list~Point~ waypoints
        +update(delta_time) void
    }

    class PlayerCharacter {
        +on_arrival: Callback
        +set_destination(target, walkbox)
    }

    class SceneryCharacter {
        +list~Point~ patrol_path
        +str patrol_mode
        +update(delta_time) void
    }

    class AnimatedScenerySprite {
        +update(delta_time) void
    }

    Entity ..|> Drawable
    MovingEntity --|> Entity
    MovingEntity ..|> Updatable
    PlayerCharacter --|> MovingEntity
    SceneryCharacter --|> MovingEntity
    AnimatedScenerySprite --|> Entity
    AnimatedScenerySprite ..|> Updatable
```

#### JSON-Schema Erweiterung (`data/schemas/scene.schema.json`)
Es wird ein neuer Typ für `drawings` im JSON-Schema eingeführt:
*   `type: "patrolling_character"` oder ein allgemeinerer Typ `animated_sprite`.
*   Zusatzfelder im Modell: `image`, `spritesheet_config`, `patrol_path` (Liste von Points), `patrol_mode` ("pingpong" | "loop").

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Die Implementierung entspricht dem oben spezifizierten Diagramm.
- [x] Die Schichtentrennung zwischen Datenstruktur, State-Management und Visualisierung ist strikt eingehalten.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.json**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/json/models.py) (Erweiterung der Datenmodelle für patrouillierende Sprites)
- [x] **Component: pacframework.navigation**
  - [MODIFY] [character.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/navigation/character.py) (Hierarchie-Umbau)
- [x] **Component: pacframework.scene**
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/renderers.py) (Hinzufügen des Renderers/Drawable-Adapters für den patrouillierenden Charakter)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py) (Einpflegen von Updatables in die Game-Update-Schleife)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_npc_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_npc_movement.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
* Die Abstraktionen `Entity` und `MovingEntity` in `character.py` reduzieren doppelten Code.
* Pyright Typenprüfungen sind fehlerfrei durchgelaufen.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis:** `poetry run ruff check src/ tests/` und `poetry run pyright src/`

### 2. Compliance Check
- [x] Der NPC-Charakter folgt exakt dem Pfad.
- [x] Die Z-Order-Sortierung arbeitet korrekt mit dem neuen patrouillierenden NPC zusammen.

### 3. Test & Verification Output
```bash
58 passed, 116 warnings in 5.94s
All checks passed!
Ruff Format Check: PASSED
Ruff Lint Check: PASSED
Pyright Type Check: PASSED
Pytest + Coverage: PASSED
```

## IV. Post-Implementation & Archiving
- [ ] Archivierung nach Abschluss durchführen.
