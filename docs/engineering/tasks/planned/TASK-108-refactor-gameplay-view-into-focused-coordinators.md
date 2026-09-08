---
id: TASK-108
title: Refactor PACGameplayView into Focused Coordinators for Agent-Driven Development
type: task
status: planned
task_type: REFACTORING
description: Refactor the monolithic PACGameplayView (1000+ lines) into focused, decoupled presentation coordinators (SceneCoordinator, AudioCoordinator, SaveLoadCoordinator, InteractionCoordinator) to optimize token efficiency and agent comprehension.
tags: [task, refactoring, gameplay-view, presentation, modularization, architecture]
conversation_id: "0b86e316-ae2b-4093-895d-1ad9f95db61d"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-108: Refactor PACGameplayView into Focused Coordinators for Agent-Driven Development

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b86e316-ae2b-4093-895d-1ad9f95db61d`
  - **Design & Thought Log:** [TASK-108-thoughts.md](../../../scratch/TASK-108-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-108-logs.zip](./TASK-108-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView` in [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py) has grown past 1,000 lines of code as a central orchestrator. Because AI coding agents frequently inspect this file when making gameplay, interaction, audio, or UI changes, reading and editing this large monolithic view incurs high token overhead and increased risk of context truncation.

The goal is to refactor `PACGameplayView` into focused, highly cohesive coordinator modules under `pacframework.presentation.coordinators` (e.g. `SceneTransitionCoordinator`, `GameplayAudioCoordinator`, `SaveLoadCoordinator`, `InteractionCoordinator`). `PACGameplayView` will retain its role as the top-level Arcade View and event router, delegating domain and presentation subsystems to dedicated coordinators so each individual file remains concise (< 300 lines), self-contained, and easily digestible for agent-driven engineering.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Public View API Preservation:** Existing public View methods (`setup`, `change_scene`, `handle_hotspot_action`, `save_game`, `load_game`, `screen_to_world`, `screen_to_gui`, `evaluate_condition_variable`, `trigger_dialog_or_knot`) must retain identical behavior and keyword-only signatures.
- [ ] **Focused Coordinator Separation:**
  - `SceneTransitionCoordinator`: Manages scene loading, player spawn position resolution across entrances, world camera boundary snapping, and initial cutscene triggering.
  - `GameplayAudioCoordinator`: Manages scene audio synchronization (music crossfade, ambience loop, emitter registration, real-time spatial emitter updates relative to listener/camera).
  - `SaveLoadCoordinator`: Manages thumbnail capture, state serialization/deserialization, and save/load dialog lifecycle.
  - `InteractionCoordinator`: Manages hotspot action payload resolution, item-use fallback, and dispatch to `HotspotActionRegistry`.
- [ ] **File Size & Token Efficiency:** `gameplay_view.py` must shrink significantly (targeting < 350 lines). Each new coordinator module must stay strictly under 250 lines.
- [ ] **Strict Architectural Compliance:** All new coordinator classes must reside in `src/pacframework/presentation/coordinators/`, follow layer rules (`ARC-LAY`), and use clear semantic naming.
- [ ] **Zero Regressions:** The full automated test suite (including headless integration tests and demo game loop) and QA verification gate (`poetry run python run_qa.py`) must pass with 100% success and minimum 90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Module Structure
Create package `src/pacframework/presentation/coordinators/`:
1. `scene_coordinator.py` (`SceneTransitionCoordinator`):
   - Handles `change_scene(target_scene, player_pos)`.
   - Resolves spawn points from entrance mappings or start points.
   - Adjusts camera bounds and snaps camera.
   - Triggers initial cutscenes.
2. `audio_coordinator.py` (`GameplayAudioCoordinator`):
   - Preloads configured sounds during setup.
   - Applies scene audio tracks (music crossfade, ambience loop, spatial emitters).
   - Updates positional emitters with listener/camera position and entity coordinates every frame.
3. `save_load_coordinator.py` (`SaveLoadCoordinator`):
   - Captures downscaled thumbnail PNG bytes via Arcade / PIL.
   - Assembles `SaveGameDataModel` and invokes `SaveGameManager.save_slot()`.
   - Restores narrative state, inventory items, scene and player positioning from `SaveGameDataModel`.
   - Manages save/load dialog open/close lifecycle.
4. `interaction_coordinator.py` (`InteractionCoordinator`):
   - Resolves hotspot action payload (selected item check, fallback dialog & sfx, action key fallback).
   - Dispatches payload to `HotspotActionRegistry`.

#### Delegation Flow in `PACGameplayView`
`PACGameplayView` instantiates and holds instances of these coordinators:
- `self.scene_coordinator = SceneTransitionCoordinator(...)`
- `self.audio_coordinator = GameplayAudioCoordinator(...)`
- `self.save_load_coordinator = SaveLoadCoordinator(...)`
- `self.interaction_coordinator = InteractionCoordinator(...)`
When arcade callbacks or public methods are invoked (`on_update`, `change_scene`, `save_game`, `handle_hotspot_action`), `PACGameplayView` delegates directly to the appropriate coordinator.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation Coordinators**
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/__init__.py)
  - [NEW] [scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/scene_coordinator.py)
  - [NEW] [audio_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/audio_coordinator.py)
  - [NEW] [save_load_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/save_load_coordinator.py)
  - [NEW] [interaction_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/interaction_coordinator.py)
- [ ] **Component: Gameplay View**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] [test_scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py)
  - [NEW] [test_audio_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_audio_coordinator.py)
  - [NEW] [test_save_load_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py)
  - [NEW] [test_interaction_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py)
- [ ] **Integration & Smoke Tests**
  - [MODIFY] [test_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/test_gameplay_view.py)

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/coordinators/`
- [ ] **Integration Tests:** `poetry run pytest tests/functional/integration/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (presentation layer cleanly separates coordinators without core dependency violations).
- [ ] Test coverage meets the framework's threshold requirements (>= 90%).

### 3. Test & Verification Output
```bash
# Output of QA suite will be recorded here upon completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-108-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
