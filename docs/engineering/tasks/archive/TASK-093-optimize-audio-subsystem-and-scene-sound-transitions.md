---
id: TASK-093
title: Optimize Audio Subsystem, Fix Scene Transitions, Audio Buffering and Configure Sound Matrix
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Fix audio issues including scene transition audio stops, clicking/crackle on sound load, wire up missing jingles (puzzle solved/failure) with music ducking, and provide a manual verification audio matrix.
tags: [task, audio, sound, buffer, jingles, ducking, scene-transition, demo-game]
conversation_id: "0e1ff7b3-a339-495d-b987-aa94545a9ebe"
references: 
  requirement: null
  bug_report: null
  adr: null
---

# TASK-093: Optimize Audio Subsystem, Fix Scene Transitions, Audio Buffering and Configure Sound Matrix

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0e1ff7b3-a339-495d-b987-aa94545a9ebe`
  - **Design & Thought Log:** [TASK-093-thoughts.md](../../../scratch/TASK-093-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-093-logs.zip](./TASK-093-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly implement audio transitions and sound cache without dead fallback branches.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming symbols if applicable.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Address audio playback bugs and quality issues identified in user testing:
1. **Scene Transition Audio Behavior:** When transitioning to a scene that defines no `audio.music` or `audio.ambience` (or no background/music), active music/ambience must be handled deterministically (e.g. stopped/faded out if unconfigured or explicitly stopped, or continued if intentionally persistent).
2. **Audio Preloading / Buffering (Anti-Crackle):** Prevent audio glitches/clicks/crackle caused by on-demand disk I/O when triggering sounds for the first time (e.g., UI button clicks, language switch buttons, SFX, jingles) by providing audio sound pre-loading/caching.
3. **Jingles & Event Sound Wiring with Ducking:** Wire up the existing success (`puzzle_solved.wav`) and failure (`cannot_do.wav`) jingles to game events (e.g. fallback item usage, puzzle solving in Ink, or inventory interactions) and trigger gentle music ducking during jingles.
4. **Channel & Sound Matrix & Manual Test Checklist:** Create a comprehensive, clear overview of all audio buses and sound effects across the game, coupled with an actionable manual test list to verify every audio event in-game.

### 2. Functional & Technical Acceptance Criteria
- [x] **Scene Audio Lifecycle & Unconfigured Scenes:**
  - If a scene has no `audio.music` (and no `scene.bgm`) specified, `AudioManager.stop_music(fade_out_sec=...)` is triggered gracefully (defaults to 1.0s fade out) in `PACGameplayView._apply_scene_audio`.
  - If a scene has no `audio.ambience` specified, `AudioManager.stop_ambience(fade_out_sec=...)` is triggered gracefully (defaults to 1.0s fade out).
  - Scene transitions cleanly fade out tracks from the previous scene without leaving orphaned playback handles running in the background.
- [x] **Sound Preloading / Sound Cache in ArcadeAudioDriver:**
  - `ArcadeAudioDriver` supports preloading sound assets: `preload_sound(*, file_path: Path) -> None` and `preload_sounds(*, file_paths: Sequence[Path]) -> None`.
  - Audio files configured in `audio.preload_sounds` across the game (UI clicks, jingles, default SFX) are preloaded during game view initialization (`setup()`) to eliminate latency and initial audio buffer clicks/crackle.
- [x] **Jingle Integration in Demo Game & Engine with Ducking:**
  - Configure jingles in `game_config.yaml` under `audio:`:
    - `puzzle_solved_sound: audio/jingles/puzzle_solved.wav`
    - `action_failed_sound: audio/jingles/cannot_do.wav`
    - `preload_sounds: [audio/ui/click.wav, audio/jingles/puzzle_solved.wav, audio/jingles/cannot_do.wav]`
  - Wire fallback item usage (`fallback_use_item_payload` or fallback handler) to play `action_failed_sound` / `cannot_do.wav` on the `SFX` bus.
  - Wire puzzle completion events (e.g. `unlock_door` in `main_story.ink` or `# EVENT: PLAY_JINGLE(...)` / `# EVENT: PLAY_SOUND(...)`) to trigger `puzzle_solved_sound` on the `SFX` bus and trigger gentle music ducking (multiplier 0.4 for 2.0s).
