---
id: TASK-092
title: Implement Positional Audio Emitters, Stereo Panning, and Entity Proximity Tracking
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Extend the audio subsystem with dynamic positional audio emitters with distance attenuation (linear and smoothstep), stereo panning, entity tracking, and demo_game integration.
tags: [task, audio, positional-audio, panning, proximity, emitters, pacframework, entities]
conversation_id: "0b86e316-ae2b-4093-895d-1ad9f95db61d"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-092: Implement Positional Audio Emitters, Stereo Panning, and Entity Proximity Tracking

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `4027578d-6e8e-46df-a1eb-c8fb5be58ddb`
  - **Design & Thought Log:** [TASK-092-thoughts.md](../../../scratch/TASK-092-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-092-logs.zip](./TASK-092-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
Frozen after review.
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Implement a dynamic, proximity-based positional audio emitter system (`AudioEmitter`) in `pacframework`. Audio emitters can either be placed at fixed scene coordinates (e.g. a humming generator, crackling fireplace, splashing fountain, tavern chatter) or dynamically attached to moving entities/characters (e.g. a flying bat, moving car). As the distance between the listener (the player character) and the emitter changes during gameplay, the effective volume attenuates smoothly based on configurable minimum and maximum hearing radii and roll-off curves (`linear`, `smoothstep`, `exponential`). Furthermore, the system dynamically calculates horizontal stereo panning based on the emitter's position relative to the camera viewport center so that sounds smoothly pan between left and right audio channels.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Data Model (`AudioEmitterModel` in `src/pacframework/core/audio/models.py` / `scene/models.py`):**
  - `id: str`: Unique emitter identifier.
  - `file: str`: Path to sound asset.
  - `bus: str = "ambience"`: Audio mixer bus (`ambience`, `sfx`, `music`).
  - `position: Point | None`: Static coordinate origin `[x, y]`.
  - `target_entity_id: str | None`: Optional ID of a scene drawing, scenery entity, or character to attach to.
  - `min_distance: float`: Radius in virtual pixels within which the sound is heard at 100% volume.
  - `max_distance: float`: Radius in virtual pixels beyond which the sound is attenuated to 0% (inaudible).
  - `volume: float = 1.0`: Base emitter volume.
  - `loop: bool = True`: Whether the positional sound loops continuously.
  - `enable_panning: bool = True`: Whether horizontal stereo panning is enabled.
  - `attenuation_model: Literal["linear", "smoothstep", "exponential"] = "smoothstep"`.
- [ ] **AudioDriver Protocol & Implementations (`set_pan`):**
  - Extend `AudioDriver` protocol in `src/pacframework/core/audio/driver.py` with `set_pan(*, handle: Any, pan: float) -> None`.
  - Implement `set_pan` in `ArcadeAudioDriver` (setting `handle.pan = pan`) and `HeadlessAudioDriver` (tracking pan in active handle record).
- [ ] **Runtime Positional Tracking & Attenuation Engine (`AudioManager` / `AudioEmitter`):**
  - Update method `update_emitters(listener_position: Point, camera_center_x: float, dt: float)` called in `gameplay_view.py`.
  - Dynamic coordinate resolution: If `target_entity_id` is set, query real-time coordinates of attached moving entity from `scene_section` / drawings, falling back to static `position`.
  - Calculate Euclidean distance $d = \|\text{listener} - \text{emitter}\|$.
  - Calculate normalized distance factor $t = \text{clamp}\left(\frac{d - \text{min\_distance}}{\text{max\_distance} - \text{min\_distance}}, 0.0, 1.0\right)$:
    - `linear`: $\text{factor} = 1.0 - t$
    - `smoothstep`: $\text{factor} = 1.0 - (3t^2 - 2t^3)$
    - `exponential`: $\text{factor} = (1.0 - t)^2$
  - Calculate stereo panning based on horizontal distance to camera center:
    - $\text{pan} = \text{clamp}\left(\frac{\text{emitter}_x - \text{camera\_center\_x}}{\text{half\_viewport\_width}}, -1.0, 1.0\right)$
- [ ] **Declarative Scene Integration (YAML/JSON):**
  - Support `audio.emitters: list[AudioEmitterModel]` inside scene definitions (`SceneModel.audio.emitters`).
  - Automatically instantiate and register scene emitters upon scene load, and stop/unregister them upon scene transition.
- [ ] **Demo Game Reference Showcase (`room_wide_street`):**
  - Synthesize CC0 sample audio clips via `demo_game/assets/audio/generate_sample_audio.py` (`cheering.wav` for stadium ambience, `bat_chirp.wav` for bat).
  - Add static audio emitter `stadium_cheering` in the middle of `room_wide_street.yaml` ($x=1920, y=350$) emitting ambient cheering with min/max distance attenuation.
  - Add animated drawing entity `bat_patrol` using `demo_game/assets/sprites/animals/bat.yaml` flying back and forth across the promenade.
  - Add dynamic audio emitter `bat_emitter` attached to `target_entity_id: bat_patrol` that dynamically tracks the bat and pans across stereo channels.
- [ ] **Dynamic Runtime Control & Ink Triggers:**
  - Capability to spawn, start, stop, or re-target emitters via action sequences or Ink story triggers (e.g. `# start_emitter: car_radio`, `# stop_emitter: car_radio`).
- [ ] **Headless & Automated Testing:**
  - Comprehensive unit and functional tests in `tests/functional/core/audio/test_positional_audio.py` verifying distance attenuation curves (linear & smoothstep), stereo panning, entity attachment tracking, and scene transition cleanup without requiring audio hardware.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `AudioEmitterModel` added to `src/pacframework/core/audio/models.py`.
  - `SceneAudioConfig.emitters: list[AudioEmitterModel] = Field(default_factory=list)`.
- **Interface & API Changes:**
  - `AudioDriver.set_pan(*, handle: Any, pan: float) -> None`
  - `AudioManager.register_emitter(emitter: AudioEmitterModel) -> None`
  - `AudioManager.unregister_emitter(emitter_id: str) -> None`
  - `AudioManager.update_emitters(listener_position: Point, camera_center_x: float, dt: float) -> None`
- **Design Decisions & Patterns:**
  - **Listener = Player Character Position:** Distance attenuation always calculates Euclidean distance to the player character (`player.x, player.y`), perfectly reflecting physical perception in both static and scrolling scenes.
  - **Panning Center = Viewport / World Camera Center:** Sound localization in stereo headphones corresponds directly to the visual position on the player's screen.
  - **AudioDriver Protocol:** Clean abstraction with zero hardware dependencies, fully tested with `HeadlessAudioDriver`.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Audio Driver & Positional Audio**
  - [NEW] `src/pacframework/core/audio/emitter.py`
  - [MODIFY] `src/pacframework/core/audio/driver.py`
  - [MODIFY] `src/pacframework/core/audio/audio_manager.py`
  - [MODIFY] `src/pacframework/core/audio/models.py`
  - [MODIFY] `src/pacframework/core/audio/__init__.py`
  - [MODIFY] `src/pacframework/core/scene/models.py`
  - [MODIFY] `src/pacframework/core/registries/ink_event.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [x] **Demo Game Showcase & Assets**
  - [MODIFY] `demo_game/assets/audio/generate_sample_audio.py`
  - [NEW] `demo_game/assets/audio/ambience/cheering.wav`
  - [NEW] `demo_game/assets/audio/sfx/bat_chirp.wav`
  - [MODIFY] `demo_game/assets/data/scenes/room_wide_street.yaml`
- [x] **Architecture & Feature Specifications**
  - [MODIFY] `docs/product/architecture/subsystems/audio.md`
  - [MODIFY] `docs/product/feature/audio.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Functional Tests**
  - [NEW] `tests/functional/unit/pacframework/core/audio/test_emitter.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_audio.py`

### 3. Execution Log / Notes
- Implemented `AudioEmitterController` managing distance attenuation (`linear`, `smoothstep`, `exponential`) and stereo panning (`calculate_stereo_pan`).
- Refactored `AudioEmitter` -> `AudioEmitterController` and `AudioEmitterRuntimeState` -> `AudioEmitterStateModel` via AST Refactoring Tool to comply with architectural naming conventions (`ARC-LAY-007`).
- Implemented `set_pan` on `AudioDriver` protocol, `HeadlessAudioDriver` and `ArcadeAudioDriver`.
- Integrated declarative scene emitter definitions in `SceneAudioConfig` and registered them dynamically in `PACGameplayView`.
- Added Ink event handlers `# START_EMITTER` and `# STOP_EMITTER` in `ink_event_registry`.
- Added stadium cheering ambience and bat patrol chirp sound emitters in `room_wide_street.yaml`.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/audio/test_emitter.py`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets threshold (>90%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-092-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
