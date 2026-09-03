---
id: ARC-NAVIGATION-AND-MOVEMENT
title: Navigation And Movement
type: architecture
status: approved
description: Architecture specification for Navigation And Movement.
tags: [architecture, subsystem, navigation, and, movement]
---

# Subsystem: Navigation, Geometry & Movement Controllers

## 1. Überblick & Motivation

In einem Point-and-Click Adventure bewegen sich Charaktere nicht frei durch den 3D-Raum, sondern sind an **begehbare 2D-Flächen (Walkboxen)** gebunden. Hindernisse (Möbel, andere Charaktere) müssen dynamisch umgangen werden, und NPCs benötigen autonome Bewegungsmuster (Patrouillen, Schwebeflüge).

Das Subsystem ist **100% headless** im `pacframework/core/navigation/` gekapselt und teilt sich in drei Schichten:
1. **Geometrische Primitive (`geometry.py`):** Mathematische Berechnungen (Point-in-Polygon, Distanzen, Schnittpunkte).
2. **Pfadfindung (`pathfinding.py`):** Sichtbarkeitsgraph (Visibility Graph) und A*-Suche um nicht-konvexe Polygone und Hindernisse.
3. **Bewegungssteuerungen (`controllers/`):** Plug-and-Play Controller für Entitäten (Zielbewegung, Patrouillen, Ellipsen-Flug).

```mermaid
graph TD
    subgraph CoreGeometry["1. Geometrie & Datenstrukturen"]
        Point["Point (x, y)"]
        Dimension["Dimension (width, height)"]
        Poly["Polygon (Vertizes, Holes)"]
        BBox["BoundingBox (AABB)"]
    end

    subgraph CorePathfinding["2. Pathfinding Engine"]
        Solver["Pathfinder (Visibility Graph + A*)"]
        Obs["Obstacle Avoidance (blocks_movement)"]
    end

    subgraph MovementControllers["3. Movement Controllers"]
        Base["BaseMovementController"]
        Dest["DestinationMovementController (Walk-To)"]
        Patrol["PatrolMovementController (Waypoints)"]
        Ellipse["EllipseMovementController (Orbit / Hover)"]
    end

    Poly --> Solver
    Obs --> Solver
    Point --> MovementControllers
    Solver --> Dest
    Base --> Dest
    Base --> Patrol
    Base --> Ellipse
```

---

## 2. Walkboxen & Geometrie-Engine (`geometry.py`)

* **Polygon-Repräsentation:** Walkboxen werden als 2D-Polygone mit einer geordneten Liste von Vertizes definiert.
* **Point-in-Polygon (Ray-Casting):** Prüft effizient, ob sich ein Zielpunkt innerhalb des begehbaren Bereichs befindet.
* **Closest Point on Perimeter:** Klickt der Spieler außerhalb der Walkbox (z. B. auf eine Wand), projiziert der `Pathfinder` das Ziel automatisch auf den nächstgelegenen erreichbaren Punkt an der Polygon-Kante.

---

## 3. Pathfinding-Pipeline (`pathfinding.py`)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler-Klick (Ziel X, Y)
    participant Scene as SceneManager
    participant PF as Pathfinder
    participant VisGraph as Visibility Graph
    participant Entity as PlayerCharacterEntity

    Player->>Scene: click(target_x, target_y)
    Scene->>PF: find_path(start, target, walkbox, obstacles)
    Note over PF: 1. Start/Ziel Clamping auf Walkbox
    PF->>VisGraph: Build Visibility Graph (Sichtlinien zwischen Ecken)
    Note over VisGraph: Kanten schneiden keine Hindernisse
    VisGraph-->>PF: Node Graph
    PF->>PF: A* Search (Heuristik: Euklidische Distanz)
    PF-->>Scene: Wegpunkt-Liste [P1, P2, P3]
    Scene->>Entity: set_path([P1, P2, P3])
    Note over Entity: DestinationMovementController läuft Pfad ab
