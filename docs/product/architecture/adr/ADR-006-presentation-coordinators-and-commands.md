---
id: ARC-ADR-006-PRESENTATION-COORDINATORS-AND-COMMANDS
title: ADR-006: Presentation Coordinators and Game Commands Architecture
type: architecture
status: approved
description: Architectural Decision Record establishing presentation coordinators and game command dispatching for PACGameplayView modularization and UI-agnostic extensibility.
tags: [architecture, presentation, coordinators, commands, gameplay-view, ui-decoupling, adr]
---

# ADR-006: Presentation Coordinators and Game Commands Architecture

## Status
Approved / In Review (TASK-108)

## Context
`PACGameplayView` ([gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)) fungiert als zentrale Spielansicht im Point-and-Click Adventure Framework. Mit dem fortlaufenden Ausbau von Features (Szenenwechsel mit Eingängen und Kameraschnappung, deklaratives Audio/Spatial-Emitter-Tracking, Speicher- und Lade-Dialoge mit Framebuffer-Screenshots, Hotspot-Aktionsauflösung und Fallback-Handling) ist diese Klasse auf über 1.000 Zeilen angewachsen.

Dies führt zu folgenden architektonischen Herausforderungen:
1. **Massive View Controller / High Cognitive Load:** Ein einzelnes Modul bündelt verschiedene Orchestrierungslogiken, was die Wartbarkeit erschwert und für KI-basierte Pair-Programming-Agenten zu unnötig hoher Token-Last und Kontext-Truncation führt.
2. **Kopplung von UI-Triggern an View-Implementierungsdetails:** UI-Komponenten (wie Menü-Buttons oder Hotkeys) rufen Methoden direkt auf der View auf (`gameplay_view.save_game()`, `gameplay_view.show_pause_menu()`).
3. **Zukünftige UI-Migration (`arcade.gui`):** Um Dialoge (Pause, Speichern/Laden, Inventar) modular durch `arcade.gui`-Widgets oder benutzerdefinierte Overlays austauschen zu können, ohne Gameplay-Logik neu zu implementieren, fehlt eine einheitliche, UI-unabhängige Aktionsabstraktion.

## Decision

Wir etablieren zwei orthogonale Architekturmuster in der Präsentationsschicht (`src/pacframework/presentation/`):

### 1. Presentation Coordinators (`src/pacframework/presentation/coordinators/`)
Wir teilen die monolithische Orchestrierungslogik der `PACGameplayView` in vier spezialisierte, hoch-kohärente **View Coordinators** auf:

- **`SceneTransitionCoordinator` (`scene_coordinator.py`):**
  - Kapselt `change_scene(target_scene, player_pos)`.
  - Löst Entrances und Start-Positionen auf.
  - Setzt Kameraschranken (`camera_bounds`), snappt die Kamera und synchronisiert die Viewports.
  - Triggert Szenen-Eingangs-Cutscenes oder Ink-Knots.
- **`GameplayAudioCoordinator` (`audio_coordinator.py`):**
  - Kapselt Preloading von Soundeffekten und Jingles.
  - Verwaltet Szenen-Audio (Music Crossfade, Ambience Loops, deklarative Emitter-Registrierung).
  - Führt pro Frame Raumklang-Berechnungen durch (Position von Emittern relativ zur Kamera/Listener-Position).
- **`SaveLoadCoordinator` (`save_load_coordinator.py`):**
  - Erstellt Screenshots aus dem Arcade-Window/Framebuffer via PIL und assembliert die `SaveGameDataModel`-Struktur.
  - Delegiert an `SaveGameManager` für Dateizugriffe.
  - Stellt Szenen, Spielerposition, Inventar und Ink-Variablen beim Laden wieder her.
  - Verwaltet den Lebenszyklus des modalen Speicher-/Ladedialogs.
- **`InteractionCoordinator` (`interaction_coordinator.py`):**
  - Löst Interaktions-Payloads auf (ausgewähltes Inventar-Item, Standard-Aktionen).
  - Handhabt Fallbacks (Standard-Dialoge bei inkompatiblen Items, Fehlersounds).
  - Übergibt die Aktionen an die `HotspotActionRegistry`.

`PACGameplayView` instanziiert diese Coordinators und delegiert an sie. Die Coordinators bleiben im Presentation-Layer, da sie Arcade-spezifische Typen (Kamera, Window, Framebuffer, UI-Modals) benötigen, während der Domain-Core (`src/pacframework/core/`) 100% headless bleibt.

```mermaid
graph TD
    subgraph Presentation_Views ["Presentation Views"]
        PACView["PACGameplayView (arcade.View)"]
    end

    subgraph Presentation_Coordinators ["Presentation Coordinators"]
        SceneCoord["SceneTransitionCoordinator"]
        AudioCoord["GameplayAudioCoordinator"]
        SaveLoadCoord["SaveLoadCoordinator"]
        InteractCoord["InteractionCoordinator"]
    end

    subgraph Core_Subsystems ["Core / Domain Subsystems (Headless)"]
        SceneMgr["SceneManager"]
        AudioDrv["AudioDriver"]
        SaveMgr["SaveGameManager"]
        InkRun["InkRunner"]
        InvMgr["InventoryManager"]
    end

    PACView --> SceneCoord
    PACView --> AudioCoord
    PACView --> SaveLoadCoord
    PACView --> InteractCoord

    SceneCoord --> SceneMgr
    SceneCoord --> InkRun
    AudioCoord --> AudioDrv
    SaveLoadCoord --> SaveMgr
    SaveLoadCoord --> InvMgr
    InteractCoord --> InkRun
```

