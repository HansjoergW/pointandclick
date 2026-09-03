---
id: ARC-ADR-005-PACKAGE-TAXONOMY-AND-MULTI-VIEW
title: Adr-005-Package-Taxonomy-And-Multi-View
type: architecture
status: approved
description: Architecture specification for Adr-005-Package-Taxonomy-And-Multi-View.
tags: [architecture, subsystem, adr-005-package-taxonomy-and-multi-view]
---

# ADR-005: Layer-First Package Taxonomy, Subsystem Matrix & Multi-View Architecture

## Status
Accepted

## Context
Die Architektur des Point-and-Click Engines (`pacframework`) ist im Zuge des schnellen Wachstums punktuell inkonsistent geworden:
1. Pydantic-Modelle waren teils in einer monolithischen Datei `pacframework/core/json/models.py` konzentriert, teils dezentral verteilt, teils ohne einheitliche Namenskonvention (`*Model` vs. unvollständige Bezeichner).
2. Die Konfiguration in `core/config.py` bildete einen Monolithen (`GameConfig`), der Fenstergrößen, logische Auflösungen und Debug-Parameter vermischte.
3. Es fehlte ein klares Raster für die Rollentrennung innerhalb von Subsystemen zwischen Core/Headless-Logik, Grafik-Rendering und Diagnose-/Editor-Visualisierungen.
4. Zukünftig soll neben der produktiven Spielansicht (Game View) und der Diagnoseansicht (Debug Overlays) ein interaktiver, visueller Szenen-Editor (Editor View mit Manipulations-Gizmos) entstehen, ohne dass Editor- oder Debug-Code die Kernengine belastet.

## Decision
Wir etablieren verbindlich eine **Layer-First Clean Architecture mit gespiegelter Subsystem-Taxonomie**:

### 1. Die 5 horizontalen Schichten
- **`pacframework/core/` (Schicht 1 - 100% Headless):**
  - Reine Domänen-Datenmodelle (Pydantic), mathematische Geometrien, Kinematik, Zustände und Narrative Runner.
  - **Strikte Schranke:** 0% `arcade`- oder UI-Imports. Vollständig headless auf CI/CD testbar.
- **`pacframework/rendering/` (Schicht 2 - Grafik & Texturen):**
  - Zustandlose Arcade/OpenGL-Renderer (`*Renderer`) und Szenen-Komponenten (`*Drawable`).
- **`pacframework/presentation/` (Schicht 3 - Views & UI):**
  - `arcade.View` (Spielansichten wie `PacGameplayView`) und `arcade.Section` (UI-Overlays wie Dialogboxen und Inventar).
- **`pacframework/debug/` (Schicht 4 - Diagnose):**
  - Passive Overlays (`*Overlay`) zur Darstellung von Walkboxen, Hitboxen, Pivots und Pfaden im Entwicklungsmodus.
- **`pacframework/editor/` (Schicht 5 - Zukünftiges Tooling):**
  - Interaktive Gizmos (`*Gizmo`), Inspektoren und dedizierte Editor-Ansichten zur visuellen Bearbeitung von Szenen.

### 2. Semantische Namensregeln
- **`*Model`:** Konkrete Datensätze & Entitäts-Schemas (z. B. `SceneModel`, `HotspotModel`, `ItemModel`).
- **`*Config`:** Statische Parameterprofile & Verhaltensregeln (z. B. `PatrolMovementConfig`, `WindowConfig`, `ResolutionConfig`).
- **`*Manager`:** Verwaltet Sammlungen, Subsystem-Lebenszyklus und Szenenzustände (`SceneManager`, `InventoryManager`).
- **`*Controller`:** Berechnet Kinematik & dynamisches Verhalten einer **einzelnen Instanz** pro Tick (`PatrolMovementController`, `CameraController`).
- **`*Runner`:** Steuert lineare, temporale oder narrative Abläufe (`InkRunner`, `CutsceneRunner`).
- **`*Entity`:** Reiner physischer Körper in der Welt (Position, Pivot, BoundingBox) ohne Grafik-Import (`SceneryEntity`).
- **`*Renderer`:** Zustandlose, reine Grafik-Utility-Klasse (führt Draw-Calls aus).
- **`*Drawable`:** Laufzeit-Brücke in der Szene (`*DrawingModel` + `*Entity` -> `*Renderer`).
- **`*Overlay`:** Passive Diagnose-Visualisierung (z. B. `WalkboxDebugOverlay`).
- **`*Gizmo`:** Interaktives Manipulationswerkzeug für den Editor.

### 3. Auflösung von Monolithen
- `core/json/models.py` wird gelöscht; Modelle ziehen in ihre fachlichen Subsystem-Module (`core/scene/models.py`, `core/interactions/models.py`, `core/narrative/cutscenes/models.py`, `core/inventory/models.py`).
- `core/config.py` wird in thematische Module unter `core/config/` (`window.py`, `resolution.py`) aufgeteilt.

## Consequences
### Positive
- **100% automatisierte Durchsetzbarkeit:** Ein einziger AST-Compliance-Test garantiert die Schichtengrenzen von `core`.
- **Hohe Erweiterbarkeit:** Neue Subsysteme fügen sich nahtlos in das gespiegelte Schichtenraster ein.
- **Editor-Ready:** Editor- und Debug-Visualisierungen konsumieren `core`, ohne Runtime-Code zu verschmutzen.
- **Klare Namensgebung:** Keine Verwirrung mehr über die Rolle einer Klasse (`Model` vs. `Config`, `Manager` vs. `Controller`).

### Negative / Trade-offs
- Bestehende Imports in `game` und `tests` müssen auf die neuen Subsystem-Module migriert werden.
