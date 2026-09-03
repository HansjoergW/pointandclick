---
id: DOC-POINT & CLICK ADVENTURE TOOL ECOSYSTEM
title: Point & Click Adventure Tool Ecosystem
type: general
status: approved
description: Documentation document for Point & Click Adventure Tool Ecosystem.
tags: [documentation, Point & Click Adventure Tool Ecosystem]
---

# Point & Click Adventure Tool Ecosystem

> Quelle: [Gemini Chat](https://gemini.google.com/app/743a016df7a442b8)

---

## User Prompt: Übersicht Tool Ökosystem

Ich benötige zuerst mal eine Übersicht über alle Arten von Tools, Anleitungen, Libraries, usw. die ich dazu benötige. Einige Punkte, als Beispiel. Nicht vollständig:

- **Aufbau Steuerung / "SpielFeld"** — Was für Frameworks/Libraries (am liebsten in Python) gibt es dafür? Man muss die Welt mit verschiedenen Screens aufbauen können, Animierte Figuren müssen sich dabei auf definierten Pfaden bewegen können. Eine Figur muss von einem Spieler kontrolliert werden können. Der Screen muss sich in mehreren Ebenen aufbauen, um einen 3-D Effekt erzielen zu können. usw.
- **Animation** — Figuren müssen animiert werden können, eine Figur muss dabei verschiedene Animationssequenzen haben können. z.B. läuft nach rechts, oder links, nach oben oder unten, springt, duckt sich, spricht, wartet, etc. die mögliche "Sequenz" ist dabei von den möglichen "Bewegungs Pfaden" auf dem aktuellen Screen abhängig
  - Was für opensource Ressourcen gibt es für animierte Figuren
  - Wie können automatisiert Animationen erstellt werden
  - Wie können Animationen getestet werden
- **Sound Effekte**
  - Integration von Soundeffekten, die an Animationen hängen
  - Integration von Soundeffekten, die an Aktionen auf dem aktuellen Spielfeld basieren
  - Hintergrundmusik
- **Story/Geschichte/Status**
  - Wie lässt sich die Geschichte als Definition ablegen?
  - Was passiert wann, was für Rätsel müssen gelöst werden um einen Schritt weiter zu kommen
  - Was für Aktionen haben welchen Einfluss
  - Wo können welche Gegenstände verwendet werden
  - Inventory Management
  - Möglichkeiten der Aktionen
  - Es wird eine Art Editor für so etwas benötigt
- **Glossar** aufbauen, vermutlich am besten auf Englisch, um mich selbst und den Agenten nicht zu verwirren

> Wichtig ist auch, dass alles **AI/Agenten optimiert** sein sollte. Möglichst viel soll automatisch gemacht werden können. Ich selbst programmiere seit über 40 Jahren, kann also Code schreiben, oder Implementierungen beurteilen.

---

## Response: Systematischer Überblick

Bei Point & Click-Adventures (P&C) geht es im Kern um **State Machines**, **Event-Handling**, **Pfadfindung (A*)**, **Z-Sorting** für Tiefenwirkung und **Parsing/Visualisierung von Story-Graphen**. Dass das Gesamtsystem Agenten- und KI-optimiert sein soll, ist ein brillanter Ansatz: Agenten arbeiten am besten auf strukturierten Textformaten (JSON, YAML, DSLs) und headless testbaren Modulen.

### 1. Das Gesamt-Ökosystem im Überblick

Ein modernes P&C-Adventure-System besteht aus fünf Hauptkomponenten:

```
[ Story & World Definition ] (YAML/JSON / Custom DSL)
        │
        ▼
[ Engine & Runtime ] ────────► [ Media Pipeline / Assets ]
 (Python Engine,               (Sprite-Sheets, Sounds,
  Z-Sorting, Pathfinding)       Aseprite Files)
        │
        ├──► [ Editor / Tooling ] (Visualisierung, Hotspot-Masken)
        │
        └──► [ Agent Automation Pipeline ] (Testing, Generation)
```

### 2. Detaillierte Tool-Matrix & Optionen

#### A. Steuerung, Spielfeld & Graphic Engine (Python Focus)

Das Spielfeld benötigt ein **Parallax-Scrolling** (Ebenen), **Walkboxes/Walkmaps** (begehbare Bereiche) und ein **Pathfinding-System** (z.B. A* auf Polygons oder NavMeshes).

| Option | Pro | Contra |
|---|---|---|
| **A1: arcade** (Empfohlen) | OpenGL unter der Haube, performant, sauberes Objektmodell, eingebaute Z-Order/Sprite-Listen | Kein fertiges P&C-Framework, Walkbox/A*-Logik muss selbst gebaut werden |
| **A2: Pygame-ce** (Community Edition) | Der Klassiker. Maximale Kontrolle über Low-Level-Render-Loops und Surface-Buffering | Fühlt sich bei komplexen Z-Sorting-Ebenen und Skalierungen schnell altmodisch an |
| **A3: Panda3D / Godot** | Godot: Fertige 2D-NavMeshes, Z-Index-Handling und AnimationTrees nativ gelöst | Schwergewichtiger, weniger Python-nativ |

#### B. Animation & Sprite-Handling

Sierra-Spiele nutzten Richtungs-Animations-Sets (Loopings für Walk-Cycles in 4 oder 8 Richtungen).

**Format & Quellen (Open Source):**
- **OpenGameArt.org / itch.io**: Große Bibliotheken für Pixelart-Charaktere
- **Aseprite**: Der De-facto-Standard für Pixel-Animationen. Hervorragende CLI für automatisierte Pipe-Verarbeitung (z.B. Erzeugen von Spritesheets)

**Automatisierte Erstellung (KI):**
- Sprite-Diffusions-Modelle (z.B. via Stable Diffusion + ControlNet): Generieren von Basis-Sprites
- **Spine / DragonBones**: Skelett-Animationen (spart Hunderte Einzelbilder)

**Testen von Animationen:**
- Headless Sprite-Tester: Ein Python-Tool, das Spritesheets einliest, Frames isoliert und per Tastendruck State-Transitions testet (Walk → Idle → Talk)

#### C. Sound-Integration

P&C-Spiele benötigen drei Audio-Schichten:

1. **SFX (Animation Trigger)**: Z.B. Schritt-Geräusch exakt bei Frame 3 und 7 einer Laufanimation
2. **Environment Sound**: Z.B. Meeresrauschen, gebunden an bestimmte Bildschirm-Zonen (Hotspots)
3. **BGM (Background Music)**: Nahtloses Loopen oder dynamisches Überblenden je nach Spielzustand

**Python-Tools**: `pygame.mixer` oder `miniaudio` (Python-Bindings). Für KI-Generierung: AudioLDM oder Suno/Udio.

#### D. Story, Welt-Definition & Inventar (AI/Agenten-optimiert)

KI-Agenten scheitern oft an visuellen GUI-Editoren, brillieren aber bei strukturierter Logik.

**Story-Formate:**
- **Ink (by Inkle) / ink-py**: Wahrscheinlich beste Open-Source-DSL für verzweigte Dialoge und Narrative State Machines
- **Custom JSON/YAML** (Engine-State): Deklaratives Format für Szenen

**Editor:**
- Text-to-Engine-Approach: VS Code mit JSON-Schema-Validierung oder ein minimalistisches Web-Dashboard (z.B. via NiceGUI oder Streamlit), um Walkboxes auf Hintergrundbildern einzuzeichnen

### 3. Glossar (Engine-Domain / Englisch)

| Term | Definition |
|---|---|
| **Walkbox / Walkmesh** | Defined polygonal areas or masks where characters are allowed to walk |
| **Hotspot** | Interactive areas on a background image that trigger events on interaction |
| **Z-Sorting / Parallax** | Layering technique where objects are drawn based on Y-position or layer index to create depth |
| **Verb Coin / Interaction Menu** | UI overlay allowing actions like *Look at*, *Pick up*, *Talk to*, *Use* |
| **Inventory State** | Global data structure tracking collected items and item-on-item / item-on-hotspot logic |
| **ActionList / Cutscene Queue** | Asynchronous execution queue for animations, dialogue, sounds, and camera moves |
| **Sprite-Sheet Manifest** | JSON/YAML file mapping animation states (e.g. `walk_left`) to frame coordinates |

### 4. Konkrete Empfehlung für die Kern-Architektur

1. **Framework**: Python + Arcade — Moderne OpenGL-Beschleunigung, sauber zu strukturieren
2. **Szenen-Definition** (JSON/YAML) — Szenen, Hotspots und Begehbarkeits-Masken rein textuell
3. **Logic & Dialogue**: Ink + ink-py — Variablen und Rätsel-Zustände zentral in Ink verwaltet
4. **Asset-Pipeline**: Aseprite CLI + Python Scripts — Agenten erzeugen JSON-Manifests, Scripts bauen Atlas-Grafiken

---

## User Prompt: Projektstruktur & MVP-Minispiel

Wie müsste das Entwicklungsprojekt aufgesetzt sein, um z.B. ein einfaches Beispiel umzusetzen? Ein "Minispiel" als Test für das ganze Ökosystem, welches aus 2-3 Screens besteht, einer Hauptfigur, die irgendwo einen Gegenstand findet und damit etwas auslösen kann:

- Talk to person → gibt Hint wo der Schlüssel ist
- Schlüssel dort suchen → und finden
- Schlüssel in Box oder Türe anwenden

---

## Response: Projektstruktur & MVP

### 1. Empfohlene Ordnerstruktur

```
game_root/
├── .agent/                  # AntiGravity Agent Instructions & Rules
│   ├── rules.md             # Architektur-Regeln für die KI
│   └── workflows/           # Automatisierte Agenten-Pipelines
├── assets/                  # Raw & Processed Assets
│   ├── backgrounds/         # PNGs für Räume (Layers: bg, foreground)
│   ├── sprites/             # Aseprite Source-Files & exportierte Sheets
│   └── audio/               # SFX & BGM (WAV/OGG)
├── data/                    # KI-lesbare Spieldaten
│   ├── schemas/             # JSON Schemas zur Validierung
│   │   ├── scene.schema.json
│   │   └── inventory.schema.json
│   ├── scenes/              # Raumbeschreibungen
│   │   ├── room_street.json
│   │   ├── room_alley.json
│   │   └── room_inside.json
│   └── items.json           # Globale Item-Datenbank
├── dialogue/                # Ink-Narrative
│   └── main_story.ink       # Skript für Dialoge & Rätsellogik
├── src/                     # Python Engine Core
│   ├── main.py              # Game Loop & Setup (Python Arcade)
│   ├── engine/
│   │   ├── scene_manager.py # Lädt JSON-Szenen & Layer
│   │   ├── pathfinding.py   # Polygon-Walkbox / A*
│   │   ├── animation.py     # Sprite-Sheet Renderer & Event-Trigger
│   │   ├── audio.py         # SFX/BGM Manager
│   │   └── ink_runner.py    # Bridge zu ink-py
│   └── tests/               # Headless Testing für Agenten
│       └── test_gameplay.py
├── requirements.txt         # arcade, ink-py, jsonschema
└── README.md
```

### 2. Kern-Komponenten für das "Schlüssel"-Minispiel

#### A. Narrative State Machine (`dialogue/main_story.ink`)

```ink
VAR knows_key_location = false
VAR has_key = false
VAR door_unlocked = false

=== npc_talk ===
{ not knows_key_location:
   Alter Mann: "Der Schlüssel? Ich habe gesehen, wie er in der Gasse neben der Mülltonne verloren wurde."
   ~ knows_key_location = true
- else:
   Alter Mann: "Hattest du schon Erfolg in der Gasse?"
}
-> END

=== search_alley ===
{ knows_key_location and not has_key:
   Du durchsuchst die Ecke... Gefunden! Ein rostiger Schlüssel liegt im Dreck.
   ~ has_key = true
   // Trigger Python Event: ADD_ITEM(key)
- else:
   Hier ist nichts Interessantes außer Unrat.
}
-> END

=== use_key_on_door ===
{ has_key:
   Das Schloss knackt laut. Die Tür ist offen!
   ~ door_unlocked = true
   // Trigger Python Event: CHANGE_SCENE(room_inside)
- else:
   Die Tür ist verschlossen. Du brauchst einen Schlüssel.
}
-> END
```

#### B. Szenen-Definition (`data/scenes/room_street.json`)

```json
{
  "id": "room_street",
  "background_image": "assets/backgrounds/street_bg.png",
  "foreground_image": "assets/backgrounds/street_fg.png",
  "walkbox": [
    [100, 50], [700, 50], [700, 200], [100, 200]
  ],
  "hotspots": [
    {
      "id": "old_man",
      "polygon": [[200, 100], [250, 100], [250, 250], [200, 250]],
      "actions": {
        "talk": "ink:npc_talk"
      }
    },
    {
      "id": "door",
      "polygon": [[600, 150], [680, 150], [680, 350], [600, 350]],
      "actions": {
        "look": "Die alte Holztür zur Taverne.",
        "use": "ink:use_key_on_door",
        "use_item_key": "ink:use_key_on_door"
      }
    },
    {
      "id": "exit_to_alley",
      "polygon": [[0, 50], [50, 50], [50, 200], [0, 200]],
      "actions": {
        "walk": "change_scene:room_alley"
      }
    }
  ]
}
```

#### C. Agentic Setup (`.agent/rules.md`)

```markdown
# Agent Directives for Point & Click Project

1. **Data Consistency**:
   - Always validate scene JSON files against `data/schemas/scene.schema.json` before finishing tasks.

2. **Ink Dialogue**:
   - Store all story progression, flags, and dialogue branching in `dialogue/main_story.ink`.
   - Do NOT hardcode dialogue text into Python files.

3. **Asset Pipeline**:
   - Spritesheets must follow the manifest standard in `data/schemas/sprite.schema.json`.
   - Use Aseprite CLI scripts located in `scripts/export_sprites.sh` for asset updates.
```

### 3. Test-Ablauf für das Minispiel (Iterativer Workflow)

1. **Setup Core Loop** in Python (`src/main.py`): Arcade-Fenster initialisieren, einfachen SceneManager implementieren, der JSON liest, Hinter-/Vordergrundbild rendert und Hotspots als unsichtbare Klick-Polygone lädt.

2. **Klick-Logik & Walkbox**: Klick auf begehbaren Bereich → Spieler-Sprite bewegt sich via A* entlang des Walkbox-Polygons. Klick auf Hotspot → Spieler läuft zum Hotspot, danach wird verknüpfte Action aufgerufen.

3. **Ink-Integration** (`src/engine/ink_runner.py`): ink-py einbinden. Bei Interaktion mit NPC wird `npc_talk` in Ink aufgerufen. Flag `knows_key_location` wechselt auf true.

4. **Item & Tür-Interaktion**: Raumwechsel zur Gasse → Klick auf Mülltonne → `search_alley` wird evaluiert → Item `key` wandert ins Inventory → Zurück zur Straße → Schlüssel auf `door` anwenden → `door_unlocked` wird true → Raumwechsel freigeschaltet.

### 4. Wie AntiGravity den Stack optimal ausnutzt

Durch die Trennung von **Engine** (Code), **Daten** (JSON) und **Narrativ** (Ink) kann der Agent autonom arbeiten:

- **Rätsel erweitern**: "Füge ein weiteres Rätsel in der Gasse ein" → Agent passt nur `main_story.ink` und `room_alley.json` an
- **Headless Testing**: Unit-Tests ohne Grafikausgabe prüfen, ob alle Rätsel-Pfade logisch auflösbar sind

---

## Directives for AntiGravity Agent

- **Primary Stack:** Python (Arcade), Ink (via ink-py), JSON (Data/Scenes)
- **Core Goal:** Keep logic separated from raw Python code. Store scene configurations in `data/scenes/` and narrative in `dialogue/`
- **Workflow:** When asked to implement new features, always update JSON Schemas, Ink files, or Python modules accordingly
