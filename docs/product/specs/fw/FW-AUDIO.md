---
id: SPEC-FW-AUDIO
context_id: FW-AUDIO
title: "Framework Audio Mixer, Scene Transitions & Positional Emitters"
type: specification
status: ACTIVE
description: "Defines multi-bus audio mixing and volume/mute controls, scene music and ambience crossfading, distance-attenuated positional audio emitters with stereo panning, dialogue ducking, and headless driver abstraction."
last_updated: 2026-11-29
tags: [specification, framework, audio, music, ambience, sfx, spatial-audio]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-VIEWPORT-CAMERA
---

# SPEC-FW-AUDIO: Framework Audio Mixer, Scene Transitions & Positional Emitters

## Context

### Scope & Boundaries
- **In Scope:** Multi-bus audio mixer channels (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`), hierarchical volume and mute controls, declarative scene music and ambience playback with crossfades and fade-in/fade-out transitions, sound preloading, static and entity-attached positional audio emitters with distance attenuation and stereo panning, dialogue music ducking, and the pluggable `AudioDriver` abstraction (`ArcadeAudioDriver`, `HeadlessAudioDriver`).
- **Out of Scope:** Declarative engine configuration loading (`SPEC-FW-ENGINE-BOOTSTRAP`), scene geometry and entity rendering (`SPEC-FW-SCENE-RENDERING`), camera viewport math (`SPEC-FW-VIEWPORT-CAMERA`), and Ink narrative parsing or UI widget rendering.

### Narrative Story
> **As a** game developer building a point-and-click adventure on `pacframework`,
> **I want to** configure layered music, room ambience, sound effects, and spatial emitters declaratively per scene with automatic transitions and bus-level volume controls,
> **So that** players experience immersive, smooth audio transitions and spatial soundscapes while automated tests execute deterministically without audio hardware.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Supplies `AudioConfig` defaults, asset path resolution, and `EventBus` lifecycle events (`SceneChangedEvent`, `PauseStateChangedEvent`).
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Supplies scene definitions (`audio` section) and active entity/drawing positions for dynamic positional emitters.
- [SPEC-FW-VIEWPORT-CAMERA](./FW-VIEWPORT-CAMERA.md) — Supplies camera center coordinates and viewport width for horizontal stereo panning.

---

## Features

### F-FW-AUDIO-001: Multi-Bus Audio Mixer & Volume/Mute Controls
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `ddcd2`

The framework organizes audio playback into six independent mixer buses with hierarchical volume scaling, per-bus mute toggles, declarative startup defaults, and automatic pause muting.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-AUDIO-001-C-001` | Supports six independent `AudioBus` channels (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`), each with a normalized `volume` (`0.0` to `1.0`) and `muted` flag. | `IMPLEMENTED` | `true` | `a7f15` |
| `F-FW-AUDIO-001-C-002` | Effective playback volume is computed hierarchically as `master_effective * bus_effective * track_base * fade_factor * duck_multiplier`, where any muted bus evaluates to `0.0`. | `IMPLEMENTED` | `true` | `287b9` |
| `F-FW-AUDIO-001-C-003` | Initial bus volumes, global `mute` state, default feedback sounds (`ui_click_sound`, `puzzle_solved_sound`, `action_failed_sound`), and `preload_sounds` are configured declaratively via `AudioConfig` in `PACGameConfig`. | `IMPLEMENTED` | `true` | `aa865` |
| `F-FW-AUDIO-001-C-004` | Receiving `PauseStateChangedEvent` automatically mutes the `master` bus while paused and unmutes it upon resuming gameplay. | `DEFINED` | `false` | `98d70` |

---

### F-FW-AUDIO-002: Scene Music, Ambience Transitions & Preloading
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `027ba`

Scene transitions automatically start, crossfade, or fade out background music and room ambience declared in scene definitions, while configured sound assets are preloaded to prevent playback stutter.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-AUDIO-002-C-001` | Scene definitions support declarative `audio.music` and `audio.ambience` entries as either shorthand file path strings or structured track models (`file`, `loop`, `volume`, `fade_in_sec`), alongside legacy `bgm` fallback for music. | `IMPLEMENTED` | `true` | `d7d20` |
| `F-FW-AUDIO-002-C-002` | On `SceneChangedEvent`, `GameplayAudioCoordinator` smoothly crossfades or fades in the target scene's music and ambience, and fades out (`fade_out_sec=1.0`) active music or ambience when the target scene omits them. | `IMPLEMENTED` | `true` | `ba8ad` |
| `F-FW-AUDIO-002-C-003` | `GameplayAudioCoordinator.preload_audio()` resolves and preloads configured `preload_sounds` and default feedback sounds (`ui_click_sound`, `puzzle_solved_sound`, `action_failed_sound`) into the active `AudioDriver`. | `IMPLEMENTED` | `true` | `12ebe` |
| `F-FW-AUDIO-002-C-004` | `AudioManager` exposes direct runtime playback controls for music (`play_music`, `stop_music`), ambience (`play_ambience`, `stop_ambience`), and one-shot sound effects (`play_sfx`) with configurable loop, volume, and fade durations. | `IMPLEMENTED` | `true` | `df9a6` |

---

### F-FW-AUDIO-003: Positional Spatial Audio Emitters & Stereo Panning
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `5e146`

Scenes can declare static or entity-attached positional audio emitters that dynamically adjust volume by distance to the player character and stereo pan by horizontal offset from the camera center.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-AUDIO-003-C-001` | `AudioEmitterModel` supports static world coordinates (`position: PixelPoint`) or dynamic attachment to a scene entity or scenery drawing (`target_entity_id`), with configurable `bus`, `volume`, `loop`, `min_distance`, `max_distance`, `enable_panning`, and `attenuation_model`. | `IMPLEMENTED` | `true` | `88731` |
| `F-FW-AUDIO-003-C-002` | Distance attenuation evaluates Euclidean distance to the player character (`listener_position`), delivering 100% volume within `min_distance`, 0% beyond `max_distance`, and interpolating via `smoothstep` (default), `linear`, or `exponential` falloff curves in between. | `IMPLEMENTED` | `true` | `240e8` |
| `F-FW-AUDIO-003-C-003` | When `enable_panning` is enabled, horizontal stereo pan is clamped to `[-1.0, 1.0]` based on `(emitter_x - camera_center_x) / half_viewport_width`. | `IMPLEMENTED` | `true` | `5d790` |
| `F-FW-AUDIO-003-C-004` | Active emitters are cleared and re-registered on `SceneChangedEvent`, updated each frame against live player, camera, and entity positions, and can be started or stopped dynamically at runtime (including via Ink tags `# START_EMITTER` and `# STOP_EMITTER`). | `IMPLEMENTED` | `true` | `be791` |

---

### F-FW-AUDIO-004: Dialogue Ducking & Headless Audio Driver Abstraction
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `1b95a`

Background music automatically ducks during dialogue playback, and a driver protocol decouples audio orchestration from OS audio hardware for reliable headless testing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-AUDIO-004-C-001` | During active dialogue voice playback, the `music` bus ducking multiplier smoothly attenuates background music (defaulting to `0.3`) and restores to `1.0` once dialogue completes. | `IMPLEMENTED` | `true` | `acbf7` |
| `F-FW-AUDIO-004-C-002` | `AudioManager` delegates low-level sound loading, playback, stopping, volume, and panning through the `AudioDriver` protocol, with `ArcadeAudioDriver` for runtime OpenGL/Pyglet playback and `HeadlessAudioDriver` for hardware-free automated tests. | `IMPLEMENTED` | `true` | `96b40` |

---

## References

### Ref: Subsystem Architecture
- [Audio and Sound Subsystem](../../architecture/subsystems/audio.md)
