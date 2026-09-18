---
id: ARC-INTERACTIONS-AND-HOTSPOTS
title: Interactions And Hotspots
type: architecture
status: approved
description: Architecture specification for Interactions And Hotspots.
tags: [architecture, subsystem, interactions, and, hotspots]
---

# Subsystem: Interactions, Hotspots & Action Dispatching

## 1. Überblick & Motivation

Das **Interactions & Hotspots Subsystem** ist das Herzstück des Point-and-Click Spielgefühls:
- **Hotspots:** Interaktive Regionen (z. B. Türen, Truhen, Personen), die mit Maus-Cursor hervorgehoben werden (`HotspotModel`).
- **Entrances:** Präzise definierte Eintrittspunkte für Szenenwechsel mit Zielposition und Blickrichtung (`EntranceModel`).
- **Action Dispatching:** Intelligente Ablaufsteuerung: Klickt der Spieler auf einen Hotspot, läuft der Charakter zuerst zum `walk_to_point`, dreht sich in die richtige Richtung (`facing_direction`) und triggert erst dann die Aktion (Dialog, Cutscene, Item-Aufnahme oder Szenenwechsel).
- **Item-on-Hotspot:** Verwendung von Inventargegenständen auf Objekten der Welt (z. B. "Schlüssel auf verschlossene Tür").

```mermaid
graph TD
    subgraph CoreModels["1. Deklarative Pydantic Modelle (core/interactions/models.py)"]
        Hotspot["HotspotModel (Polygon, Actions, Cursor, WalkToPoint)"]
        Entrance["EntranceModel (ID, Position, Direction)"]
    end

    subgraph CoreLogic["2. Headless Interaktions-Logik (core/scene/ & core/interactions/)"]
        Detector["Point-In-Polygon Detection"]
        Dispatcher["Action Dispatcher & State Evaluator"]
        Condition["Condition Evaluator (visible_if / active_if)"]
    end

    subgraph PresentationLayer["3. UI & Feedback (presentation/)"]
        Cursor["Context Cursor (Look, Talk, Use, Exit)"]
        Tooltip["Tooltip / Hover Name Banner"]
        SceneSection["SceneSection Input Handler"]
    end

    Hotspot --> Detector
    Entrance --> Dispatcher
    Detector --> Dispatcher
    Condition --> Dispatcher
    Dispatcher --> Cursor
    Dispatcher --> Tooltip
    SceneSection --> Dispatcher
```

---

## 2. Der Interaktions-Ablauf (Walk-To & Trigger Pipeline)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler
    participant UI as SceneSection (Input)
    participant SM as SceneManager
    participant PF as Pathfinder
    participant Char as PlayerCharacterEntity
    participant EB as EventBus
    participant NC as NarrativeCoordinator

    Player->>UI: Mausklick auf Hotspot "old_chest"
    UI->>SM: on_hotspot_clicked(hotspot_id)
    SM->>SM: Prüfe Bedingungen (visible_if, enabled)
    alt Hotspot hat walk_to_point
        SM->>PF: Finde Pfad von Spieler zu hotspot.walk_to_point
        PF-->>Char: Gehe zum Punkt
        Note over Char: Charakter läuft zum Ziel...
        Char-->>SM: Ziel erreicht (on_destination_reached)
    end
    SM->>Char: Drehe Charakter zu hotspot.facing_direction
    SM->>EB: Publish TriggerDialogRequestedEvent / SceneChangeRequestedEvent
    EB-->>NC: NarrativeCoordinator evaluiert Ink/Dialog
    NC-->>UI: Zeige Dialog / Führe Story-Knoten aus
```

---

## 3. Dynamische Hotspot-Zustände (`visible_if` & `actions`)

Hotspots können dynamisch auf Story-Flags aus Ink reagieren:
- **`visible_if`:** Der Hotspot ist nur sichtbar und anklickbar, wenn eine Story-Bedingung erfüllt ist (z. B. `has_torch == true`).
- **Kontext-Aktionen (`actions`):**
  - `look_at`: Reine Beschreibung (publiziert `TriggerDialogRequestedEvent`).
  - `interact` / `use`: Direkte Interaktion (z. B. Öffnen).
  - `use_item_<item_id>`: Spezifische Reaktion beim Ziehen eines Items auf den Hotspot.
  - `talk_to`: Startet einen Dialogknoten (publiziert `TriggerDialogRequestedEvent`).
  - `change_scene`: Führt einen Szenenwechsel über einen Ziel-Entrance aus (publiziert `SceneChangeRequestedEvent`).

---

## 4. Schichten-Zuordnung

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Core** | `core/interactions/models.py` | `HotspotModel`, `EntranceModel` | Pydantic-Datenschemata für Hotspot-Geometrie, Aktionen und Eintrittspunkte. |
| **Core** | `core/scene/scene_manager.py` | `SceneManager`, `evaluate_condition` | Auswertung von Klick-Events, Bedingungen und Zuweisung von Aktionen. |
| **Presentation** | `presentation/ui/scene_section.py` | `SceneSection` | Erkennung von Maus-Hover über Hotspots und Dispatching an den SceneManager. |
| **Presentation** | `presentation/views/gameplay_view.py` | `PACGameplayView` | Aktualisierung des Kontext-Mauszeigers und der Hover-Beschriftung. |
| **Debug** | `debug/hotspot_overlay.py` | `HotspotDebugOverlay` | Visualisierung von Hotspot-Polygonen und Walk-To-Punkten. |
| **Editor** | `editor/gizmos/hotspot_gizmo.py` | `HotspotPolygonGizmo` | Interaktives Ziehen und Editieren von Hotspots im visuellen Szenen-Editor. |
