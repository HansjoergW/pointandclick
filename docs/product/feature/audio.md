---
id: PRD-AUDIO-FEATURES
title: Audio Subsystem Features, Scene Transitions & Sound Matrix
type: prd
status: approved
description: Comprehensive feature documentation for the Audio Subsystem in pacframework and demo_game, including mixer buses, scene transition lifecycles, ducking, preloading, pause-mute, and sound event mappings.
tags: [product, feature, audio, sound, music, ambience, sfx, ducking, transition]
---

# Feature Specification: Audio Subsystem, Transitions & Sound Architecture

## 1. Overview & Vision

In point-and-click adventure games, sound and music establish mood, provide vital gameplay feedback, and bring environments to life. The audio subsystem in `pacframework` delivers a high-fidelity, bus-mixed audio pipeline tailored for narrative adventure gameplay.

### Core Pillars:
1. **Multi-Bus Mixer Hierarchy:** Independent volume and mute controls across 6 dedicated audio buses (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`).
2. **Deterministic Scene Audio Lifecycles:** Smooth crossfading between different tracks, seamless volume adaptation for identical tracks across scenes, and graceful fade-out when entering scenes without music/ambience.
3. **Artifact-Free Playback & Preloading:** Proactive audio preloading during game setup and DC-offset click prevention on track termination eliminate popping and stutter.
4. **Narrative Audio Ducking:** Automatic volume ducking on background music during voice lines and reward jingles.
5. **Contextual Game State Integration:** Audio pausing and muting during modal pause dialogs and clean audio resets during savegame restoration.

```mermaid
graph TD
    subgraph AudioBuses ["6 Mixer Buses"]
        Master["Master Bus (Overall Control & Pause Mute)"]
        Music["Music Bus (BGM + Ducking)"]
        Ambience["Ambience Bus (Environmental Loops)"]
        SFX["SFX Bus (Jingles, World Actions)"]
        UI["UI Bus (Button Clicks, Menu Feedback)"]
        Voice["Voice Bus (Dialogue Audio + Ducking Trigger)"]
    end

    Master --> Music
    Master --> Ambience
    Master --> SFX
    Master --> UI
    Master --> Voice

    subgraph Triggers ["Audio Triggers"]
        SceneTrans["Scene Transitions (Declarative YAML)"] -->|Crossfade / Adapt Volume / Stop| Music
        SceneTrans -->|Fade In / Stop| Ambience
        InkStory["Ink Dialogue / Events"] -->|# EVENT: PLAY_JINGLE| SFX
        InkStory -->|Duck BGM| Music
        ItemFail["Fallback Item Use"] -->|Action Failed Sound| SFX
        MenuClicks["Menu & Inventory Buttons"] -->|UI Click Sound| UI
        PauseDialog["Pause Modal"] -->|Mute Master| Master
        LoadSave["Load Game"] -->|Stop & Clean Reload| Master
    end
```

---

## 2. Audio Buses & Mixing Architecture

The output volume for any playing sound is calculated through a multiplicative mixer pipeline:

$$\text{Final Volume} = \text{Master Effective} \times \text{Bus Effective} \times \text{Track Base Volume} \times \text{Fade Volume} \times \text{Duck Multiplier}$$

| Bus Identifier | Purpose | Default Volume | Supports Fading | Supports Ducking |
| :--- | :--- | :--- | :--- | :--- |
| **`master`** | Global output volume and master mute. | `1.0` | No | No |
| **`music`** | Background soundtrack loops (BGM). | `0.7` | Yes (Crossfade) | Yes (Ducked by Voice / Jingles) |
| **`ambience`** | Environmental loops (wind, rain, tavern murmur). | `0.5` | Yes (Fade-in/out) | No |
| **`sfx`** | Gameplay sound effects, item actions, reward jingles. | `0.9` | No (One-shot) | No |
| **`ui`** | User interface feedback (menu clicks, dialog advancement). | `0.8` | No (One-shot) | No |
| **`voice`** | Spoken character dialogue clips. | `1.0` | No (One-shot) | Triggers Ducking on `music` |

---

## 3. Scene Sound Transitions & Lifecycle

### 3.1 Declarative Scene Audio Configuration
Scenes define their background music and environmental ambience directly in their scene definition file (e.g. `room_street.yaml`):

```yaml
id: room_street
audio:
  music:
    file: assets/audio/music/mystery_theme.wav
    volume: 0.8
    loop: true
    fade_in_sec: 1.0
  ambience:
    file: assets/audio/ambience/city_wind.wav
    volume: 0.5
    loop: true
    fade_in_sec: 1.0
```

### 3.2 Transition Behaviors

```mermaid
stateDiagram-v2
    [*] --> SceneTransition: change_scene() triggered
    
    state SceneTransition {
        CheckTracks: Compare Target vs Current Tracks
        
        state CheckTracks {
            SameTrack: Target track matches Current track
            DifferentTrack: Target track differs from Current track
            NoTrack: Target scene defines no audio
        }
        
        SameTrack --> SmoothAdapt: Seamlessly update base_volume (no stream restart)
        DifferentTrack --> Crossfade: Fade out old track & Fade in new track
        NoTrack --> GracefulFadeOut: Fade out active track (1.0s) and release handle
    }
```

1. **Same Track Across Scenes (e.g., Street $\leftrightarrow$ Alley):**
   - If the incoming scene specifies the same audio file that is currently playing, the engine **does not restart** the playback handle.
   - The target track's `base_volume` is updated seamlessly without interrupting playback or causing audio buffer discontinuities.
2. **Different Track (Crossfade):**
   - The outgoing track fades out over `crossfade_sec` (or `fade_in_sec`), while the new track fades in simultaneously from volume `0.0`.
   - Once the outgoing track reaches `fade_volume <= 0.0`, its player handle is safely stopped and released.
3. **Unconfigured Scene (Fade-Out):**
   - If a scene defines no `audio.music` or `audio.ambience`, any active track from the previous scene is faded out gracefully over 1.0 second, preventing abrupt sound cutoffs.

---

## 4. Audio Ducking

Audio ducking automatically decreases the volume of background music so that important foreground sounds remain crisp and intelligible.

- **Trigger Mechanisms:**
  - **Voice Playback (`play_voice`):** Music volume is ducked as long as voice lines are active.
  - **Timed Ducking (`trigger_ducking`):** Can be triggered via script or Ink events for reward jingles (e.g. multiplier `0.4` for `2.0` seconds).
- **Smooth Envelope:** Ducking multiplier transitions smoothly rather than cutting abruptly, restoring background music cleanly once the foreground event concludes.

---

## 5. Glitch-Free Audio & Performance Optimizations

### 5.1 Proactive Audio Preloading (Anti-Crackle)
Sounds triggered on first user interaction (such as UI buttons and failure jingles) are preloaded into memory during view initialization (`setup()`):
- Configured in `game_config.yaml` under `audio.preload_sounds`.
- Pre-populates the internal `_cached_sounds` dictionary in `ArcadeAudioDriver`.
- Eliminates synchronous disk I/O when the sound is first played, preventing main thread frame drops.

### 5.2 DC-Offset Click Prevention
When stopping playback handles (`ArcadeAudioDriver.stop`):
- The handle volume is explicitly set to `0.0` before calling the low-level `arcade.stop_sound()`.
- This guarantees zero-crossing / zero-amplitude before OpenAL/Pyglet deletes the sound player, preventing speaker pops and clicking artifacts.

### 5.3 Scene Asset Caching & Thread Protection
- Visited scenes are cached in `SceneSection._scene_assets_cache`. Textures, background layers, and sprite renderers are reused rather than reloaded from disk.
- Prevents main-thread stalls during scene switches, ensuring the audio streaming buffer never runs dry (buffer underflow).

### 5.4 Modal Pause & Savegame Lifecycles
- **Pause Menu:** Opening the pause menu (`P` or menu button) mutes the `master` bus immediately. Unpausing un-mutes the master bus.
- **Savegame Loading:** Active audio tracks are stopped immediately before reading disk save data, ensuring clean sound recreation for the restored scene state.

---

## 6. Positional Audio Emitters & Spatial Attenuation

Positional audio brings scenes to life by anchoring sound sources to specific coordinates or moving characters, calculating physical distance attenuation and stereo channel panning in real time.

### 6.1 Audio Emitter Types
1. **Static Scene Emitters:** Emitters placed at fixed world coordinates $[x, y]$ (e.g. humming generators, chiming clocks, stadium crowds, crackling campfires).
2. **Dynamic Entity-Tracking Emitters:** Emitters bound to a scene entity ID via `target_entity_id` (e.g. moving vehicles, patrolling animals, flying bats). The engine queries the entity's real-time world coordinates every frame.

### 6.2 Distance Attenuation Curves
Volume falloff between `min_distance` (100% volume) and `max_distance` (inaudible / 0% volume) is calculated using normalized distance $t = \frac{d - \text{min}}{\text{max} - \text{min}}$:
- **`smoothstep` (Default):** Smooth cubic Hermite interpolation ($1 - (3t^2 - 2t^3)$) eliminating abrupt volume cutoffs.
- **`linear`:** Direct proportional drop ($1 - t$).
- **`exponential`:** Quadratic steep falloff ($(1 - t)^2$).

### 6.3 Stereo Panning
Horizontal audio panning (from hard left `-1.0` to hard right `+1.0`) is computed relative to the active camera viewport center. As an emitter moves across the screen or the player scrolls the camera through a wide scene, the audio pans smoothly between stereo channels.

### 6.4 Declarative YAML Definition & Ink Control
```yaml
audio:
  emitters:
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

Runtime control via Ink tags:
- `# START_EMITTER: <emitter_id>`: Starts playback for the named emitter.
- `# STOP_EMITTER: <emitter_id>`: Stops playback for the named emitter.

---

## 7. Sound Matrix (Demo Game Reference)

| Audio File | Bus | Trigger | Behavior |
| :--- | :--- | :--- | :--- |
| `assets/audio/music/mystery_theme.wav` | `music` | Entered `room_street` / `room_alley` / `room_wide_street` | Looping BGM; volume 0.8 in street, 0.5 in alley. Crossfades / volume adapts. |
| `assets/audio/ambience/city_wind.wav` | `ambience` | Entered `room_street` / `room_alley` / `room_wide_street` | Looping wind ambience; volume 0.5 in street, 0.7 in alley. |
| `assets/audio/ambience/cheering.wav` | `ambience` | `room_wide_street` (`stadium_cheering`) | Positional static emitter at $x=1920$ (centre promenade). Attenuates over 250–950px. |
| `assets/audio/sfx/bat_chirp.wav` | `sfx` | `room_wide_street` (`bat_emitter`) | Positional dynamic emitter tracking flying bat entity. Smoothstep falloff + stereo panning. |
| `assets/audio/ui/click.wav` | `ui` | Menu buttons, save/load slot select | One-shot UI click (volume 0.8). Preloaded on setup. |
| `assets/audio/jingles/cannot_do.wav` | `sfx` | Invalid item combination on hotspot | One-shot jingle (amplitude 0.85). Preloaded on setup. |
| `assets/audio/jingles/puzzle_solved.wav` | `sfx` | Key on locked door / puzzle solved | One-shot victory jingle (amplitude 0.90) + 2.0s music ducking (0.4x). Preloaded on setup. |

