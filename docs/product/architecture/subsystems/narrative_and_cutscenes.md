---
id: ARC-NARRATIVE-AND-CUTSCENES
title: Narrative And Cutscenes
type: architecture
status: approved
description: Architecture specification for Narrative And Cutscenes.
tags: [architecture, subsystem, narrative, and, cutscenes]
---

# Subsystem: Narrative, Story Runner & Cutscene Sequencer

## 1. Überblick & Motivation

Point-and-Click Adventures leben von ihrer Story. Das Narrative Subsystem verbindet **nicht-lineare Verzweigungsdialoge** (über die renommierte Narrative-Engine **Ink / Blade-Ink**) mit **geskripteten Zwischensequenzen (Cutscenes)**:
- **Story-Logik & Flags:** Rätselfortschritt, Inventarprüfungen und Dialogbäume werden in deklarativen Ink-Dateien (`dialogue/*.ink`) gepflegt.
- **Cutscene Sequencer:** Ermöglicht filmische Zwischensequenzen (Charakter A läuft zu B, Kamera zoomt heran, Dialog startet, Kamera resettet).
- **Entkopplung:** Die gesamte Story- und Cutscene-Ablauflogik ist **100% headless** und kennt keine konkreten Rendering-Bibliotheken.

```mermaid
graph TD
    subgraph NarrativeSources["1. Story & Cutscene Datenquellen"]
        InkFile["Ink Script (*.ink / *.json)"]
        CutsceneJSON["Cutscene Definition (*Model)"]
    end

    subgraph HeadlessRunners["2. Headless Story Runner (core/narrative/)"]
        InkRunner["InkRunner (Blade-Ink Wrapper, State, Choices)"]
        CutsceneRunner["CutsceneRunner (Step-by-Step State Machine)"]
    end

    subgraph PresentationSection["3. Presentation & View (presentation/ui/)"]
        DialogUI["DefaultDialogUI (Arcade Section, Choices, Text)"]
        View["PACGameplayView (Kamera-Zoom & Schnittstelle)"]
    end

    InkFile --> InkRunner
    CutsceneJSON --> CutsceneRunner
    InkRunner --> DialogUI
    CutsceneRunner --> InkRunner
    CutsceneRunner --> View
```

---

## 2. Cutscene-Schritte & State Machine (`CutsceneRunner`)

Zwischensequenzen werden als Liste deklarativer Einzelschritte (`CutsceneStep*Model`) definiert:

```mermaid
sequenceDiagram
    autonumber
    participant CR as CutsceneRunner
    participant Cam as CameraController
    participant Char as Player / NPC Entity
    participant Ink as InkRunner
    participant UI as DialogUI

    Note over CR: Starte Cutscene-Sequenz
    CR->>Cam: CutsceneStepCameraZoom(target="npc_guard", zoom=1.5, duration=1.0)
    Note over Cam: Kamera zoomt weich auf den NPC...
    CR->>Char: CutsceneStepWalkTo(entity_id="player", target=(200, 100))
    Note over Char: Spieler läuft zum NPC...
    CR->>Char: CutsceneStepFaceEntity(direction="right")
    CR->>Ink: CutsceneStepStartDialog(knot="ink:guard_interrogation")
    Ink->>UI: Zeige Dialogtext & Antwortmöglichkeiten
    Note over UI: Spieler wählt Dialogoption...
    UI-->>Ink: Choice ausgewählt
    Ink-->>CR: Dialog beendet
    CR->>Cam: CutsceneStepCameraReset(duration=0.8)
    Note over CR: Cutscene abgeschlossen -> Kontrolle zurück an Spieler
```

### Unterstützte Cutscene-Schritt-Typen:

| Schritt-Modell | Parameter | Aktion |
| :--- | :--- | :--- |
| **`CutsceneStepWalkTo`** | `entity_id`, `position`, `target_entity_id`, `offset` | Lässt eine Entität zu einer absoluten Koordinate oder relativ zu einer anderen Entität gehen. |
| **`CutsceneStepFaceEntity`** | `entity_id`, `direction` | Dreht die Entität in die gewünschte Himmelsrichtung (`left`, `right`, `up`, `down`). |
| **`CutsceneStepPauseEntity`** | `entity_id` | Pausiert die Hintergrundpatrouille oder Bewegung eines NPCs. |
| **`CutsceneStepResumeEntity`** | `entity_id` | Setzt eine pausierte NPC-Bewegung fort. |
| **`CutsceneStepCameraZoom`** | `zoom`, `duration`, `target_entity_id` | Führt eine sanfte Kamerafahrt mit Vergrößerung auf ein Ziel aus. |
| **`CutsceneStepCameraReset`** | `duration` | Setzt den Kamera-Zoom auf Normalansicht zurück. |
| **`CutsceneStepStartDialog`** | `dialog`, `speaker` | Startet eine Textzeile oder einen Ink-Knoten (`ink:knot_name`). |

---

## 3. Schichten-Zuordnung

| **Core** | `core/narrative/ink_runner.py` | `InkRunner` | Kapselt die Blade-Ink Story-Engine, Variablen und Verzweigungen. |
| **Core** | `core/narrative/cutscenes/models.py` | `CutsceneModel`, `CutsceneStep*Model` | Pydantic-Schemas für alle Cutscene-Aktionen. |
| **Core** | `core/narrative/cutscene_runner.py` | `CutsceneRunner` | Zustandsautomat zur synchronen und asynchronen Schrittabarbeitung. |
| **Presentation** | `presentation/coordinators/narrative_coordinator.py` | `NarrativeCoordinator` | Orchestriert Dialogauswertung, Event-Splitting (immediate vs. deferred `CHANGE_SCENE`) und Textlokalisierung. |
| **Presentation** | `presentation/ui/dialog_ui.py` | `DefaultDialogUI` | UI-Overlay für Dialogboxen, Textumbrüche und klickbare Antwort-Buttons. |
| **Editor** | `editor/timeline/` | `CutsceneTimelineView` | (Zukunft) Visueller Sequencer zum Arrangieren von Cutscenes auf einer Zeitachse. |
