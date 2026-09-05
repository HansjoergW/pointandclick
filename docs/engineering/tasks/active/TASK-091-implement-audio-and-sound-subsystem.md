---
id: TASK-091
title: Implement Audio and Sound Subsystem with Example Sound Assets
type: task
status: active
task_type: FEATURE_IMPLEMENTATION
description: Design and implement a modular, channel-based audio subsystem (music, ambience, sfx, ui, voice) in pacframework, structured in 4 work packages, integrated with declarative scene configs, Ink triggers, actions, and bundled sample audio assets.
tags: [task, audio, sound, music, ambience, sfx, pacframework, assets]
conversation_id: "4027578d-6e8e-46df-a1eb-c8fb5be58ddb"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-091: Implement Audio and Sound Subsystem with Example Sound Assets

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `4027578d-6e8e-46df-a1eb-c8fb5be58ddb`
  - **Design & Thought Log:** [TASK-091-thoughts.md](../../../scratch/TASK-091-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-091-logs.zip](./TASK-091-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Implement a comprehensive, decoupled, channel-based Audio & Sound subsystem (`AudioManager`) in `pacframework`. The subsystem manages audio buses (Master, Music, Ambience, SFX, UI, Voice) with independent volume controls, cross-fading, loop management, and audio ducking. It provides declarative integration into scene definition files (YAML/JSON), Ink script narrative tags/functions, and declarative action sequences (`PlaySoundAction`, `PlayMusicAction`, `StopAudioAction`). In addition, suitable CC0/open-source sample audio assets (music loop, background ambience, interaction SFX, UI clicks, and success/failure jingles) are sourced and integrated into `demo_game/assets/audio/` to serve as a working reference implementation.

The implementation is divided into four distinct **Work Packages (WP 1 - WP 4)** to allow modular execution and incremental verification.

---

### 2. Work Packages & Acceptance Criteria

#### 📦 Work Package 1: Core Audio Subsystem & Bus Architecture
- [ ] **Core Audio Subsystem (`src/pacframework/core/audio/`):**
  - Dedicated audio mixer channels / buses: `master`, `music`, `ambience`, `sfx`, `ui`, `voice`.
  - Independent volume controls per channel (0.0 to 1.0) and mute toggles.
  - Cross-fading for background music transitions.
  - Looping support for music and background ambience tracks.
  - Audio ducking capability (e.g. lowering BGM volume during voice playback or important jingles).
  - Headless test friendly: gracefully mocks or stubs Arcade/Pyglet audio backends when running without audio hardware/display.
- [ ] **WP 1 Unit Tests:**
  - Fast, isolated unit tests in `tests/functional/core/audio/test_audio_manager.py` verifying channel mixing, ducking, fading, and mute state.

#### 📦 Work Package 2: Data Models, Config & Engine Integration
- [ ] **Declarative Scene & Engine Configuration Schema:**
  - `SceneAudioConfig` in `src/pacframework/core/scene/models.py`:
    - `music`: File path or asset ID with loop, volume, and fade settings.
    - `ambience`: File path or asset ID with loop, volume, and fade settings.
  - `AudioSettings` in `src/pacframework/core/engine/game_config.py` for default bus volumes and mute flags.
- [ ] **Engine View Lifecycle Anbindung:**
  - Connect `AudioManager` to `PACGameplayView` / `SceneManager` so music and ambience tracks are started/cross-faded automatically upon scene transitions.

#### 📦 Work Package 3: Narrative & Action Integration
- [ ] **Ink Script Narrative Tags:**
  - Support for narrative audio tags in `InkRunner`:
    - `# play_sound: <id_or_path>`
    - `# play_music: <id_or_path>`
    - `# stop_music`
    - `# play_jingle: success|failure`
- [ ] **Declarative Action Classes:**
  - Action classes in `src/pacframework/core/actions/` (or interactions) to trigger SFX and music during hotspot interactions and cutscenes (`PlaySoundAction`, `PlayMusicAction`, `StopSoundAction`).

#### 📦 Work Package 4: Demo Game Integration & Sample Assets
- [ ] **Sample Audio Assets (`demo_game/assets/audio/`):**
  - Sourced CC0-licensed sound samples:
    - `music/`: Background music loop (retro street / mystery theme).
    - `ambience/`: Ambient atmosphere loop (night / wind / city).
    - `sfx/`: Interaction sounds (door, item pickup, switch).
    - `jingles/`: Success & Failure feedback jingles.
    - `ui/`: Button click / inventory select sounds.
- [ ] **Demo Game Scene & Config Wiring:**
  - Configure background music & ambience in `demo_game/assets/data/scenes/*.yaml`.
  - Wire UI sounds in menus/dialogs and Ink scripts.
- [ ] **Final Verification & QA Gate:**
  - Pass all tests (`poetry run python run_qa.py`) with >90% coverage.

---

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `SceneAudioConfig` Pydantic model in `src/pacframework/core/scene/models.py`.
  - `AudioSettings` model in `src/pacframework/core/engine/game_config.py`.
- **Interface & API Changes:**
  - `pacframework.core.audio.audio_manager.AudioManager` with methods:
    - `play_music(path: str, loop: bool = True, fade_in_sec: float = 0.0, volume: float = 1.0) -> None`
    - `stop_music(fade_out_sec: float = 0.0) -> None`
    - `play_ambience(path: str, loop: bool = True, volume: float = 1.0) -> None`
    - `stop_ambience(fade_out_sec: float = 0.0) -> None`
    - `play_sfx(path: str, volume: float = 1.0) -> None`
    - `play_ui(path: str, volume: float = 1.0) -> None`
    - `set_channel_volume(channel: str, volume: float) -> None`
- **Design Decisions & Patterns:**
  - Decoupled Audio Service registered on the engine context or scene manager.
  - Headless fallback driver using a null/dummy player when audio output device is unavailable or during headless pytest runs.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **WP 1: Core Audio Subsystem**
  - [NEW] `src/pacframework/core/audio/__init__.py`
  - [NEW] `src/pacframework/core/audio/audio_manager.py`
  - [NEW] `src/pacframework/core/audio/models.py`
- [ ] **WP 2: Data Models, Config & Engine Integration**
  - [MODIFY] `src/pacframework/core/scene/models.py`
  - [MODIFY] `src/pacframework/core/engine/game_config.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] **WP 3: Narrative & Action Integration**
  - [MODIFY] `src/pacframework/core/narrative/ink_runner.py`
  - [MODIFY] `src/pacframework/core/actions/`
- [ ] **WP 4: Demo Game Integration & Sample Assets**
  - [NEW] `demo_game/assets/audio/` (music, ambience, sfx, jingles, ui)
  - [MODIFY] `demo_game/assets/data/scenes/*.yaml`
  - [MODIFY] `demo_game/assets/config/game_config.yaml`

#### Test Code Changes (New & Modified Tests)
- [ ] **WP 1 & WP 2 Tests**
  - [NEW] `tests/functional/core/audio/test_audio_manager.py`
  - [NEW] `tests/functional/core/scene/test_scene_audio_config.py`
- [ ] **WP 3 & WP 4 Tests**
  - [NEW] `tests/functional/core/narrative/test_ink_audio_tags.py`
  - [NEW] `tests/functional/core/actions/test_audio_actions.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/core/audio/`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets threshold (>90%).

### 3. Test & Verification Output
```bash
# Will be populated during QA execution
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-091-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
