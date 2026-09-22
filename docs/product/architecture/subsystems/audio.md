---
id: ARC-AUDIO
title: Audio and Sound Subsystem
type: architecture
status: approved
description: Architecture specification for the modular Audio and Sound Subsystem in pacframework.
tags: [architecture, subsystem, audio, sound, music, ambience, sfx]
---

# Subsystem: Audio and Sound

## 1. Overview & Motivation

The **Audio Subsystem** provides a modular, bus-based sound and music engine for `pacframework`:
- **Bus/Channel Architecture:** 6 independent mixer buses (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`) with individual volume and mute controls.
- **Headless Driver Abstraction:** Clean decoupling from `Arcade` / `Pyglet` via the `AudioDriver` protocol, enabling automated tests (CI/Pytest) to run without audio hardware.
- **Dynamic Crossfading & Fading:** Smooth fade-in, fade-out, and crossfading for music tracks and room ambience.
- **Audio Ducking:** Automatic attenuation of background music during dialogue playback or critical audio events.
- **Positional Audio Emitters (`AudioEmitterController`):** Static and dynamic emitters with distance attenuation (`linear`, `smoothstep`, `exponential`) relative to the player character, paired with dynamic stereo panning relative to the camera viewport center.
- **Declarative Integration:** Direct definition of music, ambience, and positional emitters in scene files (YAML/JSON), plus control via Ink story tags (`# START_EMITTER`, `# STOP_EMITTER`) and action sequences.

```mermaid
graph TD
    subgraph PresentationLayer ["1. Presentation Layer & Game Loop"]
        GameplayView["PACGameplayView (on_update, scene lifecycle)"]
        UIElements["UI / Dialogs / Menus (Click Sounds)"]
    end

    subgraph CoreAudio ["2. Audio Subsystem (core/audio/)"]
        AudioManager["AudioManager (play_music, play_ambience, play_sfx, update_emitters)"]
        AudioEmitter["AudioEmitterController (attenuation, stereo pan)"]
        AudioDriverProto["AudioDriver Protocol (play, stop, set_volume, set_pan)"]
        ArcadeDriver["ArcadeAudioDriver (Arcade/Pyglet)"]
        HeadlessDriver["HeadlessAudioDriver (Mock/Testing)"]
        AudioModels["Audio Models (AudioBus, ActiveTrack, AudioEmitterModel, AudioEmitterStateModel)"]
    end

    subgraph NarrativeAndScene ["3. Declarative Scene & Narrative Engine"]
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

## 2. Module and Class Structure

The subsystem is organized under `src/pacframework/core/audio/`:

```text
src/pacframework/core/audio/
├── __init__.py          # Exports (AudioManager, AudioEmitterController, AudioDriver, etc.)
├── models.py            # Pydantic models (AudioBus, ActiveTrack, AudioEmitterModel, AudioEmitterStateModel)
├── driver.py            # AudioDriver protocol (with set_pan), ArcadeAudioDriver & HeadlessAudioDriver
├── emitter.py           # AudioEmitterController with calculate_attenuation and calculate_stereo_pan
└── audio_manager.py     # Central AudioManager with bus mixing, crossfading, ducking & emitter management
```

---

## 3. Bus Hierarchy & Volume Calculation

Effective volume for each channel is computed hierarchically:

$$\text{Effective Volume} = \text{Master Effective} \times \text{Channel Effective} \times \text{Track Base} \times \text{Fade Factor} \times \text{Duck Multiplier}$$

For positional audio emitters:

$$\text{Emitter Volume} = \text{Master Effective} \times \text{Channel Effective} \times \text{Emitter Base} \times \text{Attenuation Factor}$$
$$\text{Stereo Pan} = \text{clamp}\left(\frac{\text{Emitter}_x - \text{CameraCenter}_x}{\text{HalfViewportWidth}}, -1.0, 1.0\right)$$

- **Mute:** A muted channel (`muted = True`) evaluates to an effective multiplier of `0.0`.
- **Ducking:** While dialogue voice playback is active, the `duck_multiplier` on the `MUSIC` bus smoothly drops to `0.3`, restoring to `1.0` once dialogue finishes.
- **Distance Attenuation:** Emitters evaluate euclidean distance to the player character. Between `min_distance` and `max_distance`, the `smoothstep` curve ($1 - (3t^2 - 2t^3)$) yields smooth, natural volume roll-off.

---

## 4. Positional Audio Emitters

The framework supports dynamic spatial audio emitters via `AudioEmitterController`:

### 4.1 Declarative Scene Definition (YAML / JSON)
Emitters are declared in the `audio` section of scene files:

```yaml
audio:
  music: assets/audio/music/mystery_theme.wav
  ambience: assets/audio/ambience/city_wind.wav
  emitters:
  # Static emitter at fixed world coordinates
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

  # Dynamic emitter tracking a moving entity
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

### 4.2 Attenuation Models
- **`smoothstep` (Default):** Hermite interpolation $1 - (3t^2 - 2t^3)$, avoiding harsh transitions at `min_distance` and `max_distance`.
- **`linear`:** Linear roll-off $1 - t$.
- **`exponential`:** Quadratic drop-off $(1 - t)^2$.

### 4.3 Stereo Panning & Listener Positioning
- **Listener:** Distance attenuation evaluates relative to the player character's coordinates (`player.position`).
- **Panning:** Stereo panning evaluates relative to the **horizontal camera center** (`camera_center_x`). An emitter positioned left of center pans left; an emitter right of center pans right.

### 4.4 Narrative & Runtime Control (Ink Tags)
Emitters can be toggled dynamically at runtime via Ink tags or declarative action lists:
- `# START_EMITTER: <emitter_id>` (Starts emitter playback)
- `# STOP_EMITTER: <emitter_id>` (Halts emitter playback)
