---
id: DOC-SCENE-EDITOR-ECOSYSTEM
title: Visual Scene Editor & LPC Sprite Creator Concept
type: architecture
status: draft
description: Feature concept, architecture breakdown, package structure, layer access rules, release phases, and priority roadmap for the Arcade-native Visual Scene Editor and LPC Sprite Creator.
tags: [concept, scene-editor, lpc-sprite-creator, arcade, cli, debug-mode, visual-editing, package-architecture]
---

# Visual Scene Editor & LPC Sprite Creator (Concept & Roadmap)

Dieses Dokument erfasst die Konzeption, architektonische Strukturierung, Release-Phasen und Prioritätenliste für den integrierten **Visual Scene Editor** (inkl. interaktivem Debug-Modus) und den **LPC Sprite Creator** auf Basis der PACFramework- und Arcade-Architektur.

---

## 1. Vision & Kernziele

Die Erstellung von Szenen (`room_*.yaml`) und Spielcharakteren erfolgt aktuell überwiegend manuell über Text-Editoren und CLI-Skripte. Dies führt zu Reibungsverlusten beim Ausmessen von Koordinaten (Walkboxen, Hotspot-Polygonen, Entrances, Waypoints) und beim Testen szenenspezifischer Story-Zustände.

**Ziele:**
1. **Top-Level Package Isolation:** Der gesamte Editor- und Creator-Code wird in einem eigenständigen Top-Level-Package `src/pacframework/editor/` gekapselt.
2. **Strikte Einweg-Abhängigkeit (No Upstream Leak):** Keine anderen Framework-Packages (`core`, `presentation`, `rendering`, `testing`) oder Game-Packages dürfen jemals `pacframework.editor` importieren. Einzige Ausnahme ist die CLI (`src/pacframework/cli/`), welche die Editor-Views instanziiert und startet.
3. **CLI-Integration:** Direkter Start über die Framework-CLI (`pac editor scene [path]` / `pac editor sprite`).
4. **Arcade GUI System for Editor UI:** Standardized use of `arcade.gui` (`arcade.gui.UIManager`, `UIBoxLayout`, `UIAnchorLayout`, `UIInputText`, `UIFlatButton`, and custom composite `UIWidget` components) for all editor toolbars, dialogs, inspectors, and trees. Unlike the in-game UI (which follows retro adventure pixel conventions), the editor operates as an interactive developer tool with native focus, text caret, hover states, and widget tree event routing. No external frameworks (Tkinter/Qt) are used.
5. **Zwei-Wege-Bearbeitung (YAML-Tree & Visual Viewport):**
   - Struktureller Tree-/Property-Editor für Komponenten, Metadaten und Registry-Extensions.
   - Direkte Manipulation im Screen-Viewport via Point & Click, Rubber-Band/Box-Select und Vertex-Dragging für Polygone und Punkte.
6. **Live-Debug- & Test-Modus (Headless HUD):**
   - Direktes Ausführen der Szene im Editor-Fenster mit Live-Gameplay-Steuerung.
   - **Wichtig:** Im Debug/Run-Modus sind UI-Menüleisten und das Standard-Inventar-HUD ausgeblendet (reine Szenen- und Interaktionsfokussierung).
   - Injektion von Test-Zuständen (Ink-Story-Variablen, Inventar-Items, aktives Hand-Item, frei wählbarer Startpunkt).
7. **Integrierter LPC Sprite Creator:**
   - Visuelle Zusammenstellung von LPC-Charakteren (Body, Hair, Clothes, Equipment) auf Basis konfigurierbarer Asset-Bibliotheken (Default: `localtools/lpc-spritesheets`).
   - Live-Animation-Preview (Walk, Idle, Combat) mit Export von finaler PNG-Spritesheet und Manifest.

---

## 2. Package-Architektur & Zugriffsregeln (`src/pacframework/editor/`)

### 2.1 Modul- und Subpackage-Struktur