- [x] **Audio Bus & Sound Channel Overview:**
  - Document all 6 audio buses (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`) and their volume configurations.
  - Document all sound files, their triggers, their bus assignments, and expected behaviors.
- [x] **Manual Verification Checklist (Testliste):**
  - Provide a step-by-step test list with concrete player actions and expected auditory outcomes for manual validation.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Configuration Extensions (`AudioConfig` in `pacframework/core/engine/audio_config.py`):**
  - `puzzle_solved_sound: str | None = None`
  - `action_failed_sound: str | None = None`
  - `preload_sounds: list[str] = Field(default_factory=list)`
- **Audio Driver Enhancements (`AudioDriver` protocol & `ArcadeAudioDriver`, `HeadlessAudioDriver`):**
  - Method `preload_sound(*, file_path: Path) -> None` to populate `_cached_sounds` ahead of time.
  - Method `preload_sounds(*, file_paths: Sequence[Path]) -> None` to batch-preload sound assets.
- **Scene Transition Logic (`PACGameplayView._apply_scene_audio`):**
  - Explicitly call `self.audio.stop_music(fade_out_sec=1.0)` if the incoming scene defines neither `audio.music` nor legacy `bgm`.
- **Ink & Cutscene Events:**
  - Support `# EVENT: PLAY_JINGLE(jingle_id_or_path)` and `# EVENT: PLAY_SOUND(path, bus=sfx)` via `ink_event_registry`.
  - Automatic jingle dispatch on item fallback and story milestones with music ducking (`trigger_ducking(multiplier=0.4, duration_sec=2.0)`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Engine Audio & Config**
  - [MODIFY] `src/pacframework/core/engine/audio_config.py`: Added `puzzle_solved_sound`, `action_failed_sound`, and `preload_sounds`.
  - [MODIFY] `src/pacframework/core/audio/driver.py`: Added `preload_sound`, `preload_sounds`, and set volume to 0.0 before `arcade.stop_sound` to eliminate DC-offset popping/clicks.
  - [MODIFY] `src/pacframework/core/audio/audio_manager.py`: Added `preload_sound`, `preload_sounds`, `trigger_ducking`, deterministic path resolving (`.resolve()`), and seamless volume adjustments for identical tracks without stream re-creation.
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`: Added preloading in `setup()`, pause dialog mute/unmute of `AudioBus.MASTER`, graceful audio stopping before loading saved games, and failure sound on fallback item use.
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py`: Added `_scene_assets_cache` to eliminate synchronous asset reload/parsing stalls and audio buffer underflows on scene transitions.
  - [MODIFY] `src/pacframework/rendering/drawables/static_image.py`: Added `_ensure_entity()` for reliable entity re-registration on cached scene reactivation.
  - [MODIFY] `src/pacframework/rendering/drawables/moving_image.py`: Added entity re-registration in `_ensure_entity()`.
  - [MODIFY] `src/pacframework/rendering/drawables/animated_sprite.py`: Added entity re-registration in `_ensure_entity()` and extracted `_load_animator()`.
  - [MODIFY] `src/pacframework/core/registries/ink_event.py`: Added dedicated `PLAY_JINGLE` event with automatic sound alias resolution and background music ducking.
- [x] **Component: Demo Game Assets & Config**
  - [MODIFY] `demo_game/assets/config/game_config.yaml`: Added jingle sound paths and preloading paths.
  - [MODIFY] `demo_game/assets/story/main_story.ink`: Added `# EVENT: PLAY_JINGLE(puzzle_solved)` to `unlock_door`.
  - [MODIFY] `demo_game/assets/story/main_story.json`: Compiled from `main_story.ink`.
  - [MODIFY] `demo_game/assets/audio/generate_sample_audio.py`: Increased jingle amplitudes for `cannot_do.wav` (0.85) and `puzzle_solved.wav` (0.90) and regenerated WAVs.
- [x] **Component: Feature Documentation**
  - [NEW] `docs/product/feature/audio.md`: Comprehensive product feature document detailing mixer buses, transition behaviors, ducking, caching, and sound matrix.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Functional Tests**
  - [MODIFY] `tests/functional/unit/pacframework/core/audio/test_audio_manager.py`: Added tests for sound preloading, timed ducking countdown, and same-track volume adjustment.
  - [NEW] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_audio.py`: Added tests for gameplay view audio preloading, scene transition fade out, fallback item failure jingle, and ink event ducking.

### 3. Execution Log / Notes
- Enhanced `trigger_ducking(multiplier=0.4, duration_sec=2.0)` in `AudioManager` to provide temporary ducking with auto-restoring volume.
- Used `Sequence[Path]` across driver interfaces and `AudioManager` to ensure covariance compatibility with Pyright standard mode.
- In `test_gameplay_view_audio.py`, employed module-scoped `shared_window` fixture to prevent OpenGL driver context destruction errors in headless environments.
- Addressed audio crackle/clicking between `room_street` and `room_alley` by preventing stream stop/restart for same tracks and caching visited scenery assets in `SceneSection`.
- Implemented master bus muting on pause overlay open and unmuting on close, as well as stopping active audio handles before reading savegame slots from disk.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/audio/`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Manual Verification Matrix & Testliste
<!-- Comprehensive manual test checklist for verifying all audio features in-game -->

| ID | Test-Fall | Vorbedingung | Aktion | Erwartetes Ergebnis |
|---|---|---|---|---|
| **MAN-AUD-01** | UI-Click-Sound & Preload | Spiel gestartet | Im Menü oben auf "Language (DE/EN)" oder "Save/Load" klicken | Klares, sofortiges Klick-Geräusch ohne Knistern/Verzögerung (`click.wav` auf `UI`-Bus). |
| **MAN-AUD-02** | Szenen-Musik & Ambience | Szene `room_street` aktiv | Beobachten | `mystery_theme.wav` (`Music`-Bus) und `city_wind.wav` (`Ambience`-Bus) spielen geloopt und sanft eingefadet. |
| **MAN-AUD-03** | Scene Transition (Stoppen / Wechsel) | In `room_street` stehen | Durch die Tür in `room_inside` gehen (Taverne) | Musik/Ambience der Straße fadet sauber aus, Tavernenszene bleibt still (oder spielt Tavernen-Sound, falls konfiguriert) ohne hängende Audiokanäle. |
| **MAN-AUD-04** | Jingle: Action Failed (Cannot Do) | Item im Inventar angewählt | Item (z. B. Ring) auf inkompatiblen Hotspot oder Tür anwenden | `cannot_do.wav` (Jingle) ertönt sofort parallel zur Verweigerungs-Nachricht. |
| **MAN-AUD-05** | Jingle: Puzzle Solved | Schlüssel im Inventar | Schlüssel auf die Tavernentür anwenden | `puzzle_solved.wav` (Jingle) ertönt, Tür wird entriegelt und Szene wechselt. |
| **MAN-AUD-06** | Audio Mixer & Ducking / Mute | Spiel läuft | Mute-Flag oder Kanal-Lautstärken anpassen | Entsprechender Bus (Music/SFX/UI/Ambience) wird stummgeschaltet bzw. reguliert. |

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - QA Check
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework) (309 passed in 23.36s, 95% coverage)
  [PASS]  Pytest Compliance (Framework) (48 passed in 7.92s)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game) (3 passed in 2.51s)
  [PASS]  Pytest Compliance (Demo Game) (4 passed in 1.53s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-093-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
