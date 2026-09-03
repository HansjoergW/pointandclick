---
id: ARC-SCENE-AND-SCENERY
title: Scene And Scenery
type: architecture
status: approved
description: Architecture specification for Scene And Scenery.
tags: [architecture, subsystem, scene, and, scenery]
---

# Subsystem: Scene, Scenery & Layer Pipeline

## 1. Überblick & Motivation

Eine Szene in einem Point-and-Click Adventure ist weit mehr als nur ein statisches Hintergrundbild. Sie ist ein **vielschichtiger, interaktiver Raum**, der aus folgenden Komponenten besteht:
- **Parallaxe-Schichten:** Hintergründe (Berge, Himmel), Spielebene und Vordergründe (Bäume, Türrahmen).
- **Dynamische Szenerie-Objekte:** Animierte Kamine, flackernde Lampen, wehende Flaggen (`SceneryModel`).
- **Perspektivische Skalierung:** Charaktere werden automatisch kleiner, wenn sie sich nach hinten (oben im Bild) bewegen (`PerspectiveScalingModel`).
- **Tiefensortierung (Y-Sorting):** Objekte und Charaktere, die sich weiter vorne befinden (höherer Y-Abstand vom Horizont), verdecken Objekte, die weiter hinten stehen.

```mermaid
graph TD
    subgraph CoreModels["1. Deklarative Pydantic Modelle (core/scene/models.py)"]
        SceneModel["SceneModel (ID, Name, WorldBounds)"]
        SceneryModel["SceneryModel (ID, Position, Layer, Condition)"]
        LayerModel["SceneryLayerModel (Parallax, Z-Index)"]
        PerspModel["PerspectiveScalingModel (Min/Max Scale, Y-Bounds)"]
    end

    subgraph CoreLogic["2. Headless Scene Management (core/scene/scene_manager.py)"]
        Manager["SceneManager (State, Transitions, Lifecycle)"]
        Entity["PlayerCharacterEntity / SceneryEntity"]
    end

    subgraph RenderingLayer["3. Grafik & Layer Pipeline (rendering/ & presentation/)"]
        LayerPipeline["Layer-Rendering Pipeline (Parallax + Y-Sort)"]
        SceneSection["SceneSection (Arcade Section)"]
    end

    SceneModel --> Manager
    SceneryModel --> Manager
    PerspModel --> Entity
    Manager --> LayerPipeline
    LayerPipeline --> SceneSection
```

---

## 2. Die Schichten- und Render-Pipeline

Eine Szene wird beim Zeichnen in geordneten Schichten gerendert:

```text
┌─────────────────────────────────────────────────────────────┐
│ 1. BACKGROUND LAYER (Parallax Factor < 1.0, z. B. 0.3)      │  -> Berge, Wolken
├─────────────────────────────────────────────────────────────┤
│ 2. SCENERY BACKGROUND (Statische Hintergrund-Objekte)       │  -> Wandregale, Fenster
├─────────────────────────────────────────────────────────────┤
│ 3. MAIN GAMEPLAY LAYER (Parallax Factor = 1.0, Y-SORTED)    │
│    - Statische & animierte Möbel (z. B. Tisch bei Y=100)    │
│    - Spieler-Charakter (bei Y=120 -> hinter dem Tisch)      │  -> Y-Sorting!
│    - NPC-Wächter (bei Y=80 -> vor dem Tisch)                │
├─────────────────────────────────────────────────────────────┤
│ 4. FOREGROUND LAYER (Parallax Factor > 1.0, z. B. 1.3)      │  -> Säulen, hängende Ranken
├─────────────────────────────────────────────────────────────┤
│ 5. DEBUG / GUI OVERLAY                                      │  -> Walkboxen, UI-Leiste
└─────────────────────────────────────────────────────────────┘
```

### Y-Sorting (Tiefensortierung)
Auf der Hauptebene (`Gameplay Layer`) bestimmt der **Ground-Pivot (Fußpunkt)** eines Objekts die Zeichenreihenfolge:
- Niedrigere Y-Koordinate = Näher an der Kamera = Später gezeichnet (obenauf liegend).
- Höhere Y-Koordinate = Weiter im Hintergrund = Zuerst gezeichnet.

---

## 3. Perspektivische Skalierung (`PerspectiveScalingModel`)

Um echte Raumtiefe zu simulieren, skaliert das Framework Charaktere abhängig von ihrer Y-Position auf der begehbaren Fläche:

```mermaid
graph LR
    Far["Hinten im Raum: Y = 300<br/>scale = 0.6 (Klein)"]
    Near["Vorne im Raum: Y = 50<br/>scale = 1.2 (Groß)"]
    Far -->|Lineare Interpolation / Y-Mapping| Near
```

### Berechnungsformel:
$$\text{scale}(y) = \text{min\_scale} + \frac{y - \text{min\_y}}{\text{max\_y} - \text{min\_y}} \cdot (\text{max\_scale} - \text{min\_scale})$$

---

## 4. Szenen-Lebenszyklus & Übergänge (`SceneManager`)

Der `SceneManager` orchestriert das Laden und Entladen von Spielszenen:

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler
    participant GM as GameplayView
    participant SM as SceneManager
    participant Loader as SceneLoader
    participant Ink as InkRunner

    Player->>GM: Klick auf Ausgang (Entrance: "door_to_hall")
    GM->>SM: change_scene("scene_hall", entrance_id="from_courtyard")
    SM->>Loader: load_scene_json("data/scenes/scene_hall.json")
    Loader-->>SM: SceneModel
    SM->>SM: Entlade alte Drawables & Texturen
    SM->>SM: Initialisiere neue Scenery, Hotspots & Walkbox
    SM->>SM: Setze Spieler-Position auf Ziel-Entrance ("from_courtyard")
    SM->>Ink: Setze Szenen-Flag (e.g. current_scene = "scene_hall")
    SM-->>GM: Szene aktiv & bereit zum Rendern
```

---

## 5. Schichten-Zuordnung

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Core** | `core/scene/models.py` | `SceneModel`, `SceneryModel`, `SceneryLayerModel`, `PerspectiveScalingModel` | Deklarative Datenmodelle für Raumstruktur & Skalierung. |
| **Core** | `core/scene/entities.py` | `PlayerCharacterEntity`, `MovingEntity`, `Entity` | Headless physische Entitäten (Position, Kinematik, BoundingBox). |
| **Core** | `core/scene/scene_manager.py` | `SceneManager` | Verwaltung von Szenenwechseln, aktiven Hotspots, Scenery-Zuständen & Lifecycle. |
| **Rendering** | `rendering/drawables/` | `*Drawable` | Laufzeit-Grafikkomponenten auf den Szenenebenen. |
| **Presentation** | `presentation/ui/scene_section.py` | `SceneSection` | Arcade UI-Section für die grafische Darstellung und Interaktionserkennung. |
| **Debug** | `debug/scene_overlay.py` | `SceneDebugOverlay` | Visualisierung von Szenengrenzen, Layer-Offsets und Pivots. |