```
src/pacframework/editor/
├── __init__.py
├── views/                  # Arcade View Schicht (Top-Level Editor-Screens)
│   ├── __init__.py
│   ├── base_editor_view.py # Gemeinsame Basisklasse für Editor-Views
│   ├── scene_editor_view.py# Haupt-View: Szenen-Editor (Tree + Viewport)
│   ├── scene_debug_view.py # Debug-Gameplay-View (ohne Menü/Inventar-HUD)
│   └── sprite_creator_view.py # Standalone/Embedded LPC Sprite Creator View
├── canvas/                 # Viewport-Rendering & Interaktions-Gizmos
│   ├── __init__.py
│   ├── viewport_camera.py  # Panning, Zooming, Koordinatentransformation (Screen <-> Scene)
│   ├── gizmos/             # Geometrische Manipulatoren (Walkbox, Hotspot, Entrances)
│   │   ├── base_gizmo.py
│   │   ├── walkbox_gizmo.py
│   │   ├── hotspot_gizmo.py
│   │   └── waypoint_gizmo.py
│   ├── overlays/           # Hilfslinien- & Filter-Manager
│   │   ├── filter_manager.py
│   │   └── grid_overlay.py
│   └── interaction/        # Point-and-Click, Rubber-Band, Vertex-Selection
│       ├── selection_tool.py
│       └── rubber_band.py
├── ui/                     # Arcade GUI Widgets (Tree, Property Inspector, Toolbar)
│   ├── __init__.py
│   ├── tree/               # Hierarchische Baumdarstellung der YAML-Knoten
│   │   ├── scene_tree_widget.py
│   │   └── tree_node.py
│   ├── inspector/          # Dynamische Property-Editoren
│   │   ├── property_panel.py
│   │   └── field_editors.py
│   ├── debug_panel/        # State-Injektions-Dialoge (Ink Flags, Items)
│   │   ├── state_injection_dialog.py
│   │   └── inventory_selector.py
│   └── toolbar/            # Toolbars für Tools, Hilfslinien-Filter & Mode-Switch
│       └── editor_toolbar.py
├── sprite_creator/         # LPC Generator & Browser Subsystem
│   ├── __init__.py
│   ├── asset_catalog.py    # Indizierung & Suche in localtools/lpc-spritesheets
│   ├── layer_stack.py      # LPC Layer-Regeln (Z-Index, Farben, Paletten)
│   ├── preview_player.py   # Arcade-Animation-Player für zusammengestellte Sprites
│   └── exporter.py         # Pipeline-Aufruf (PNG-Generierung + Manifest-YAML)
├── state/                  # Editor-interner Zustand, Undo/Redo & Serialisierung
│   ├── __init__.py
│   ├── editor_context.py   # Aktuell geladene Szene, Selektionszustand, Snapshot
│   ├── history_manager.py  # Undo/Redo Transaktions-Stack
│   └── yaml_serializer.py  # Robuster YAML Reader/Writer (Flow-Format [<x>, <y>])
```

---

### 2.2 Strikte Layer- und Zugriffsregeln

```
                  ┌───────────────────────────────┐
                  │    CLI Layer (pacframework.cli)│
                  └───────────────┬───────────────┘
                                  │ starts/invokes
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Editor Layer (pacframework.editor)                                              │
│                                                                                 │
│  views/ ────────► canvas/ ──────► ui/ ──────► state/ ──────► sprite_creator/   │
│    │                 │             │            │                  │            │
└────┼─────────────────┼─────────────┼────────────┼──────────────────┼────────────┘
     │                 │             │            │                  │
     ▼ (darf importieren)            │            │                  │
┌────────────────────────────────────┴────────────┴──────────────────┴────────────┐
│ Framework Core, Presentation, Rendering & Registries                            │
│ (core.*, presentation.*, rendering.*, data schemas)                             │
└─────────────────────────────────────────────────────────────────────────────────┘
                                  ▲
                                  │ 🚫 STRIKT VERBOTEN
                                  │ (Niemand darf zurück auf editor.* importieren!)
```

#### Die 4 Kern-Architekturregeln:

1. **Isolation Rule (RULE-EDT-001):**
   - Kein Modul außerhalb von `pacframework.editor` (insbesondere weder `core`, `presentation`, `rendering`, noch `demo_game`) darf irgendetwas aus `pacframework.editor` importieren.
   - **Einzige Ausnahme:** Die CLI (`src/pacframework/cli/commands/editor.py`), die beim Aufruf von `pac editor ...` die entsprechende View initialisiert und dem `arcade.Window` übergibt.
   - *Automatisierte Absicherung:* Ein Compliance-Test in `tests/compliance/architecture/test_layers_dependencies.py` prüft statisch (AST), dass kein Nicht-Editor-Modul `pacframework.editor` importiert.

2. **Subpackage Hierarchy Rule (RULE-EDT-002):**
   - Innerhalb von `pacframework.editor` gilt eine klare Abhängigkeitshierarchie:
     - `views/` ist die Kompositions-Schicht (darf `canvas/`, `ui/`, `state/`, `sprite_creator/` verwenden).
     - `canvas/` (Rendering & Gizmos) darf auf `state/` zugreifen, um Daten zu lesen/schreiben, aber nicht auf `ui/` oder `views/`.
     - `ui/` (Widgets & Panels) darf auf `state/` zugreifen, um Properties anzuzeigen/zu manipulieren, aber nicht auf `views/`.
     - `state/` ist die Domäne des Editors (hält den Zustand und serialisiert YAML); sie kennt weder Widgets noch Views.
     - `sprite_creator/` ist in sich geschlossen; sie importiert keine Scene-Widgets oder Scene-Gizmos.

3. **Debug / Run View Isolation (RULE-EDT-003):**
   - Die `scene_debug_view.py` leitet von `PACGameplayView` ab oder instanziiert sie mit einem dedizierten `HUDVisibilityController`, bei dem das Menü-Overlay und die `InventoryBar` deaktiviert bzw. unsichtbar geschaltet sind (`inventory_visible=False`, `menu_button_visible=False`).
   - Ein dediziertes Editor-Debug-Overlay (z. B. Tastenkürzel `Esc` oder Button zum Zurückkehren in den Edit-Mode, FPS, aktuelle Story-Flags) ersetzt die Standard-Spiel-Menüs.

4. **Framework API Reuse Rule (RULE-EDT-004):**
   - Der Editor erfindet keine parallelen Datenmodelle für Szenen, Walkboxen oder Hotspots. Er nutzt direkt die Canonical Models aus `pacframework.core.scene.models`, `pacframework.core.navigation.geometry` und die Komponenten-Registries.

---

## 3. Detail-Funktionsbereiche

### 3.1 Visual Scene Editor

#### A. Viewport & Canvas Manipulation
- **Visual Gizmos & Handles:**
  - **Walkbox:** Visualisierung des Polygons mit interaktiven Stützpunkten (Vertex Move, Add Point per Click, Delete Point).
  - **Hotspot-Polygone:** Farbcodierte Markierungen mit Name/ID-Label; Verschieben und Ziehen von Begrenzungsboxen/Eckpunkten.
  - **Startpunkte & Entrances:** Visuelle Marker mit Blickrichtungs-Indikator (Pfeil) und Walk-to-Zielen.
  - **Patrouillen & Waypoints:** Pfadlinien zwischen Waypoints für statische und animierte Scenery-Objekte.
- **Rubber-Band & Point-and-Click:**
  - Aufziehen von Rechtecken (Drawbox / Hotspot-Boundingbox).
  - Klick-Auswahl im Screen selektiert das zugehörige Element direkt im Tree.
- **Hilfslinien- & Filter-Manager (Overlay Layers):**
  - Umschaltbare Sichtbarkeit (Checkboxes/Toggles) für: Walkbox, Hotspots, Entrances, Scenery-Drawboxen, Parallax-Layer-Ebenen, Textur-Gitter/Grid.
  - Modus: *Fokussierte Ansicht* (nur das im Tree selektierte Element rendert Edit-Handles; restliche Elemente verbleiben als dezente Hilfslinien).