---

### 2. Game Command Pattern (`src/pacframework/presentation/commands/`)
Um Aktionen vollständig von der UI-Technologie (`arcade.Section`, `arcade.gui`, Hotkeys, Menübars) zu entkoppeln, führen wir das **Command Pattern** ein:

- **`GameCommand` (Protocol in `base.py`):**
  ```python
  class GameCommand(Protocol):
      def execute(self, *, context: CommandContext) -> None:
          ...
  ```
- **`CommandContext` (Data-Container in `base.py`):**
  Stellt dem Command die notwendigen Referenzen bereit (z. B. `view`, `scene_coordinator`, `save_load_coordinator`, etc.), ohne dass Trigger-UI-Elemente diese Details kennen müssen.
- **`CommandDispatcher` (`dispatcher.py`):**
  Nimmt Commands entgegen und führt sie synchron oder entkoppelt aus:
  ```python
  dispatcher.dispatch(command=SaveGameCommand(slot=1))
  ```
- **Fester Katalog der Standard-Commands:**
  1. **Szenen- und Welten-Navigation (`scene_commands.py`):**
     - `ChangeSceneCommand(target_scene: str, player_pos: Point | None = None)`: Führt Szenenwechsel aus, setzt Kameraschranken, Spawnpunkt und triggert Eingangs-Cutscenes.
  2. **Spielstand & Persistenz (`save_load_commands.py`):**
     - `SaveGameCommand(slot_id: str = "quicksave")`: Erstellt Thumbnail, serialisiert State und persistiert in Slot.
     - `LoadGameCommand(slot_id: str = "quicksave")`: Lädt State und stellt Szene, Spieler, Inventar und Story-Variablen wieder her.
     - `OpenSaveDialogCommand()`: Öffnet den modalen Speichern-Dialog.
     - `OpenLoadDialogCommand()`: Öffnet den modalen Laden-Dialog.
     - `CloseModalDialogCommand()`: Schließt das aktive modale Fenster (Save/Load, Pause etc.) vom Focus-Stack.
  3. **Spielsteuerung & Lifecycle (`gameplay_control_commands.py`):**
     - `TogglePauseCommand()`: Schaltet Pause-Status und modales Pause-Overlay um (inkl. Audio-Mute/Unmute).
     - `ToggleFullscreenCommand()`: Schaltet Vollbildmodus um und rejustiert Viewports/Kameras.
     - `QuitGameCommand(confirm: bool = False)`: Schließt das Fenster oder wechselt ins Hauptmenü.

```mermaid
sequenceDiagram
    participant UI as UI Button / Key / Menu (arcade.gui or Section)
    participant Dispatcher as CommandDispatcher
    participant Command as GameCommand (e.g. SaveGameCommand)
    participant Coord as Coordinator (e.g. SaveLoadCoordinator)
    participant Core as Core Subsystem (e.g. SaveGameManager)

    UI->>Dispatcher: dispatch(command=SaveGameCommand(slot_id="slot_1"))
    Dispatcher->>Command: execute(context=context)
    Command->>Coord: save_game(slot_id="slot_1")
    Coord->>Core: save_slot(slot_id="slot_1", data=...)
    Coord-->>UI: Rückmeldung / Modal-Aktualisierung
```

---

## Consequences

### Positive
- **Drastische Reduzierung der Dateigröße & Token-Effizienz:** `gameplay_view.py` schrumpft von >1.000 Zeilen auf ca. 300 Zeilen. Jeder Coordinator bleibt kompakt (< 250 Zeilen) und erfüllt das Single Responsibility Principle.
- **Austauschbare UI (`arcade.gui`-Ready):** Egal ob ein Button aus `arcade.gui.UIFlatButton`, ein Menü-Klick oder ein Tastenkürzel (`ESC`/`P`) ausgelöst wird – das UI erzeugt lediglich einen `GameCommand`.
- **Hervorragende Testbarkeit:** Coordinators und Commands können isoliert mit Mocks getestet werden, ohne die gesamte `PACGameplayView` instanziieren zu müssen.
- **Konsistente Schichtentrennung:** Klare Einhaltung von `ARC-LAY` (Core bleibt headless; Presentation kapselt Arcade-Orchestrierung).

### Negative / Trade-offs
- **Mehr Dateien:** Erhöht die Anzahl an Dateien in `src/pacframework/presentation/` (4 Coordinators + Command-Package).
- **Indirektion:** Aufrufe laufen über Commands und Coordinators, anstatt direkt als Methoden auf `self` zu liegen. Dieser Trade-off wird jedoch durch die gewonnene Modularität und Wartbarkeit mehr als gerechtfertigt.
