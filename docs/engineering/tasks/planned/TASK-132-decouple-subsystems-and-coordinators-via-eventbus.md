---
id: TASK-132
title: Decouple Subsystems and Coordinators via EventBus
type: task
status: ready_to_implement
task_type: REFACTORING
description: Eliminate direct synchronous cross-coordinator and receiver-to-sender calls by introducing missing EventBus events for audio scene changes, hotspot clicks, cutscenes, and reactive state restoration.
tags: [task, eventbus, pubsub, decoupling, coordinators, events]
conversation_id: "becfce11-ba8f-4410-bf9b-d132b0df5599"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-132: Decouple Subsystems and Coordinators via EventBus

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `becfce11-ba8f-4410-bf9b-d132b0df5599`
  - **Design & Thought Log:** [TASK-132-thoughts.md](../../../scratch/TASK-132-thoughts.md)
  - **Execution Logs Archive:** [TASK-132-logs.zip](./TASK-132-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple coordinators, UI sections, and action registries from direct cross-object and receiver-to-sender calls. Currently, several components circumvent the `EventBus`: `SceneTransitionCoordinator` calls `view.audio_coordinator.apply_scene_audio()` directly, `SceneSection` invokes `interaction_coordinator.handle_hotspot_action()` via an ad-hoc callback, action registries call `cutscene_runner` or `audio` directly, and `SaveLoadCoordinator` directly mutates `inventory` and `ink_runner`.
Crucially, all coordinators currently maintain a bidirectional dependency on `PACGameplayView` (`self.view = view`), creating tight circular coupling and preventing isolated testing. By introducing typed events (`HotspotClickedEvent`, `CutsceneStartRequestedEvent`, enriched `SceneChangedEvent`, and reactive `GameLoadedEvent` handling) and replacing monolithic `view` injection with narrow, focused protocols or specific manager dependencies, components become truly decoupled and modular.

### 2. Functional & Technical Acceptance Criteria
- [ ] `SceneTransitionCoordinator` does NOT invoke `view.audio_coordinator.apply_scene_audio()` directly. `GameplayAudioCoordinator` subscribes to `SceneChangedEvent` (or a dedicated event carrying `SceneModel` or scene ID) and updates its music/ambience/emitters reactively.
- [ ] `SceneSection` does NOT require a direct callback closure to `interaction_coordinator.handle_hotspot_action()`. Clicking a hotspot publishes `HotspotClickedEvent` to the `EventBus`, and `InteractionCoordinator` subscribes to it.
- [ ] Action registries (`hotspot_action.py`) dispatch `CutsceneStartRequestedEvent` rather than invoking `context.cutscene_runner.start_cutscene()` directly.
- [ ] `SaveLoadCoordinator` publishes `GameLoadedEvent` carrying state information, allowing `Inventory` and `InkRunner` (or their dedicated coordinators) to react rather than having `SaveLoadCoordinator` reach into every subsystem.
- [ ] **Eliminate Bidirectional View References:** Coordinators (`GameplayAudioCoordinator`, `InteractionCoordinator`, `NarrativeCoordinator`, `WindowLifecycleCoordinator`, `SceneTransitionCoordinator`) no longer take a monolithic `view: PACGameplayView` in `__init__`. Instead, they depend strictly on their respective focused interfaces/managers (`audio`, `scene_manager`, `event_bus`, etc.) and the `EventBus`.
- [ ] All new events are dataclasses with `frozen=True, kw_only=True` exported under `pacframework.core.events`.
- [ ] **Eliminate Forwarding Shims in `PACGameplayView`:** Remove pure pass-through properties/methods (`gui_camera`, `world_camera`, `virtual_width`, `virtual_height`, `viewport_rect`, `_setup_cameras`) on `PACGameplayView`. Consumers (e.g. `GameplayRenderPipeline`, `SceneSection`) access `viewport_coordinator` directly or receive their required parameters explicitly.
- [ ] Full test coverage (>90%) is preserved and `run_qa.py` passes with 0 errors.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Data Model Changes (New & Enriched Events)
- In `src/pacframework/core/events/scene.py`:
  - Enrich `SceneChangedEvent` with `scene: SceneModel | None = None` so listeners (such as `GameplayAudioCoordinator`) receive scene audio configurations without re-querying `scene_manager`.
- In `src/pacframework/core/events/interaction.py`:
  - Add `HotspotClickedEvent(hotspot: HotspotModel, selected_item: str | None = None)`.
- In `src/pacframework/core/events/cutscene.py` (or `system.py`):
  - Add `CutsceneStartRequestedEvent(cutscene_id: str, steps: list[Any] | None = None)`.
- In `src/pacframework/core/events/system.py`:
  - Enrich `GameLoadedEvent` with `state: SaveGameDataModel | None = None` or ensure restoring components receive payload reactively.

#### Work Packages (Sequential Execution)

- **WP1: Decouple Scene Transition & Audio Coordination**
  - **Objective:** Eliminate `view.audio_coordinator.apply_scene_audio()` call inside `SceneTransitionCoordinator.change_scene()`.
  - **Source:**
    - `src/pacframework/core/events/scene.py` (Enrich `SceneChangedEvent` with `scene: SceneModel | None`)
    - `src/pacframework/presentation/coordinators/audio_coordinator.py` (Subscribe `GameplayAudioCoordinator` to `SceneChangedEvent`)
    - `src/pacframework/presentation/coordinators/scene_coordinator.py` (Remove direct `view.audio_coordinator.apply_scene_audio(scene=scene)` call)
  - **Tests:**
    - `tests/functional/presentation/coordinators/test_scene_coordinator.py`
    - `tests/functional/presentation/coordinators/test_audio_coordinator.py`

- **WP2: Decouple Hotspot Clicks from Interaction Coordinator**
  - **Objective:** Eliminate `scene_section.on_hotspot_action` direct coupling to `interaction_coordinator`.
  - **Source:**
    - `src/pacframework/core/events/interaction.py` (Define `HotspotClickedEvent`)
    - `src/pacframework/presentation/ui/scene_section.py` (Publish `HotspotClickedEvent` on click)
    - `src/pacframework/presentation/coordinators/interaction_coordinator.py` (Subscribe to `HotspotClickedEvent`)
    - `src/pacframework/presentation/views/gameplay_view.py` (Remove manual `on_hotspot_action` lambda wiring)
  - **Tests:**
    - `tests/functional/presentation/ui/test_scene_section.py`
    - `tests/functional/presentation/coordinators/test_interaction_coordinator.py`

- **WP3: Eliminate Bidirectional `PACGameplayView` Dependencies in Coordinators**
  - **Objective:** Replace `view: PACGameplayView` in coordinator constructors with specific focused managers/protocols, breaking the circular dependency cycle.
  - **Source:**
    - `src/pacframework/presentation/coordinators/audio_coordinator.py` (Take `audio: AudioManager`, `event_bus: EventBus`, `config: PACGameConfig`)
    - `src/pacframework/presentation/coordinators/interaction_coordinator.py` (Take `action_registry: HotspotActionRegistry`, `event_bus: EventBus`, `config: PACGameConfig`, `audio: AudioManager`)
    - `src/pacframework/presentation/coordinators/window_coordinator.py` (Take `ui_manager: PriorityUIManager`, `input_action_registry`, `event_bus: EventBus`)
    - `src/pacframework/presentation/coordinators/narrative_coordinator.py` (Take `ink_runner: InkRunner`, `dialog_ui`, `event_bus`, `loc: LocalizationManager`)
    - `src/pacframework/presentation/views/gameplay_view.py` (Update coordinator instantiations)
  - **Tests:**
    - `tests/functional/presentation/coordinators/test_*.py`

- **WP4: Event-Driven Cutscene and Action Registries**
  - **Objective:** Standardize registry action execution to use `EventBus` rather than direct `cutscene_runner` invocation.
  - **Source:**
    - `src/pacframework/core/events/cutscene.py` (Define `CutsceneStartRequestedEvent`)
    - `src/pacframework/core/registries/hotspot_action.py` (Publish `CutsceneStartRequestedEvent` in `_handle_cutscene`)
    - `src/pacframework/presentation/views/gameplay_view.py` (Subscribe to `CutsceneStartRequestedEvent` and delegate to runner)
  - **Tests:**
    - `tests/functional/core/registries/test_hotspot_action.py`
    - `tests/functional/presentation/views/test_gameplay_view.py`

- **WP5: Save/Load Reactive State Notification**
  - **Objective:** Clean up cross-system mutations in `SaveLoadCoordinator.load_game()`.
  - **Source:**
    - `src/pacframework/core/events/system.py` (Enrich `GameLoadedEvent`)
    - `src/pacframework/presentation/coordinators/save_load_coordinator.py`
  - **Tests:**
    - `tests/functional/presentation/coordinators/test_save_load_coordinator.py`

- **WP6: Eliminate Pure Forwarding Shims on `PACGameplayView`**
  - **Objective:** Remove pure delegating properties (`virtual_width`, `virtual_height`, `viewport_rect`, `world_camera`, `gui_camera`) and internal shims (`_setup_cameras`) from `PACGameplayView`.
  - **Source:**
    - `src/pacframework/presentation/views/gameplay_view.py` (Delete forwarding properties, initialize `SceneSection` with `viewport_coordinator.virtual_width`, direct `on_resize` to `viewport_coordinator.setup_cameras()`)
    - `src/pacframework/presentation/coordinators/render_pipeline.py` (Access cameras via `view.viewport_coordinator.world_camera` / `gui_camera` or inject `viewport_coordinator`)
    - `src/pacframework/presentation/coordinators/scene_coordinator.py` (Access camera/viewport via focused dependencies)
  - **Tests:**
    - `tests/functional/presentation/views/test_gameplay_view.py`
    - `tests/functional/presentation/coordinators/test_render_pipeline.py`

- **WP7: Quality Gate & Dependency Graph Verification**
  - Run full QA gate: `poetry run python run_qa.py`.
  - Regenerate dependency graph: `poetry run python scripts/generate_interactive_graph.py` and verify in browser that bidirectional cycles between `gameplay_view` and coordinators are gone.
  - Verify indices: `poetry run python scripts/update_code_index.py` and `scripts/update_test_index.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] `src/pacframework/core/events/scene.py`
- [ ] `src/pacframework/core/events/interaction.py`
- [ ] `src/pacframework/core/events/cutscene.py`
- [ ] `src/pacframework/core/events/system.py`
- [ ] `src/pacframework/presentation/coordinators/audio_coordinator.py`
- [ ] `src/pacframework/presentation/coordinators/scene_coordinator.py`
- [ ] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
- [ ] `src/pacframework/presentation/coordinators/save_load_coordinator.py`
- [ ] `src/pacframework/presentation/coordinators/narrative_coordinator.py`
- [ ] `src/pacframework/presentation/coordinators/window_coordinator.py`
- [ ] `src/pacframework/presentation/coordinators/render_pipeline.py`
- [ ] `src/pacframework/presentation/ui/scene_section.py`
- [ ] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] `src/pacframework/core/registries/hotspot_action.py`

#### Test Code Changes
- [ ] Unit tests for new events and coordinator subscriptions under `tests/functional/presentation/coordinators/` and `tests/functional/core/events/`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/presentation/coordinators/ tests/functional/core/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (no direct circular coordinator dependencies).
- [ ] Test coverage meets the framework threshold requirements (>90%).

### 3. Test & Verification Output
```bash
# Output from run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-132-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