#### B. Szenen-Konfig-Tree & Property-Editor
- **Hierarchische Baumanzeige:**
  - Root: Szene (`id`, `audio`, `scenery`, `player`, `hotspots`, `dialogue`).
  - Scenery-Liste (Background, Foreground, statische Objekte, animierte Sprites).
  - Hotspot-Liste mit Unterknoten für Actions (`look`, `use`, `talk`, Item-Interaktionen).
- **Dynamische Komponenten- & Registry-Erkennung:**
  - Auslesen des Pydantic-/Schema-Katalogs sowie registrierter Engine-Komponenten (Plugin-/Registry-System).
  - Hinzufügen neuer Elemente per Dropdown ("Add Scenery Object", "Add Hotspot", "Add Custom Component").
- **Echtzeit-Synchronisation & YAML-Serialisierung:**
  - Änderungen am Viewport aktualisieren den Baum; Eingaben im Baum aktualisieren die Viewport-Visualisierung.
  - Export/Speichern als formatkonformes YAML unter strikter Einhaltung der Flow-Sequenzen für 2D-Koordinaten (`[<x>, <y>]`).

#### C. In-Engine Debug- & Simulation-Mode (Headless HUD)
- **Schnellumschaltung (Edit Mode ↔ Play Mode):**
  - Ohne Neustart des Fensters kann per Hotkey (z. B. `F5` oder Play-Button) in den Testmodus geschaltet werden.
- **Deaktivierte Spiel-Overlays:**
  - Im Debug-Modus sind die Standard-Menü-Buttons und die Inventarleiste standardmäßig komplett ausgeblendet, um die volle Sicht auf die Szene und Interaktionen freizuhalten.
- **State-Mocking & Initial Context Setup:**
  - **Ink Story Flags:** Definition von Szenen-Variablen vor dem Teststart (z. B. `has_talked_to_old_man: true`, `door_unlocked: false`).
  - **Inventar-Zustand:** Schnellauswahl aus `items.json`, welche Gegenstände der Spieler im Rucksack trägt.
  - **Aktives Item:** Vorbelegung des in der Hand gehaltenen Items für spezifische Interaktionstests auf Hotspots.
  - **Spawn-Punkt:** Test-Start direkt am Cursor oder an einem ausgewählten Entrance.
- **Live-Inspektor während Play:**
  - Anzeige aktuell getriggerter Ink-Knoten, Hotspot-Hover-States und dynamischer Variablenänderungen.

#### D. UI Layout & Wireframe Mockup (Scene Editor Screen)

