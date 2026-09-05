---
id: TASK-092
title: Implement Positional Audio Emitters and Entity Proximity Tracking
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Extend the audio subsystem with dynamic positional audio emitters that can attach to static scene coordinates or dynamic/moving entities (e.g. vehicles, characters) with distance attenuation and volume scaling.
tags: [task, audio, positional-audio, proximity, emitters, pacframework, entities]
conversation_id: "4027578d-6e8e-46df-a1eb-c8fb5be58ddb"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-092: Implement Positional Audio Emitters and Entity Proximity Tracking

## metadata
- **Status:** PLANNED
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
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Implement a dynamic, proximity-based positional audio emitter system (`AudioEmitter`) in `pacframework`. Audio emitters can either be placed at fixed scene coordinates (e.g. a humming generator, crackling fireplace, splashing fountain) or dynamically attached to moving entities/characters (e.g. a driving car whose radio/engine gets louder as it approaches the player character). As the distance between the listener (the player character) and the emitter changes during gameplay, the effective volume attenuates smoothly based on configurable minimum and maximum hearing radii and roll-off curves.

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
  - `attenuation_model: Literal["linear", "exponential"] = "linear"`.
- [ ] **Runtime Positional Tracking & Attenuation Engine (`AudioManager` / `AudioEmitterController`):**
  - Update method `update_emitters(listener_position: Point, dt: float)` called in the gameplay view loop.
  - Dynamic resolution of position: If `target_entity_id` is specified, resolve the current real-time coordinates of the attached moving entity in each frame.
  - Calculate Euclidean distance $d = \|\text{listener} - \text{emitter}\|$ and interpolate volume factor:
    - $d \le \text{min\_distance} \implies \text{factor} = 1.0$
    - $d \ge \text{max\_distance} \implies \text{factor} = 0.0$
    - $\text{min\_distance} < d < \text{max\_distance} \implies \text{factor} = 1.0 - \frac{d - \text{min\_distance}}{\text{max\_distance} - \text{min\_distance}}$ (for linear).
- [ ] **Declarative Scene Integration (YAML/JSON):**
  - Support `audio.emitters: list[AudioEmitterModel]` inside scene definitions.
  - Automatically instantiate and register scene emitters upon scene load, and clean them up upon scene transition.
- [ ] **Dynamic Runtime Control & Ink Triggers:**
  - Capability to spawn, start, stop, or re-target emitters via action sequences or Ink story triggers (e.g. `# start_emitter: car_radio`, `# stop_emitter: car_radio`).
- [ ] **Headless & Automated Testing:**
  - Comprehensive unit and functional tests in `tests/functional/core/audio/test_positional_audio.py` verifying distance attenuation calculation, entity attachment tracking, and scene lifecycle without requiring audio hardware.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `AudioEmitterModel` added to scene and audio models.
  - `SceneAudioConfig.emitters: list[AudioEmitterModel] = Field(default_factory=list)`.
- **Interface & API Changes:**
  - `AudioManager.register_emitter(emitter: AudioEmitter) -> None`
  - `AudioManager.unregister_emitter(emitter_id: str) -> None`
  - `AudioManager.update_listener_position(position: Point) -> None`
- **Design Decisions & Patterns:**
  - Emitter coordinates dynamically query `SceneManager.get_entity_position(target_entity_id)` if attached to an entity, otherwise use static `Point`.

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
- [ ] **Component: Positional Audio**
  - [NEW] `src/pacframework/core/audio/emitter.py`
  - [MODIFY] `src/pacframework/core/audio/audio_manager.py`
  - [MODIFY] `src/pacframework/core/audio/models.py`
  - [MODIFY] `src/pacframework/core/scene/models.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Functional Tests**
  - [NEW] `tests/functional/core/audio/test_positional_audio.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/core/audio/test_positional_audio.py`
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
- [ ] Zip the conversation log folder to `TASK-092-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