```

### Eigenschaften des Algorithmus:
1. **Visibility Graph:** Konstruiert ein Kantennetzwerk zwischen Startpunkt, Zielpunkt und allen konvexen Ecken der Walkbox sowie Hindernis-Polygonen.
2. **Ray-Segment Intersection:** Prüft für jede Verbindungslinie, ob sie eine Wand oder ein statisches Hindernis schneidet.
3. **A* Path Solver:** Findet den garantiert kürzesten Weg entlang der Sichtlinien.
4. **String Pulling / Smoothing:** Entfernt redundante Zick-Zack-Wegpunkte, wenn eine direkte Sichtlinie zwischen Start und übernächstem Wegpunkt frei ist.

---

## 4. Movement Controller Hierarchie (`controllers/`)

Alle Bewegungen einer Entität werden durch einen `BaseMovementController` gesteuert, der in jedem Frame (`update(dt)`) die neue Position und Blickrichtung berechnet:

```mermaid
classDiagram
    class BaseMovementController {
        <<abstract>>
        +update(entity, dt)*
        +is_moving() bool
    }

    class DestinationMovementController {
        +path: list[Point]
        +speed: float
        +set_destination(target)
        +update(entity, dt)
    }

    class PatrolMovementController {
        +config: PatrolMovementConfig
        +waypoints: list[Point]
        +mode: Loop | PingPong
        +wait_timer: float
        +update(entity, dt)
    }

    class EllipseMovementController {
        +config: EllipseMovementConfig
        +center: Point
        +radius_x: float
        +radius_y: float
        +angular_speed: float
        +update(entity, dt)
    }

    BaseMovementController <|-- DestinationMovementController
    BaseMovementController <|-- PatrolMovementController
    BaseMovementController <|-- EllipseMovementController
```

### Controller-Typen im Detail:

| Controller | Konfiguration (`*Config`) | Verhalten & Anwendungsfall |
| :--- | :--- | :--- |
| **`DestinationMovementController`** | Direkte Parameter (`speed`) | Standard für den Spieler-Charakter. Folgt einer Liste von Wegpunkten aus dem Pathfinding und stoppt am Ziel. |
| **`PatrolMovementController`** | `PatrolMovementConfig` (Pydantic) | Autonome NPCs. Läuft eine Liste von Wegpunkten ab, unterstützt Verweilzeiten (`wait_time`) pro Punkt und `loop` bzw. `ping_pong` Modi. |
| **`EllipseMovementController`** | `EllipseMovementConfig` (Pydantic) | Fliegende / schwebende Entitäten (Vögel, Geister, Staubpartikel). Kreist auf einer Ellipse mit konfigurierbarem Zufalls-Drift. |
| **`StationaryMovementController`** | - | Für statische Entitäten, die sich nicht vom Fleck bewegen, aber auf Interaktionen reagieren können. |

---

## 5. Schichten-Zuordnung

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Core** | `core/navigation/geometry.py` | `Point`, `Polygon`, `BoundingBox` | Mathematische 2D-Grundlagen & Schnittpunktprüfungen. |
| **Core** | `core/navigation/pathfinding.py` | `Pathfinder` | Sichtbarkeitsgraph, Hindernisvermeidung & A*-Suche. |
| **Core** | `core/navigation/controllers/base.py` | `BaseMovementController` | Abstrakte Basis für Kinematik. |
| **Core** | `core/navigation/controllers/patrol.py` | `PatrolMovementConfig`, `PatrolMovementController` | Wegpunkt-Patrouillen für NPCs. |
| **Core** | `core/navigation/controllers/ellipse.py` | `EllipseMovementConfig`, `EllipseMovementController` | Orbitale / schwebende Bewegungsmuster. |
| **Core** | `core/navigation/controllers/destination.py` | `DestinationMovementConfig`, `DestinationMovementController` | Zielgeführtes Gehen. |
| **Debug** | `debug/walkbox_overlay.py` | `WalkboxDebugOverlay` | Visualisierung von begehbaren Polygonen & Pfaden im laufenden Spiel. |
| **Editor** | `editor/gizmos/navmesh_gizmo.py` | `NavMeshGizmo` | Interaktiver Vertex-Editor für Walkboxen im Szenen-Editor. |