Das Editor-Fenster (Standard: 1280x720 oder skalierbar) teilt sich in vier Hauptbereiche auf:
1. **Top Menu / Toolbar:** Aktionen (Speichern, Undo/Redo, Play/Debug `F5`, Hilfslinien-Filter, Zoom/Reset).
2. **Left Panel (Scene Component Tree):** Hierarchische Baumansicht aller Szenen-Objekte mit Schnellsuche und `[ + Add Component ]`-Aktionsmenü.
3. **Center Viewport (Interactive Canvas):** Arcade-OpenGL-Canvas für die Szene mit Panning, Zooming, Gizmo-Handles und selektiertem Fokus.
4. **Right Panel (Property Inspector):** Dynamisches Formular zur Bearbeitung der Felder des aktuell im Tree/Viewport selektierten Objekts.
5. **Bottom Status Bar:** Mauskoordinaten (Screen & Scene/World), Zoom-Faktor, Schema-Validierungsstatus, Dirty-Flag.

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ [💾 Save] [↩ Undo] [↪ Redo] │ [▶ Run Debug (F5)] │ Overlays: [x] Walkbox [x] Hotspots [ ] Grid │ 🔍 100% │
├──────────────────────────┬─────────────────────────────────────────────────┬───────────────────────────┤
│ 🌲 SCENE COMPONENTS      │ 🎨 SCENE VIEWPORT (Interactive Canvas)          │ 🛠️ PROPERTY INSPECTOR     │
├──────────────────────────┼─────────────────────────────────────────────────┼───────────────────────────┤
│ 🔍 Filter components...  │                                                 │ Type: Hotspot             │
│                          │  ┌───────────────┐                              │ ID: door                  │
│ ▼ 🏠 room_street         │  │ Foreground FG │                              │ Name: street.door.name    │
│   ► 🎵 Audio (2)         │  └───────────────┘                              │                           │
│   ▼ 🖼️ Scenery           │               [Entrance: alley]                 │ Walk-To: [472, 120] [🎯]  │
│       lantern_1 (static) │                                                 │                           │
│       lantern_2 (static) │     ┌────────────────────────┐                  │ Polygon Vertices: (4)     │
│       old_man (patrol)   │     │  *Hotspot: door* [■]   │ (Selected)       │  #0: [480,  70]           │
│       bat (ellipse)      │     │  (Gizmo Box Handles)   │                  │  #1: [544,  70]           │
│   ▼ 🚶 Player Setup      │     └────────────────────────┘                  │  #2: [544, 190]           │
│     • Start: [540, 50]   │                                                 │  #3: [480, 190]           │
│     • Walkbox (8 points) │  .....................................          │  [ + Add Vertex ]         │
│     ► Entrances (3)      │  :   Walkbox Polygon (Interactive)   :          │                           │
│   ▼ 📦 Hotspots (4)      │  :   o──────o─────────────o          :          │ Actions:                  │
│     • door [ACTIVE]      │  :   │                    │          :          │  look: street.door.look   │
│     • old_man            │  :   o────────────────────o          :          │  use:  ink:enter_door     │
│     • gem_ring           │  :...................................:          │  + Add Action Event       │
│                          │                                                 │                           │
│ ──────────────────────── │  Cursor: (x: 512, y: 120) [Drag Handle]         │ ───────────────────────── │
│ [ ➕ Add Component ▾ ]   │                                                 │ [ 🗑️ Delete Component ]   │
├──────────────────────────┴─────────────────────────────────────────────────┴───────────────────────────┤
│ Scene: demo_game/assets/data/scenes/room_street.yaml │ World Pos: [512, 120] │ Schema: VALID (✓) │ MODIFIED (*) │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

##### Interaktionsfluss im Mockup:
- **Klick auf `[ ➕ Add Component ▾ ]`:** Öffnet ein Popover-Menü basierend auf den registrierten Schemas:
  - `Scenery -> Static Object`
  - `Scenery -> Animated Sprite (LPC / Sheet)`
  - `Interaction -> Hotspot`
  - `Player -> Entrance`
  - `Audio -> Music / Ambience Track`
  - `Custom -> Registered Extension Components`
- **Klick im Viewport:** Selektiert z. B. den Tür-Hotspot direkt im Canvas. Sofort springt der Tree links auf den Knoten `door` und der Inspector rechts zeigt dessen Walk-to-Koordinaten, Eckpunkte und Aktions-Bindings an.
- **Punkt-Manipulation im Canvas:** Das Ziehen eines Vertex-Handles im Viewport aktualisiert synchron die Koordinatenwerte in der Tabelle des Property-Inspectors und setzt das Dirty-Flag `(*)`.
- **Taste `F5`:** Schaltet direkt in den `SceneDebugView` um: Tree und Inspector gleiten zur Seite / blenden aus, HUD bleibt minimal (headless), und der Spieler lässt sich sofort mit der Maus im Walkbox-Polygon steuern.

---

### 3.2 LPC Sprite Creator

#### A. Asset-Browser & Intelligente Suche
- Durchsuchen des lokalen Katalogs (`localtools/lpc-spritesheets` konfigurierbar über `game_config.json`):
  - Filterung nach Kategorien (Body, Hair, Torso, Legs, Feet, Weapons, Hat/Helmet).
  - Textsuche nach Namen, Stilen und Farben.
  - Kompatibilitäts- und Gender-Prüfung (Male / Female / Universal).

