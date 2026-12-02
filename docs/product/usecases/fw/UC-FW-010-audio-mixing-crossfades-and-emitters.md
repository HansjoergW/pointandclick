---
id: UC-FW-010
title: Multi-Bus Audio Mixing, Scene Crossfades, Positional Emitters & Ducking
type: usecase
status: approved
description: "Player adjusts audio bus volumes/mute, transitions between scenes with music/ambience crossfades, walks past a positional audio emitter to observe distance attenuation, and triggers dialogue ducking."
subsystem: pacframework
category: AUDIO_AND_MIXING
actor: Player
tags: [usecase, pacframework, e2e, player, audio, mixer, emitters]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_audio.py
  test_marker: UC-FW-010
---

# UC-FW-010: Multi-Bus Audio Mixing, Scene Crossfades, Positional Emitters & Ducking

## Metadata
- **Category:** `AUDIO_AND_MIXING`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox augmented via `add_audio_to_sandbox` with scene music/ambience definitions, a positional emitter in `scene_primary`, and `HeadlessAudioDriver` telemetry.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Multi-Bus Volume/Mute & Scene Music Crossfade

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `query_audio_tracks` | Initial `scene_primary` load | Scene music and ambience tracks are active on `HeadlessAudioDriver`. |
| 2 | `set_bus_volume` | `bus=music`, `volume=0.4` | Effective volume on music bus updates cleanly without affecting SFX/voice buses. |
| 3 | `transition_to_scene` | `scene_id=scene_secondary` + `advance_frames` | Previous scene music fades out and `scene_secondary` music fades in cleanly. |

### Scenario B: Positional Emitter Attenuation & Dialogue Ducking

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `click_world` | Move player close to vs. far from positional emitter | Emitter effective volume attenuates with distance and stereo pan tracks relative X offset. |
| 2 | `click_hotspot` | Trigger dialogue (`npc_character`) | Music/ambience bus temporarily ducks during active dialogue and restores when dialogue closes. |

---

## 3. Boundary & Error Scenarios
- Muting the master bus silences all active tracks without losing stored per-bus volume settings upon unmute.
- Missing optional audio definitions on a scene do not raise errors during scene transitions.
