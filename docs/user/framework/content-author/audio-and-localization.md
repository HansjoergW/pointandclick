---
id: UG-FW-AUTHOR-AUDIO-I18N
title: Audio Soundscapes & Localization (i18n)
type: userguide
status: active
description: Authoring guide for multi-bus audio mixing, scene music/ambience crossfading, positional audio emitters, and multilingual YAML/JSON i18n catalogs.
tags: [userguide, framework, content-author, audio, spatial-audio, i18n, localization]
---

# Audio Soundscapes & Localization (i18n)

PACFramework provides a six-bus audio mixer with spatial emitters and automatic scene crossfading alongside a modular, fallback-safe internationalization (`i18n`) system.

---

## 1. Multi-Bus Audio Mixer & Defaults

Audio playback is organized into six independent `AudioBus` channels (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`), each with normalized `volume` (`0.0`–`1.0`) and `muted` state:

```text
effective_volume = master_effective * bus_effective * track_base * fade_factor * duck_multiplier
```

Any muted bus evaluates immediately to `0.0`. Configure startup volumes, global `mute`, feedback cues (`ui_click_sound`, `puzzle_solved_sound`, `action_failed_sound`), and `preload_sounds` in `PACGameConfig.audio` (`AudioConfig`).

---

## 2. Scene Music, Ambience Transitions & Preloading

Declare room music and ambience in each scene's `audio` block using either a shorthand file path or a structured track object (`file`, `loop`, `volume`, `fade_in_sec`; legacy `bgm` is also supported as a fallback):

```yaml
audio:
  music:
    file: "audio/music/alley_theme.ogg"
    loop: true
    volume: 0.8
    fade_in_sec: 1.5
  ambience: "audio/ambience/rain_loop.ogg"
```

- On `SceneChangedEvent`, `GameplayAudioCoordinator` smoothly crossfades or fades in the target scene's music and ambience, and fades out (`fade_out_sec=1.0`) active tracks omitted by the new scene.
- `GameplayAudioCoordinator.preload_audio()` preloads `preload_sounds` and default feedback cues into the active `AudioDriver` to prevent playback stutter.
- `AudioManager` also exposes direct runtime methods (`play_music`, `stop_music`, `play_ambience`, `stop_ambience`, `play_sfx`).

---

## 3. Positional Spatial Audio Emitters & Stereo Panning

Declare static or entity-attached spatial emitters (`AudioEmitterModel`) in a scene:

```yaml
audio:
  emitters:
    - id: "tavern_hearth"
      file: "audio/sfx/fire_crackle.ogg"
      position: [1480, 260]
      bus: "ambience"
      volume: 0.9
      loop: true
      min_distance: 120.0
      max_distance: 750.0
      attenuation_model: "smoothstep"
      enable_panning: true
```

- **Placement:** Use fixed world coordinates (`position: PixelPoint`) or attach dynamically to a moving/scenery entity via `target_entity_id`.
- **Distance Attenuation:** Computes Euclidean distance to the player (`listener_position`) — `100%` volume inside `min_distance`, `0%` beyond `max_distance`, and `smoothstep` (default), `linear`, or `exponential` interpolation in between.
- **Stereo Panning:** When `enable_panning: true`, horizontal pan clamps to `[-1.0, 1.0]` using `(emitter_x - camera_center_x) / half_viewport_width`.
- **Lifecycle:** Emitters reset automatically on `SceneChangedEvent`, update every frame, and can be toggled dynamically via Ink tags `# START_EMITTER <id>` and `# STOP_EMITTER <id>`.

---

## 4. Localization Manifest & Domain-Partitioned Catalogs

Configure `i18n_dir` in `I18nConfig` and place an `i18n_manifest.yaml` (`.yml` or `.json`) at its root (`I18nManifest` with `default_language` and `languages: list[LanguageInfo]`):

```yaml
default_language: "en"
languages:
  - code: "en"
    name: "English"
    english_name: "English"
  - code: "de"
    name: "Deutsch"
    english_name: "German"
```

Organize translations into modular YAML/JSON files under `<i18n_dir>/<lang_code>/` (loaded recursively in sorted path order):
- Nested mappings flatten into dot-separated keys (e.g., `ui.inventory.title`).
- Leaf objects containing a string `"text"` field resolve directly to that `"text"` value.
- `LocalizationManager.get_available_languages()` returns a copy of all declared `LanguageInfo` entries.

---

## 5. Hierarchical Fallbacks & Runtime Language Switching

`LocalizationManager.t(key=..., default=...)` resolves strings deterministically so missing translations never crash gameplay:
1. Active language catalog
2. Default / `I18nConfig.fallback_language` catalog
3. Explicit `default` argument (if provided)
4. Original `key` string itself (`t(key="")` returns `""` directly)

At runtime, `set_language(lang_code=..., notify=True)` switches `current_language` live and notifies all callbacks registered via `add_language_changed_listener` (unregistered with `remove_language_changed_listener`). Exceptions inside an individual listener are logged and isolated so remaining UI components still refresh.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-AUDIO-001` | [FW-AUDIO](../../../product/specs/fw/FW-AUDIO.md) | Six `AudioBus` channels, hierarchical volume/mute scaling, and `AudioConfig` defaults. |
| `F-FW-AUDIO-002` | [FW-AUDIO](../../../product/specs/fw/FW-AUDIO.md) | Scene music/ambience crossfading, `preload_audio()`, and `AudioManager` playback controls. |
| `F-FW-AUDIO-003` | [FW-AUDIO](../../../product/specs/fw/FW-AUDIO.md) | Static/entity `AudioEmitterModel`, distance attenuation, stereo panning, and Ink emitter tags. |
| `F-FW-I18N-001` | [FW-I18N](../../../product/specs/fw/FW-I18N.md) | `I18nManifest`, recursive YAML/JSON catalog loading, dot-notation flattening, and `"text"` leaf resolution. |
| `F-FW-I18N-002` | [FW-I18N](../../../product/specs/fw/FW-I18N.md) | `LocalizationManager.t()` 4-tier fallback chain and `I18nConfig.fallback_language`. |
| `F-FW-I18N-003` | [FW-I18N](../../../product/specs/fw/FW-I18N.md) | Live `set_language()`, deduplicated change listeners, and listener exception isolation. |