#### B. Layer-Stack-Manager
- Verwaltung der Ebenen-Reihenfolge gemäß LPC-Standard (Shadow ➔ Body ➔ Head/Eyes ➔ Legs ➔ Torso ➔ Hair ➔ Weapons/Shield).
- Farbvarianten-Auswahl (Paletten-Tausch oder getönte Layer).
- Layer-Sichtbarkeit ein-/ausblenden und Randomize-Funktion für schnelle NPC-Prototypen.

#### C. Live-Vorschau & Animation-Player
- Echtzeit-Rendering der zusammengesetzten Textur in Arcade.
- Umschaltbare Animationen:
  - Walk (4 Richtungen)
  - Idle / Wait
  - Combat / Slash / Spellcast
  - Sit / Emote
- Regulierbare Animations-Geschwindigkeit (FPS-Slider).

#### D. Export-Pipeline
- Generierung der finalen PNG-Spritesheet via `build_lpc_character.py` / `lpcg-build`.
- Automatisches Erzeugen der Sprite-Manifest-YAML/JSON für die PACFramework-Animation-Engine.
- Speichern im Projektverzeichnis (`assets/sprites/<character_id>/`).

---

## 4. Phasenplanung & Release-Roadmap

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Phase 1: MVP Editor Core (CLI, Basic Viewport, Hotspots/Walkbox Gizmos) [x] │
├─────────────────────────────────────────────────────────────────────────────┤
│ Phase 2: In-Engine Debug Mode & State Mocks (Headless HUD, Undo/Redo)   [x] │
├─────────────────────────────────────────────────────────────────────────────┤
│ Phase 3: Project Root Context & Scene Selection / Scene Switcher Dialog [x] │
├─────────────────────────────────────────────────────────────────────────────┤
│ Phase 4A: Main UI Shell, Docked Component Tree & Property Inspector Frame   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Phase 4B: Two-Way YAML Editing, Dynamic Registries & Component Mutation     │
├─────────────────────────────────────────────────────────────────────────────┤
│ Phase 5: LPC Sprite Creator Integration (Layer Stack, Preview & Export)     │
├─────────────────────────────────────────────────────────────────────────────┤
│ Phase 6: Polish, Ergonomie & Erweiterte Visualisierung                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

### Phase 1: Foundation & Visual Canvas Editor (MVP) [COMPLETED]
*Fokus: CLI-Einstiegspunkt, Package-Grundgerüst (`pacframework.editor`), Laden/Darstellen einer Szene, geometrisches Bearbeiten der Walkbox und Hotspots.*

| Priorität | Feature / Komponente | Beschreibung |
|---|---|---|
| **P1** | Subpackage-Gerüst & Compliance | Aufsetzen von `src/pacframework/editor/` und Compliance-Test für strikte Isolation (kein Import von außen). |
| **P1** | CLI Command `pac editor scene` | Startet das Editor-Fenster mit `--scene <path>` oder leerem Workspace. |
| **P1** | Arcade Viewport Canvas | Scrollbarer/zoombarer Arbeitsbereich mit Panning, Zooming und Parallax-Layer-Darstellung. |
| **P1** | Walkbox Visual Gizmo | Darstellung des Walkbox-Polygons; Verschieben von Vertices via Drag & Drop; Hinzufügen/Löschen von Punkten. |
| **P1** | Hotspot Gizmo & Bounding Rect | Auswahl von Hotspots; Verschieben und Aufziehen (Rubber-Band) von Rechtecken/Polygonen. |
| **P2** | YAML Serialization Core | Speichern der Szene in gültiges Schema unter Wahrung der `[<x>, <y>]`-Flow-Sequenzen. |
| **P2** | Entrances & Start Point Gizmo | Visuelles Setzen von `start_point` und Entrances inkl. Richtungsvektor. |
| **P3** | Hilfslinien- & Filter-Toggle | Ein-/Ausblenden von Walkbox, Hotspot-Labels und Scenery-Kollisionen. |

---

### Phase 2: In-Engine Debug-Modus & State Injection [COMPLETED]
*Fokus: Direkte Testbarkeit der editierten Szene ohne Neustart, mit gezielten Game-States und ausgeblendetem Menü/Inventar-HUD.*

