---
id: ARC-AUDIO
title: Audio and Sound Subsystem
type: architecture
status: approved
description: Architecture specification for the modular Audio and Sound Subsystem in pacframework.
tags: [architecture, subsystem, audio, sound, music, ambience, sfx]
---

# Subsystem: Audio and Sound

## 1. Überblick & Motivation

Das **Audio-Subsystem** bietet eine modulare, bus-basierte Sound- und Musik-Engine für `pacframework`:
- **Bus-/Kanalarchitektur:** 6 unabhängige Mixer-Busse (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`) mit individueller Lautstärke- und Mute-Steuerung.
- **Headless-Treiber-Abstraktion:** Saubere Entkopplung von `Arcade` / `Pyglet` via `AudioDriver`-Protokoll, wodurch automatisierte Tests (CI/Pytest) ohne Audio-Hardware ausgeführt werden können.
- **Dynamisches Crossfading & Fading:** Sanftes Ein- und Ausblenden sowie Überblenden bei Musiktiteln und Raum-Atmosphäre.
- **Audio Ducking:** Automatische Absenkung der Hintergrundmusik bei Sprachausgabe oder wichtigen Audio-Events.
- **Positionsabhängige Audio-Emitter (`AudioEmitterController`):** Statische und dynamische Emitter mit Entfernungsdämpfung (`linear`, `smoothstep`, `exponential`) bezogen auf die Spielerfigur sowie dynamischem Stereo-Panning bezogen auf die Kamera-Viewport-Mitte.
- **Deklarative Integration:** Direkte Definition von Musik, Ambiente und positionsbezogenen Emittern in Szenendateien (YAML/JSON) sowie Triggerung über Ink Story Tags (`# START_EMITTER`, `# STOP_EMITTER`) und Aktionssequenzen.

```mermaid
graph TD
    subgraph PresentationLayer["1. Presentation Layer & Game Loop"]
        GameplayView["PACGameplayView (on_update, scene lifecycle)"]
        UIElements["UI / Dialogs / Menus (Click Sounds)"]
    end

    subgraph CoreAudio["2. Audio Subsystem (core/audio/)"]
        AudioManager["AudioManager (play_music, play_ambience, play_sfx, update_emitters)"]
        AudioEmitter["AudioEmitterController (attenuation, stereo pan)"]
        AudioDriverProto["AudioDriver Protocol (play, stop, set_volume, set_pan)"]
        ArcadeDriver["ArcadeAudioDriver (Arcade/Pyglet)"]
        HeadlessDriver["HeadlessAudioDriver (Mock/Testing)"]
        AudioModels["Audio Models (AudioBus, ActiveTrack, AudioEmitterModel, AudioEmitterStateModel)"]
    end

    subgraph NarrativeAndScene["3. Declarative Scene & Narrative Engine"]
        SceneDef["Scene Definition (audio: music, ambience, emitters)"]
        InkRunner["InkRunner (# START_EMITTER, # STOP_EMITTER)"]
        Actions["Action Runner"]
    end

    GameplayView --> AudioManager
    UIElements --> AudioManager
    SceneDef --> GameplayView
    InkRunner --> AudioManager
    Actions --> AudioManager

    AudioManager --> AudioEmitter
    AudioManager --> AudioDriverProto
    AudioDriverProto --> ArcadeDriver
    AudioDriverProto --> HeadlessDriver
    AudioManager --> AudioModels
```

---

## 2. Modul- und Klassenstruktur

Das Subsystem gliedert sich in folgende Module unter `src/pacframework/core/audio/`:

```
src/pacframework/core/audio/
├── __init__.py          # Exporte (AudioManager, AudioEmitterController, AudioDriver, etc.)
├── models.py            # Pydantic-Modelle (AudioBus, ActiveTrack, AudioEmitterModel, AudioEmitterStateModel)
├── driver.py            # AudioDriver-Protokoll (mit set_pan), ArcadeAudioDriver & HeadlessAudioDriver
├── emitter.py           # AudioEmitterController mit calculate_attenuation und calculate_stereo_pan
└── audio_manager.py     # Zentraler AudioManager mit Bus-Mixing, Crossfading, Ducking & Emitter-Management
```

---

## 3. Bus-Hierarchie & Lautstärkeberechnung

Die effektive Ausgabelautstärke für jeden Kanal berechnet sich hierarchisch:

$$\text{Effective Volume} = \text{Master Effective} \times \text{Channel Effective} \times \text{Track Base} \times \text{Fade Factor} \times \text{Duck Multiplier}$$

Für Positional Audio Emitter gilt zusätzlich:

$$\text{Emitter Volume} = \text{Master Effective} \times \text{Channel Effective} \times \text{Emitter Base} \times \text{Attenuation Factor}$$
$$\text{Stereo Pan} = \text{clamp}\left(\frac{\text{Emitter}_x - \text{CameraCenter}_x}{\text{HalfViewportWidth}}, -1.0, 1.0\right)$$

- **Mute:** Ein gemuteter Kanal (`muted = True`) hat immer einen effektiven Faktor von `0.0`.
- **Ducking:** Wenn Sprachausgabe aktiv ist, wird der `duck_multiplier` für den `MUSIC`-Bus weich auf `0.3` abgesenkt und nach Beendigung wieder auf `1.0` erhöht.
- **Entfernungsdämpfung:** Emitter berechnen die Distanz zum Spielercharakter. Zwischen `min_distance` und `max_distance` sorgt die `smoothstep`-Kurve ($1 - (3t^2 - 2t^3)$) für einen weichen, natürlichen Lautstärkeabfall.

---

## 4. Positionsabhängige Audio-Emitter (Positional Audio)

Das Framework unterstützt dynamische räumliche Klangquellen über `AudioEmitterController`:

### 4.1 Deklarative Szenen-Definition (YAML / JSON)
Emitter können direkt im `audio`-Block jeder Szene deklariert werden:

```yaml
audio:
  music: assets/audio/music/mystery_theme.wav
  ambience: assets/audio/ambience/city_wind.wav
  emitters:
  # Statischer Emitter an festen Welt-Koordinaten
  - id: stadium_cheering
    file: assets/audio/ambience/cheering.wav
    bus: ambience
    position: [1920, 350]
    min_distance: 250.0
    max_distance: 950.0
    volume: 0.85
    loop: true
    enable_panning: true
    attenuation_model: smoothstep

  # Dynamischer Emitter gekoppelt an eine bewegliche Entität
  - id: bat_emitter
    file: assets/audio/sfx/bat_chirp.wav
    bus: sfx
    target_entity_id: bat_patrol
    min_distance: 120.0
    max_distance: 650.0
    volume: 0.75
    loop: true
    enable_panning: true
    attenuation_model: smoothstep
```

### 4.2 Dämpfungsmodelle (Attenuation Models)
- **`smoothstep` (Standard):** Hermite-Interpolation $1 - (3t^2 - 2t^3)$, verhindert abrupte Übergänge an `min_distance` und `max_distance`.
- **`linear`:** Lineare Dämpfung $1 - t$.
- **`exponential`:** Quadratischer Abfall $(1 - t)^2$.

### 4.3 Stereo-Panning & Hörer-Positionierung
- **Hörer:** Die Distanzberechnung erfolgt immer bezogen auf die aktuelle Position der **Spielfigur** (`player.position`).
- **Panning:** Die Stereoverteilung erfolgt relativ zum **horizontalen Mittelpunkt der Kamera** (`camera_center_x`). Befindet sich der Emitter links vom Bildausschnitt, wandert der Sound nach links; rechts vom Bildausschnitt nach rechts.

### 4.4 Story- & Laufzeit-Steuerung (Ink Narrative Tags)
Emitter können während des Spiels dynamisch über Ink-Tags oder Aktionssequenzen ein- und ausgeschaltet werden:
- `# START_EMITTER: <emitter_id>` (Startet die Wiedergabe des Emitters)
- `# STOP_EMITTER: <emitter_id>` (Stoppt die Wiedergabe des Emitters)


