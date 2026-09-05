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
- **Deklarative Integration:** Direkte Definition von Musik und Ambiente in Szenendateien (YAML/JSON) sowie Triggerung über Ink Story Tags und Aktionssequenzen.

```mermaid
graph TD
    subgraph PresentationLayer["1. Presentation Layer & Game Loop"]
        GameplayView["PACGameplayView (on_update, scene lifecycle)"]
        UIElements["UI / Dialogs / Menus (Click Sounds)"]
    end

    subgraph CoreAudio["2. Audio Subsystem (core/audio/)"]
        AudioManager["AudioManager (play_music, play_ambience, play_sfx, update)"]
        AudioDriverProto["AudioDriver Protocol"]
        ArcadeDriver["ArcadeAudioDriver (Arcade/Pyglet)"]
        HeadlessDriver["HeadlessAudioDriver (Mock/Testing)"]
        AudioModels["Audio Models (AudioBus, ActiveTrack, AudioChannelState)"]
    end

    subgraph NarrativeAndScene["3. Declarative Scene & Narrative Engine"]
        SceneDef["Scene Definition (audio: music, ambience)"]
        InkRunner["InkRunner (# play_sound, # play_music)"]
        Actions["Action Runner (PlaySoundAction, PlayMusicAction)"]
    end

    GameplayView --> AudioManager
    UIElements --> AudioManager
    SceneDef --> GameplayView
    InkRunner --> AudioManager
    Actions --> AudioManager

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
├── __init__.py          # Exporte (AudioManager, AudioBus, AudioDriver, etc.)
├── models.py            # Pydantic-Modelle & Enums (AudioBus, ActiveTrack, AudioChannelState)
├── driver.py            # AudioDriver-Protokoll, ArcadeAudioDriver & HeadlessAudioDriver
└── audio_manager.py     # Zentraler AudioManager mit Bus-Mixing, Crossfading & Ducking
```

---

## 3. Bus-Hierarchie & Lautstärkeberechnung

Die effektive Ausgabelautstärke für jeden Kanal berechnet sich hierarchisch:

$$\text{Effective Volume} = \text{Master Effective} \times \text{Channel Effective} \times \text{Track Base} \times \text{Fade Factor} \times \text{Duck Multiplier}$$

- **Mute:** Ein gemuteter Kanal (`muted = True`) hat immer einen effektiven Faktor von `0.0`.
- **Ducking:** Wenn Sprachausgabe aktiv ist, wird der `duck_multiplier` für den `MUSIC`-Bus weich auf `0.3` abgesenkt und nach Beendigung wieder auf `1.0` erhöht.