| Priorität | Feature / Komponente | Beschreibung |
|---|---|---|
| **P1** | Mode-Switcher (Edit ↔ Play) | Nahtloser Wechsel zwischen Editier-Modus und interaktivem Debug-Gameplay via `F5` / Play-Button. |
| **P1** | Headless-HUD-Modus | Automatisches Verbergen von Menü-Leiste und Inventar-Overlay im Debug-Run, um den Fokus auf Szene & Hotspots zu legen. |
| **P1** | Ink Variable Mock Setup | UI-Panel zur Vorgabe von Story-Flags (z. B. `door_unlocked = true`) vor Teststart. |
| **P1** | Inventar-Injektor | Auswahl von Items aus der Item-Datenbank; Bestimmen des aktiven Hand-Items. |
| **P2** | Quick Spawn-at-Cursor | Ermöglicht es, den Spieler an beliebiger Stelle der Walkbox starten zu lassen. |
| **P2** | Reset-State Button | Setzt die Szene nach dem Testlauf exakt auf den Zustand vor dem Play-Start zurück. |
| **P2** | Undo / Redo Command History | Transaktionssicheres Rückgängigmachen von Viewport- und Kontextänderungen (`Ctrl+Z`, `Ctrl+Y`). |
| **P3** | Live State HUD | Einblendbares Overlay während des Debug-Gameplays (aktuelle Flags, gelaufene ActionLists). |

---

### Phase 3: Project Root Context & Scene Selection / Scene Switcher Dialog
*Fokus: Robuste Projekt- und Asset-Auflösung über ein definiertes Spielprojekt-Verzeichnis, interaktive Szenenauswahl beim Start und dynamischer Szenenwechsel im Editor.*

| Priorität | Feature / Komponente | Beschreibung |
|---|---|---|
| **P1** | Project Root CLI Option (`--project / -d`) | CLI-Parameter zur Angabe des Spielprojekt-Ordners (Default: aktuelles Arbeitsverzeichnis `.`). Automatische Erkennung von `game_config.yaml` und Asset-Pfade. |
| **P1** | Project Asset & Simulation Alignment | Auflösung aller Audio-, Grafik-, Sprite-Manifest- und Item-Pfade im `DebugSimulationLauncher` relativ zum erkannten Projekt-Root statt relativ zum Szenenordner oder Framework-Root. |
| **P1** | Scene Picker Modal Dialog (Start & Switch) | Arcade-UI-Dialog mit Liste aller im Projektverzeichnis gefundenen Szenen (`*.yaml` / `*.json`) und Schnellsuche/Filterfeld. |
| **P1** | In-Editor Scene Switcher (`Ctrl+O`) | Ermöglicht den Szenenwechsel direkt im geöffneten Editor über den Scene Picker Dialog inkl. Prüfung auf ungespeicherte Änderungen (`dirty`-Flag-Check). |
| **P2** | Default Startup Scene Detection | Wenn kein `--path` angegeben ist, öffnet sich der Scene Picker Dialog oder lädt direkt die in `game_config.yaml` definierte `starting_scene`. |

---

### Phase 4: Komponenten-Tree & Dynamic Registry Integration
*Fokus: Vollständige YAML-Abbildung, generische Komponenten-Bearbeitung und Registry-Unterstützung.*

| Priorität | Feature / Komponente | Beschreibung |
|---|---|---|
| **P1** | Arcade Scene Tree Widget | Baumansicht der Szenen-Struktur (Scenery, Entities, Hotspots, Audio). |
| **P1** | Property Inspector Panel | Editieren von String-, Float-, Boolean- und Enum-Feldern des selektierten Elements. |
| **P1** | Bidirektionale Selektion | Klick im Baum fokussiert Viewport-Gizmo; Klick im Viewport markiert Baumknoten. |
| **P2** | Registry Component Loader | Dynamisches Laden benutzerdefinierter Komponenten aus den Engine-Registries. |
| **P2** | Add/Remove Node Dialogs | Kontextmenüs ("Add Animated Sprite", "Add Static Image", "Delete Hotspot"). |
| **P3** | Scenery Movement Waypoint Editor | Visuelle Pfadbearbeitung für Patrouillen (`waypoints`) und Ellipsen (`center`, `radius`). |

---

### Phase 5: LPC Sprite Creator
*Fokus: Visuelle Charaktererstellung und Asset-Generierung auf Basis von LPC.*

| Priorität | Feature / Komponente | Beschreibung |
|---|---|---|
| **P1** | CLI Command `pac editor sprite` | Startet den Standalone Sprite Creator oder öffnet ihn aus dem Szeneneditor. |
| **P1** | Layer-Browser & Asset-Suche | Durchsucht konfigurierbaren LPC-Pfad (Default: `localtools/lpc-spritesheets`) mit Kategorien- und Volltextsuche. |
| **P1** | Layer-Stack Ordering | Drag & Drop / Reordering der Ebenen (Shadow bis Weapon) mit Validierung. |
| **P1** | Live Animation Preview | 4-Richtungs-Walkcycle und Idle-Preview mit Geschwindigkeitsregler. |
| **P2** | PNG & Manifest Export Pipeline | Anbindung an `build_lpc_character.py` / `lpcg-build` und Erzeugung der Manifest-YAML. |
| **P2** | Randomize NPC Generator | Würfelt plausible Layer-Kombinationen für schnelle Hintergrund-Charaktere aus. |
| **P3** | Direct Insertion into Active Scene | Platziert neu erstellte Sprites direkt als Scenery-Sprite in die geöffnete Szene. |

---

### Phase 6: Ergonomie, Polish & Produktivität
*Fokus: Maximale Benutzerfreundlichkeit und Absicherung gegen Datenverlust.*

| Priorität | Feature / Komponente | Beschreibung |
|---|---|---|
| **P1** | Multi-Selection & Alignment | Mehrfachauswahl von Punkten oder Objekten mit Ausrichtungs-Tools (Snap to Grid). |
| **P2** | Visual Audio Emitter & Volume Radius | Kreisförmige Gizmos für zonierte Soundeffekte und Ambience. |
| **P2** | Scene Validation Status Bar | Live-Validierung gegen `data/schemas/scene.schema.json` mit optischer Warnanzeige bei Fehlern. |
| **P3** | Preset-Bibliothek für Hotspots | Vorlagen für Standard-Hotspots (Türen, Ausgänge, Dialog-NPCs, Item-Pickups). |

---

## 5. Beschlossene Architektur-Punkte & Rahmenbedingungen

1. **Top-Level Package `pacframework.editor`:** Vollständige Kapselung unter `src/pacframework/editor/`.
2. **Architektur-Isolation:** Keine anderen Framework-Module dürfen `pacframework.editor` referenzieren. Aufruf ausschließlich über `pacframework.cli`. Dies wird über einen automatisierten Compliance-Test in `tests/compliance/architecture/test_layers_dependencies.py` abgesichert.
3. **Debug-Mode HUD:** Standard-Menü und Inventarleiste werden im Debug/Run-Modus bewusst ausgeblendet; Fokus liegt ausschließlich auf Szene, Hotspot-Aktionen und Dialogen.
4. **Project Root & Asset Resolution:** Der Editor operiert über einen expliziten oder automatisch erkannten Spielprojekt-Pfad (`--project`), sodass Asset-Konfigurationen, Pfade und Szenen relativ zum Zielspiel aufgelöst werden.
5. **Window-Management:** Umsetzung als Arcade-Views (`SceneEditorView`, `SceneDebugView`, `SpriteCreatorView`) innerhalb eines einzigen Engine-Fensters; Umschaltung erfolgt nahtlos ohne OpenGL-Kontextverlust.
6. **LPC Asset Repository Lokalisierung:** Konfigurierbar über die Game-Konfiguration mit Standard-Fallback auf `localtools/lpc-spritesheets`.
